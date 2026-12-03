#!/usr/bin/env node
/**
 * CDP Probe Driver for learn-v4 E2E Tests (Node 22 native WebSocket + obscura 0.2.4 serve).
 *
 * Protocol: newline-delimited JSON commands on stdin -> newline-delimited JSON responses on stdout.
 * Uses ONE shared `obscura serve` instance across all commands in a session.
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";

const OBSCURA_BIN = process.env.OBSCURA_BIN || "obscura";
const BASE_TMP = process.env.E2E_TMPDIR || process.env.TMPDIR || os.tmpdir();

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

class ObscuraSession {
  constructor() {
    this.proc = null;
    this.tmpDir = null;
    this.ws = null;
    this.nextId = 1;
    this.pending = new Map();
    this.eventListeners = new Set();
    this.closed = false;
  }

  async start() {
    this.tmpDir = fs.mkdtempSync(path.join(BASE_TMP, "learn-v4-obscura-"));
    const readyFile = path.join(this.tmpDir, "ready.json");

    this.proc = spawn(
      OBSCURA_BIN,
      [
        "serve",
        "--allow-private-network",
        "--quiet",
        "--port",
        "0",
        "--ready-file",
        readyFile,
      ],
      { stdio: ["ignore", "pipe", "pipe"] }
    );

    let stderrBuf = "";
    this.proc.stderr.on("data", (chunk) => {
      stderrBuf += chunk.toString("utf8");
    });

    const deadline = Date.now() + 15000;
    let ready = null;
    while (Date.now() < deadline) {
      if (this.proc.exitCode !== null) {
        throw new Error(
          `obscura serve exited prematurely (${this.proc.exitCode}): ${stderrBuf}`
        );
      }
      if (fs.existsSync(readyFile)) {
        try {
          const raw = fs.readFileSync(readyFile, "utf8").trim();
          if (raw) {
            ready = JSON.parse(raw);
            if (ready && ready.port && ready.websocket_path) break;
          }
        } catch {
          // Wait until atomic write completes
        }
      }
      await sleep(40);
    }

    if (!ready) {
      throw new Error(`Timed out waiting for obscura ready file. stderr=${stderrBuf}`);
    }

    const wsUrl = `ws://${ready.host || "127.0.0.1"}:${ready.port}${ready.websocket_path}`;
    this.ws = new WebSocket(wsUrl);

    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error("WebSocket connect timeout")), 10000);
      this.ws.addEventListener("open", () => {
        clearTimeout(timer);
        resolve();
      });
      this.ws.addEventListener("error", (err) => {
        clearTimeout(timer);
        reject(new Error(`WebSocket error: ${err?.message || String(err)}`));
      });
    });

    this.ws.addEventListener("message", (event) => {
      let msg;
      try {
        msg = JSON.parse(event.data);
      } catch {
        return;
      }
      if (msg.id !== undefined && this.pending.has(msg.id)) {
        const entry = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        clearTimeout(entry.timer);
        if (msg.error) {
          entry.reject(new Error(`CDP ${entry.method}: ${JSON.stringify(msg.error)}`));
        } else {
          entry.resolve(msg.result || {});
        }
      } else if (msg.method) {
        for (const fn of this.eventListeners) {
          try {
            fn(msg);
          } catch {
            // ignore listener error
          }
        }
      }
    });

    this.ws.addEventListener("close", () => {
      this.closed = true;
      for (const [, entry] of this.pending) {
        clearTimeout(entry.timer);
        entry.reject(new Error("WebSocket closed"));
      }
      this.pending.clear();
    });
  }

  send(method, params = {}, sessionId = undefined, timeoutMs = 20000) {
    if (!this.ws || this.closed) {
      return Promise.reject(new Error("CDP WebSocket is not connected"));
    }
    const id = this.nextId++;
    const payload = { id, method, params };
    if (sessionId) payload.sessionId = sessionId;

    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`CDP timeout after ${timeoutMs}ms on ${method}`));
      }, timeoutMs);
      this.pending.set(id, { resolve, reject, method, timer });
      this.ws.send(JSON.stringify(payload));
    });
  }

  onEvent(listener) {
    this.eventListeners.add(listener);
    return () => this.eventListeners.delete(listener);
  }

  async withPage(fn, timeoutMs = 20000) {
    const { targetId } = await this.send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await this.send("Target.attachToTarget", {
      targetId,
      flatten: true,
    });

    const consoleErrors = [];
    const pageErrors = [];
    const failedRequests = [];
    const networkStatuses = [];

    const off = this.onEvent((msg) => {
      if (msg.sessionId && msg.sessionId !== sessionId) return;
      if (msg.method === "Runtime.consoleAPICalled") {
        const p = msg.params || {};
        if (p.type === "error") {
          const text = (p.args || [])
            .map((a) => a.value ?? a.description ?? JSON.stringify(a))
            .join(" ");
          consoleErrors.push(text);
        }
      } else if (msg.method === "Runtime.exceptionThrown") {
        const ex = msg.params?.exceptionDetails || {};
        pageErrors.push(ex.exception?.description || ex.text || "Uncaught exception");
      } else if (msg.method === "Network.responseReceived") {
        const r = msg.params?.response || {};
        networkStatuses.push({ url: r.url, status: r.status, mimeType: r.mimeType });
        if (r.status >= 400) {
          failedRequests.push({ url: r.url, status: r.status, type: msg.params?.type });
        }
      } else if (msg.method === "Network.loadingFailed") {
        failedRequests.push({
          url: msg.params?.requestId || "unknown",
          errorText: msg.params?.errorText || "loadingFailed",
        });
      }
    });

    try {
      await this.send("Page.enable", {}, sessionId, timeoutMs);
      await this.send("Runtime.enable", {}, sessionId, timeoutMs);
      await this.send("Network.enable", {}, sessionId, timeoutMs);

      return await fn({
        sessionId,
        targetId,
        consoleErrors,
        pageErrors,
        failedRequests,
        networkStatuses,
        evalJs: async (expression) => {
          const res = await this.send(
            "Runtime.evaluate",
            {
              expression: `(async () => { ${expression} })()`,
              awaitPromise: true,
              returnByValue: true,
            },
            sessionId,
            timeoutMs
          );
          if (res.exceptionDetails) {
            throw new Error(
              res.exceptionDetails.exception?.description ||
                res.exceptionDetails.text ||
                "JS evaluation exception"
            );
          }
          return res.result ? res.result.value : undefined;
        },
        navigate: async (url, width = 1280, height = 800, settleMs = 250) => {
          await this.send(
            "Emulation.setDeviceMetricsOverride",
            { width, height, deviceScaleFactor: 1, mobile: width < 600 },
            sessionId,
            timeoutMs
          );
          await this.send("Page.navigate", { url }, sessionId, timeoutMs);
          await waitForReady(this, sessionId, timeoutMs);
          if (settleMs > 0) await sleep(settleMs);
        },
      });
    } finally {
      off();
      try {
        await this.send("Target.closeTarget", { targetId }, undefined, 5000);
      } catch {
        // ignore close failure
      }
    }
  }

  async stop() {
    try {
      if (this.ws && !this.closed) {
        this.ws.close();
      }
    } catch {
      // ignore
    }
    if (this.proc && this.proc.exitCode === null) {
      this.proc.kill("SIGTERM");
      await sleep(150);
      if (this.proc.exitCode === null) {
        this.proc.kill("SIGKILL");
      }
    }
    if (this.tmpDir && fs.existsSync(this.tmpDir)) {
      fs.rmSync(this.tmpDir, { recursive: true, force: true });
    }
  }
}

async function waitForReady(session, sessionId, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await session.send(
        "Runtime.evaluate",
        {
          expression: "document.readyState",
          returnByValue: true,
        },
        sessionId,
        3000
      );
      if (res?.result?.value === "complete") {
        return;
      }
    } catch {
      // Page may still be transitioning
    }
    await sleep(40);
  }
}

const FIND_SLIDE_TRIGGER_JS = `
  function findSlideTrigger() {
    return Array.from(document.querySelectorAll('button, a')).find((el) => {
      const oc = el.getAttribute('onclick') || '';
      const da = el.getAttribute('data-action') || '';
      const txt = (el.textContent || '').trim();
      if (oc.includes('startPresentation') || da === 'slides' || el.hasAttribute('data-slides-trigger')) {
        return true;
      }
      if (/^(?:[\\W_]*\\s*)?(?:ouvrir(?:\\s+en)?\\s+)?(?:mode\\s+)?(?:slides|diaporama)$/i.test(txt)) {
        if (el.tagName === 'BUTTON') return true;
        const href = (el.getAttribute('href') || '').trim().toLowerCase();
        return !href || href.startsWith('#') || href.startsWith('?') || href.startsWith('javascript:');
      }
      return false;
    });
  }
`;

const CONTRAST_HELPERS_JS = `
  function parseColor(str) {
    if (!str) return null;
    const m = str.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:\\s*[,/]\\s*([\\d.]+)(%)?)?\\s*\\)/i);
    if (!m) return null;
    let a = m[4] === undefined ? 1 : Number(m[4]);
    if (m[5] === '%') a = a / 100;
    return {
      r: Number(m[1]),
      g: Number(m[2]),
      b: Number(m[3]),
      a: Math.min(1, Math.max(0, a)),
    };
  }
  function effectiveBg(el) {
    const chain = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      chain.push(cur);
      cur = cur.parentElement;
    }
    chain.reverse();
    const docEl = document.documentElement;
    const isDark = (docEl.getAttribute('data-theme') || '').toLowerCase().includes('dark') ||
      (getComputedStyle(docEl).colorScheme || '').toLowerCase().includes('dark');
    let out = isDark ? { r: 17, g: 24, b: 39, a: 1 } : { r: 255, g: 255, b: 255, a: 1 };
    for (const node of chain) {
      const c = parseColor(getComputedStyle(node).backgroundColor);
      if (!c || c.a <= 0) continue;
      const a = c.a;
      out = {
        r: c.r * a + out.r * (1 - a),
        g: c.g * a + out.g * (1 - a),
        b: c.b * a + out.b * (1 - a),
        a: 1,
      };
    }
    return out;
  }
  function relLum(c) {
    const ch = [c.r, c.g, c.b].map((v) => {
      const s = v / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
  }
  function contrastRatio(fg, bg) {
    const l1 = relLum(fg);
    const l2 = relLum(bg);
    const hi = Math.max(l1, l2);
    const lo = Math.min(l1, l2);
    return (hi + 0.05) / (lo + 0.05);
  }
  function elementContrast(el) {
    if (!el) return null;
    const fg = parseColor(getComputedStyle(el).color);
    const bg = effectiveBg(el);
    if (!fg || !bg) return null;
    const fgEff = fg.a < 1 ? {
      r: fg.r * fg.a + bg.r * (1 - fg.a),
      g: fg.g * fg.a + bg.g * (1 - fg.a),
      b: fg.b * fg.a + bg.b * (1 - fg.a),
      a: 1,
    } : fg;
    return Number(contrastRatio(fgEff, bg).toFixed(2));
  }
`;

async function handleInspectPage(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 20000;
  const mobile = cmd.mobileViewport || { width: 375, height: 812 };
  const settleMs = cmd.checkMermaid ? 1200 : 250;

  return session.withPage(async (ctx) => {
    await ctx.navigate(cmd.url, 1280, 800, settleMs);

    if (cmd.checkMermaid) {
      // Poll for async Mermaid SVG rendering (including viewBox + theme completion)
      const end = Date.now() + 8000;
      while (Date.now() < end) {
        const ready = await ctx.evalJs(`
          const containers = Array.from(document.querySelectorAll('.mermaid, pre.mermaid'));
          if (containers.length === 0) return false;
          return containers.every((m) => {
            const svg = m.querySelector('svg');
            return Boolean(svg && svg.getAttribute('viewBox') && m.dataset.mermaidTheme);
          });
        `);
        if (ready) break;
        await sleep(100);
      }
    }

    const desktop = await ctx.evalJs(`
      ${CONTRAST_HELPERS_JS}
      const imgs = Array.from(document.querySelectorAll('img')).map((img) => ({
        src: img.getAttribute('src') || img.src || '',
        complete: img.complete,
        naturalWidth: img.naturalWidth,
        naturalHeight: img.naturalHeight,
      }));
      const brokenImages = imgs.filter((i) => !i.complete || i.naturalWidth === 0);
      const docEl = document.documentElement;
      const bodyCs = getComputedStyle(document.body);
      const h1El = document.querySelector('h1');
      const codeEl = document.querySelector('pre code');
      const mermaidSvgs = Array.from(
        document.querySelectorAll('.mermaid svg, svg[id^="mermaid"], pre.mermaid svg, main svg')
      );
      const mermaidTexts = mermaidSvgs.map((s) => (s.textContent || '').trim()).filter(Boolean);
      const columnGroups = Array.from(document.querySelectorAll('.columns, [data-columns]'));
      const desktopColumns = columnGroups.map((g) => {
        const children = Array.from(g.children).filter((c) => getComputedStyle(c).display !== 'none');
        return children.map((c) => {
          const r = c.getBoundingClientRect();
          return { left: r.left, top: r.top, width: r.width, height: r.height };
        });
      });
      const callouts = Array.from(document.querySelectorAll('[role="alert"], .alert, .callout'));
      const calloutContrasts = callouts.map((c) => elementContrast(c)).filter((v) => v !== null);
      const hasMermaidScript = Array.from(document.scripts).some((s) =>
        (s.src || '').includes('mermaid') || (s.textContent || '').includes('mermaid')
      );
      let stickyAsideCheck = null;
      if (${Boolean(cmd.checkStickyAside)}) {
        window.scrollTo(0, 420);
        await new Promise((r) => setTimeout(r, 80));
        const hdr = document.querySelector('header');
        const asides = Array.from(document.querySelectorAll('main aside')).filter((a) => {
          const cs = getComputedStyle(a);
          return cs.display !== 'none' && cs.position === 'sticky';
        });
        if (hdr && asides.length > 0) {
          const hdrRect = hdr.getBoundingClientRect();
          stickyAsideCheck = {
            headerBottom: Math.round(hdrRect.bottom),
            asideTops: asides.map((a) => Math.round(a.getBoundingClientRect().top)),
          };
        }
        window.scrollTo(0, 0);
      }
      return {
        title: document.title,
        lang: docEl.getAttribute('lang') || '',
        themeAttr: docEl.getAttribute('data-theme') || docEl.className || '',
        scrollWidth: docEl.scrollWidth,
        clientWidth: docEl.clientWidth,
        innerWidth: window.innerWidth,
        fonts: {
          body: bodyCs.fontFamily,
          h1: h1El ? getComputedStyle(h1El).fontFamily : null,
          code: codeEl ? getComputedStyle(codeEl).fontFamily : null,
        },
        images: {
          total: imgs.length,
          brokenCount: brokenImages.length,
          broken: brokenImages,
        },
        mermaid: {
          svgCount: mermaidSvgs.length,
          combinedText: mermaidTexts.join(' '),
          hasMermaidScript,
        },
        desktopColumns,
        calloutContrasts,
        bodyContrast: elementContrast(document.querySelector('main, article') || document.body),
        stickyAsideCheck,
      };
    `);

    // Mobile viewport check
    await session.send(
      "Emulation.setDeviceMetricsOverride",
      { width: mobile.width, height: mobile.height, deviceScaleFactor: 1, mobile: true },
      ctx.sessionId,
      timeoutMs
    );
    await sleep(150);

    const mobileMetrics = await ctx.evalJs(`
      const docEl = document.documentElement;
      const columnGroups = Array.from(document.querySelectorAll('.columns, [data-columns]'));
      const mobileColumns = columnGroups.map((g) => {
        const children = Array.from(g.children).filter((c) => getComputedStyle(c).display !== 'none');
        return children.map((c) => {
          const r = c.getBoundingClientRect();
          return { left: r.left, top: r.top, width: r.width, height: r.height };
        });
      });
      return {
        scrollWidth: docEl.scrollWidth,
        clientWidth: docEl.clientWidth,
        innerWidth: window.innerWidth,
        mobileColumns,
      };
    `);

    // Optional Theme Toggle + Cross-navigation Persistence check
    let themeResult = null;
    if (cmd.checkThemeToggle) {
      await session.send(
        "Emulation.setDeviceMetricsOverride",
        { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false },
        ctx.sessionId,
        timeoutMs
      );
      await sleep(100);
      themeResult = await ctx.evalJs(`
        ${CONTRAST_HELPERS_JS}
        const docEl = document.documentElement;
        const beforeTheme = docEl.getAttribute('data-theme') || (docEl.classList.contains('dark') ? 'dark' : 'light');
        const toggle = document.querySelector(
          '[data-theme-toggle], #theme-toggle, .theme-toggle, button[aria-label*="thème" i], button[aria-label*="theme" i], input.theme-controller, [onclick*="toggleTheme"]'
        );
        if (!toggle) {
          return { found: false, beforeTheme };
        }
        toggle.click();
        await new Promise((r) => setTimeout(r, 120));
        const afterTheme = docEl.getAttribute('data-theme') || (docEl.classList.contains('dark') ? 'dark' : 'light');
        let storedTheme = null;
        try {
          storedTheme = localStorage.getItem('h91-theme');
        } catch (_) {}
        const callouts = Array.from(document.querySelectorAll('[role="alert"], .alert, .callout'));
        const darkCalloutContrasts = callouts.map((c) => elementContrast(c)).filter((v) => v !== null);
        return {
          found: true,
          beforeTheme,
          afterTheme,
          changed: beforeTheme !== afterTheme,
          storedTheme,
          storedMatch: storedTheme === afterTheme,
          darkBodyContrast: elementContrast(document.querySelector('main, article') || document.body),
          darkCalloutContrasts,
        };
      `);

      if (themeResult?.found && cmd.themeNextUrl) {
        let scriptId = null;
        if (themeResult.storedTheme) {
          try {
            const added = await session.send(
              "Page.addScriptToEvaluateOnNewDocument",
              {
                source: `try { localStorage.setItem('h91-theme', ${JSON.stringify(themeResult.storedTheme)}); } catch (_) {}`,
              },
              ctx.sessionId,
              timeoutMs
            );
            scriptId = added?.identifier || null;
          } catch {
            scriptId = null;
          }
        }
        try {
          await ctx.navigate(cmd.themeNextUrl, 1280, 800, 200);
        } finally {
          if (scriptId) {
            await session
              .send(
                "Page.removeScriptToEvaluateOnNewDocument",
                { identifier: scriptId },
                ctx.sessionId,
                timeoutMs
              )
              .catch(() => {});
          }
        }
        const persistedTheme = await ctx.evalJs(`
          const docEl = document.documentElement;
          return docEl.getAttribute('data-theme') || (docEl.classList.contains('dark') ? 'dark' : 'light');
        `);
        themeResult.persistedAfterNav = persistedTheme;
        themeResult.persistedMatch = persistedTheme === themeResult.afterTheme;
      }
    }

    return {
      ok: true,
      url: cmd.url,
      desktop,
      mobile: mobileMetrics,
      theme: themeResult,
      consoleErrors: ctx.consoleErrors,
      pageErrors: ctx.pageErrors,
      failedRequests: ctx.failedRequests,
    };
  }, timeoutMs);
}

async function handleInspectSlides(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 25000;
  const viewports = cmd.viewports || [
    [1280, 720],
    [1440, 810],
  ];

  return session.withPage(async (ctx) => {
    const startUrl = cmd.directHash ? `${cmd.url}${cmd.directHash}` : cmd.url;
    await ctx.navigate(startUrl, viewports[0][0], viewports[0][1], 250);

    // Shim location.hash setter in obscura 0.2.4 (where location.hash = ... is a no-op,
    // while history.replaceState updates location.hash) so bespoke-hash writes are observable.
    await ctx.evalJs(`
      try {
        const orig = Object.getOwnPropertyDescriptor(location, 'hash');
        if (orig && orig.configurable) {
          const origGet = orig.get ? orig.get.bind(location) : () => '';
          const origSet = orig.set ? orig.set.bind(location) : null;
          Object.defineProperty(location, 'hash', {
            configurable: true,
            enumerable: true,
            get() { return origGet(); },
            set(v) {
              const s = String(v ?? '');
              const norm = s ? (s.startsWith('#') ? s : '#' + s) : '';
              if (origSet) origSet(norm);
              try {
                history.replaceState(null, '', norm || (location.pathname + location.search));
              } catch (_) {}
            },
          });
        }
      } catch (_) {}
    `);

    const probePre = await ctx.evalJs(`
      ${FIND_SLIDE_TRIGGER_JS}
      const trigger = findSlideTrigger();
      const presDom = document.querySelector('.presentation-container, .presentation');
      const revealElsWeb = Array.from(document.querySelectorAll('reveal, [reveal], .reveal, .bullet'));
      const webRevealVisible = revealElsWeb.every((el) => {
        const op = Number(getComputedStyle(el).opacity);
        return op > 0.8;
      });
      return {
        hasTrigger: Boolean(trigger),
        hasPresentationDom: Boolean(presDom),
        revealCountWeb: revealElsWeb.length,
        webRevealVisible,
      };
    `);

    if (!probePre.hasTrigger) {
      return {
        ok: true,
        url: cmd.url,
        hasTrigger: false,
        hasPresentationDom: probePre.hasPresentationDom,
        consoleErrors: ctx.consoleErrors,
        pageErrors: ctx.pageErrors,
        failedRequests: ctx.failedRequests,
      };
    }

    if (cmd.testDarkMode) {
      await ctx.evalJs(`
        const toggle = document.querySelector(
          '[data-theme-toggle], #theme-toggle, .theme-toggle, button[aria-label*="thème" i], button[aria-label*="theme" i], input.theme-controller, [onclick*="toggleTheme"]'
        );
        if (toggle) toggle.click();
        await new Promise((r) => setTimeout(r, 100));
      `);
    }

    const enterInfo = await ctx.evalJs(`
      ${CONTRAST_HELPERS_JS}
      ${FIND_SLIDE_TRIGGER_JS}
      window.__e2eSentinel = 1;
      const trigger = findSlideTrigger();
      trigger.click();
      await new Promise((r) => setTimeout(r, 250));
      const parent = document.querySelector('.presentation.bespoke-parent, .bespoke-parent');
      const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
      const activeIdx = slides.findIndex((s) => s.classList.contains('bespoke-active'));
      const firstSlide = slides[0];
      const coverBg = firstSlide ? getComputedStyle(firstSlide).backgroundImage : '';
      const coverHideTitle = firstSlide ? firstSlide.getAttribute('data-hide-title') === 'true' : false;
      const coverH1 = firstSlide ? firstSlide.querySelector('h1') : null;
      const coverH1Rect = coverH1 ? coverH1.getBoundingClientRect() : null;
      const coverTitleContrast = coverH1 ? elementContrast(coverH1) : null;
      const coverCard = firstSlide ? firstSlide.querySelector('.presentation-cover-card') : null;
      const coverSubtitleCount = firstSlide ? firstSlide.querySelectorAll('.presentation-subtitle').length : 0;
      const coverCardParaCount = coverCard ? coverCard.querySelectorAll('p').length : 0;
      const progressBar = document.querySelector('.bespoke-progress-bar');
      const progressWidth0 = progressBar ? progressBar.getBoundingClientRect().width : null;
      const hiddenInsidePres = Array.from(
        document.querySelectorAll('.presentation .hide-on-slides, .presentation hideonslides, .presentation .action-bar, .presentation .credits')
      ).map((el) => {
        const cs = getComputedStyle(el);
        return cs.display === 'none' || cs.visibility === 'hidden' || el.offsetParent === null;
      });
      const slideCols = Array.from(document.querySelectorAll('.presentation .columns, .presentation [data-columns]'));
      const codeFencesWithHr = Array.from(document.querySelectorAll('.presentation pre code'))
        .map((c) => c.textContent || '')
        .filter((t) => t.includes('---')).length;
      const columnSlideIndices = slides
        .map((s, i) => (s.querySelector('.columns, [data-columns]') ? i : -1))
        .filter((i) => i >= 0);
      const tableSlideIndices = slides
        .map((s, i) => (s.querySelector('table') ? i : -1))
        .filter((i) => i >= 0);
      const activeSlide = slides[activeIdx >= 0 ? activeIdx : 0];
      const scaleParent = document.querySelector('.bespoke-scale-parent');
      const scaleParentCs = scaleParent ? getComputedStyle(scaleParent) : null;
      const activeSlideCs = activeSlide ? getComputedStyle(activeSlide) : null;
      return {
        entered: Boolean(parent),
        slideCount: slides.length,
        activeSlideCount: document.querySelectorAll('.bespoke-slide.bespoke-active').length,
        activeIndex: activeIdx,
        hash: window.location.hash,
        coverBg,
        coverHideTitle,
        coverTitle: coverH1 ? coverH1.textContent.trim() : '',
        coverTitleVisible: coverH1Rect ? (coverH1Rect.width > 0 && coverH1Rect.height > 0 && coverH1Rect.bottom <= window.innerHeight + 2) : false,
        coverTitleContrast,
        coverSubtitleCount,
        coverCardParaCount,
        progressWidth0,
        allHideOnSlidesHidden: hiddenInsidePres.every(Boolean),
        slideColumnsCount: slideCols.length,
        columnSlideIndices,
        tableSlideIndices,
        codeFencesWithHr,
        activeContrast: activeSlide ? elementContrast(activeSlide) : null,
        scaleParentVisibility: scaleParentCs ? scaleParentCs.visibility : null,
        scaleParentOpacity: scaleParentCs ? parseFloat(scaleParentCs.opacity) : null,
        activeSlideVisibility: activeSlideCs ? activeSlideCs.visibility : null,
        activeSlideOpacity: activeSlideCs ? parseFloat(activeSlideCs.opacity) : null,
      };
    `);

    // Dispatch ArrowRight & check progression, progress bar, hash, and incremental bullets
    const bulletCount = await ctx.evalJs(`
      return document.querySelectorAll('.bespoke-bullet').length;
    `);
    const inactiveBulletsInit = await ctx.evalJs(`
      return document.querySelectorAll('.bespoke-bullet-inactive').length;
    `);

    const stepResults = [];
    const maxSteps = Math.min(Math.max((enterInfo.slideCount || 3) - 1, 2), 6);
    let sawBulletActivate = false;
    for (let i = 0; i < maxSteps; i++) {
      await session.send(
        "Input.dispatchKeyEvent",
        { type: "keyDown", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39 },
        ctx.sessionId,
        timeoutMs
      );
      await session.send(
        "Input.dispatchKeyEvent",
        { type: "keyUp", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39 },
        ctx.sessionId,
        timeoutMs
      );
      await sleep(120);
      const st = await ctx.evalJs(`
        const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
        const activeIdx = slides.findIndex((s) => s.classList.contains('bespoke-active'));
        const progressBar = document.querySelector('.bespoke-progress-bar');
        const activeBullets = document.querySelectorAll('.bespoke-bullet-active').length;
        const inactiveBullets = document.querySelectorAll('.bespoke-bullet-inactive').length;
        return {
          activeIndex: activeIdx,
          hash: window.location.hash,
          progressWidth: progressBar ? progressBar.getBoundingClientRect().width : null,
          activeBullets,
          inactiveBullets,
        };
      `);
      if (st.activeBullets > 0) sawBulletActivate = true;
      stepResults.push(st);
    }

    // Step backward with ArrowLeft
    await session.send(
      "Input.dispatchKeyEvent",
      { type: "keyDown", key: "ArrowLeft", code: "ArrowLeft", windowsVirtualKeyCode: 37 },
      ctx.sessionId,
      timeoutMs
    );
    await session.send(
      "Input.dispatchKeyEvent",
      { type: "keyUp", key: "ArrowLeft", code: "ArrowLeft", windowsVirtualKeyCode: 37 },
      ctx.sessionId,
      timeoutMs
    );
    await sleep(120);
    const afterLeft = await ctx.evalJs(`
      const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
      return {
        activeIndex: slides.findIndex((s) => s.classList.contains('bespoke-active')),
        hash: window.location.hash,
      };
    `);

    // Check columns side-by-side inside slides and projector viewport fit across viewports (multi-slide scan)
    const sendKey = async (key, code, keyCode, waitMs = 15) => {
      await session.send(
        "Input.dispatchKeyEvent",
        { type: "keyDown", key, code, windowsVirtualKeyCode: keyCode },
        ctx.sessionId,
        timeoutMs
      );
      await session.send(
        "Input.dispatchKeyEvent",
        { type: "keyUp", key, code, windowsVirtualKeyCode: keyCode },
        ctx.sessionId,
        timeoutMs
      );
      if (waitMs > 0) await sleep(waitMs);
    };

    const readActiveSlideFit = () =>
      ctx.evalJs(`
        ${CONTRAST_HELPERS_JS}
        const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
        const activeIdx = slides.findIndex((s) => s.classList.contains('bespoke-active'));
        const active = slides[activeIdx >= 0 ? activeIdx : 0];
        const parent = document.querySelector('.presentation.bespoke-parent, .bespoke-parent');
        const pr = parent ? parent.getBoundingClientRect() : { width: window.innerWidth, height: window.innerHeight };
        const ar = active ? active.getBoundingClientRect() : { width: 0, height: 0, bottom: 0, right: 0 };
        const colChecks = active
          ? Array.from(active.querySelectorAll('.columns, [data-columns]')).map((g) => {
              const kids = Array.from(g.children).filter((c) => getComputedStyle(c).display !== 'none');
              if (kids.length < 2) return true;
              const r0 = kids[0].getBoundingClientRect();
              const r1 = kids[1].getBoundingClientRect();
              return r0.left < r1.left && Math.abs(r0.top - r1.top) < 120;
            })
          : [];
        const tableChecks = active
          ? Array.from(active.querySelectorAll('table')).map((tbl) => {
              const cs = getComputedStyle(tbl);
              const thead = tbl.querySelector('thead');
              const tbody = tbl.querySelector('tbody');
              const tr = tbl.querySelector('tr');
              const r = tbl.getBoundingClientRect();
              const theadR = thead ? thead.getBoundingClientRect() : null;
              const tbodyR = tbody ? tbody.getBoundingClientRect() : null;
              const trR = tr ? tr.getBoundingClientRect() : null;
              return {
                display: cs.display,
                theadDisplay: thead ? getComputedStyle(thead).display : null,
                tbodyDisplay: tbody ? getComputedStyle(tbody).display : null,
                trDisplay: tr ? getComputedStyle(tr).display : null,
                width: Math.round(r.width),
                theadWidth: theadR ? Math.round(theadR.width) : null,
                tbodyWidth: tbodyR ? Math.round(tbodyR.width) : null,
                trWidth: trR ? Math.round(trR.width) : null,
              };
            })
          : [];
        return {
          activeIdx,
          slideCount: slides.length,
          parentOverflowX: parent ? parent.scrollWidth > parent.clientWidth + 2 : false,
          activeOverflowY: active ? active.scrollHeight > active.clientHeight + 8 : false,
          activeOverflowX: active ? active.scrollWidth > active.clientWidth + 4 : false,
          fitsViewport: ar.right <= window.innerWidth + 4 && ar.bottom <= window.innerHeight + 4,
          colChecks,
          tableChecks,
          activeContrast: active ? elementContrast(active) : null,
          parentBg: parent ? getComputedStyle(parent).backgroundColor : null,
          parentFg: parent ? getComputedStyle(parent).color : null,
          prWidth: pr.width,
          prHeight: pr.height,
        };
      `);

    const viewportFits = [];
    const totalSlides = enterInfo.slideCount || 0;
    const priorityTargets = new Set([
      0,
      ...(enterInfo.columnSlideIndices || []),
      ...(enterInfo.tableSlideIndices || []),
    ]);
    if (totalSlides > 0) priorityTargets.add(totalSlides - 1);
    const shouldScanDeck = Boolean(
      cmd.scanSlides || cmd.checkCodeFences || cmd.testDarkMode || priorityTargets.size > 2
    );

    for (const [vw, vh] of viewports) {
      await session.send(
        "Emulation.setDeviceMetricsOverride",
        { width: vw, height: vh, deviceScaleFactor: 1, mobile: false },
        ctx.sessionId,
        timeoutMs
      );
      await sleep(150);

      let curFit = await readActiveSlideFit();
      const targetSet = new Set(priorityTargets);
      if (curFit.activeIdx >= 0) targetSet.add(curFit.activeIdx);
      if (cmd.scanSlides && totalSlides <= 35) {
        for (let i = 0; i < totalSlides; i++) targetSet.add(i);
      }

      const scanned = new Map();
      const recordFit = (f) => {
        if (f.activeIdx >= 0 && !scanned.has(f.activeIdx)) {
          scanned.set(f.activeIdx, f);
        }
      };
      recordFit(curFit);

      if (shouldScanDeck && totalSlides > 1) {
        const sortedTargets = Array.from(targetSet).filter((i) => i >= 0 && i < totalSlides).sort((a, b) => a - b);
        const minT = sortedTargets[0];
        const maxT = sortedTargets[sortedTargets.length - 1];
        const maxBudget = totalSlides * 5 + 40;

        // Choose nearest boundary first to minimize keypresses
        const goStartFirst = curFit.activeIdx <= totalSlides / 2;
        if (goStartFirst) {
          for (let k = 0; k < maxBudget && curFit.activeIdx > minT; k++) {
            await sendKey("ArrowLeft", "ArrowLeft", 37, 12);
            curFit = await readActiveSlideFit();
            if (targetSet.has(curFit.activeIdx)) recordFit(curFit);
          }
          for (let k = 0; k < maxBudget && scanned.size < targetSet.size && curFit.activeIdx < maxT; k++) {
            await sendKey("ArrowRight", "ArrowRight", 39, 12);
            curFit = await readActiveSlideFit();
            if (targetSet.has(curFit.activeIdx)) recordFit(curFit);
          }
        } else {
          for (let k = 0; k < maxBudget && curFit.activeIdx < maxT; k++) {
            await sendKey("ArrowRight", "ArrowRight", 39, 12);
            curFit = await readActiveSlideFit();
            if (targetSet.has(curFit.activeIdx)) recordFit(curFit);
          }
          for (let k = 0; k < maxBudget && scanned.size < targetSet.size && curFit.activeIdx > minT; k++) {
            await sendKey("ArrowLeft", "ArrowLeft", 37, 12);
            curFit = await readActiveSlideFit();
            if (targetSet.has(curFit.activeIdx)) recordFit(curFit);
          }
        }
      }

      const fitsList = Array.from(scanned.values());
      const allColChecks = fitsList.flatMap((f) => f.colChecks || []);
      const contrasts = fitsList.map((f) => f.activeContrast).filter((v) => v !== null && v !== undefined);
      viewportFits.push({
        width: vw,
        height: vh,
        slidesScanned: fitsList.length,
        slideColumnsChecked: allColChecks.length,
        parentOverflowX: fitsList.some((f) => f.parentOverflowX),
        activeOverflowY: fitsList.some((f) => f.activeOverflowY),
        activeOverflowX: fitsList.some((f) => f.activeOverflowX),
        fitsViewport: fitsList.every((f) => f.fitsViewport),
        columnsHorizontalOk: allColChecks.every(Boolean),
        tableChecks: fitsList.flatMap((f) => f.tableChecks || []),
        activeContrast: contrasts.length > 0 ? Math.min(...contrasts) : null,
        parentBg: curFit.parentBg,
        parentFg: curFit.parentFg,
        prWidth: curFit.prWidth,
        prHeight: curFit.prHeight,
      });
    }

    // Test Escape clean exit without reload
    await session.send(
      "Input.dispatchKeyEvent",
      { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 },
      ctx.sessionId,
      timeoutMs
    );
    await session.send(
      "Input.dispatchKeyEvent",
      { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 },
      ctx.sessionId,
      timeoutMs
    );
    await sleep(200);

    const exitState = await ctx.evalJs(`
      const container = document.querySelector('.presentation-container');
      let hidden = true;
      if (container) {
        const cs = getComputedStyle(container);
        const r = container.getBoundingClientRect();
        hidden = cs.display === 'none' || cs.visibility === 'hidden' || (r.width === 0 && r.height === 0);
      }
      return {
        exitedCleanly: hidden,
        noForcedReload: window.__e2eSentinel === 1,
        articlePresent: Boolean(document.querySelector('main, article')),
      };
    `);

    // Optional double enter/exit check
    let doubleEnterExitOk = null;
    if (cmd.testDoubleEnterExit) {
      doubleEnterExitOk = await ctx.evalJs(`
        ${FIND_SLIDE_TRIGGER_JS}
        const trigger = findSlideTrigger();
        if (!trigger) return false;
        trigger.click();
        await new Promise((r) => setTimeout(r, 150));
        const activeCount = document.querySelectorAll('.bespoke-slide.bespoke-active').length;
        return activeCount === 1 && window.__e2eSentinel === 1;
      `);
      await session.send(
        "Input.dispatchKeyEvent",
        { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 },
        ctx.sessionId,
        timeoutMs
      );
      await sleep(150);
    }

    return {
      ok: true,
      url: cmd.url,
      hasTrigger: true,
      hasPresentationDom: probePre.hasPresentationDom,
      webRevealVisible: probePre.webRevealVisible,
      enterInfo,
      bulletCount,
      inactiveBulletsInit,
      sawBulletActivate,
      stepResults,
      afterLeft,
      viewportFits,
      exitState,
      doubleEnterExitOk,
      consoleErrors: ctx.consoleErrors,
      pageErrors: ctx.pageErrors,
      failedRequests: ctx.failedRequests,
    };
  }, timeoutMs);
}

async function handleInspectPrint(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 25000;
  const requestedLandscape = Boolean(cmd.landscape);

  return session.withPage(async (ctx) => {
    const initW = requestedLandscape ? 1280 : 794;
    const initH = requestedLandscape ? 800 : 1123;
    await ctx.navigate(cmd.url, initW, initH, cmd.checkMermaid ? 800 : 250);

    if (cmd.checkMermaid) {
      const end = Date.now() + 8000;
      while (Date.now() < end) {
        const ready = await ctx.evalJs(`
          const containers = Array.from(document.querySelectorAll('.mermaid, pre.mermaid'));
          if (containers.length === 0) return false;
          return containers.every((m) => {
            const svg = m.querySelector('svg');
            return Boolean(svg && svg.getAttribute('viewBox') && m.dataset.mermaidTheme);
          });
        `);
        if (ready) break;
        await sleep(100);
      }
    }

    if (cmd.testDarkModeFirst) {
      await ctx.evalJs(`
        const toggle = document.querySelector(
          '[data-theme-toggle], #theme-toggle, .theme-toggle, button[aria-label*="thème" i], button[aria-label*="theme" i], input.theme-controller, [onclick*="toggleTheme"]'
        );
        if (toggle) toggle.click();
        await new Promise((r) => setTimeout(r, 100));
      `);
    }

    // Unwrap @media print CSSOM rules into <style data-e2e-print>
    const printDom = await ctx.evalJs(`
      ${CONTRAST_HELPERS_JS}
      const isLandscape = ${requestedLandscape} || Boolean(document.querySelector('[data-print-layout="landscape"]'));
      const printRules = [];
      const pageRulesText = [];

      function extractMediaPrintFromCssText(cssText) {
        const re = /@media\\s+print\\b[^{]*\\{/gi;
        let m;
        while ((m = re.exec(cssText)) !== null) {
          let depth = 1;
          let i = m.index + m[0].length;
          const bodyStart = i;
          while (i < cssText.length && depth > 0) {
            const ch = cssText[i];
            if (ch === '{') depth++;
            else if (ch === '}') depth--;
            i++;
          }
          if (depth === 0) {
            const body = cssText.slice(bodyStart, i - 1).trim();
            if (body) printRules.push(body);
          }
        }
      }

      for (const sheet of Array.from(document.styleSheets)) {
        let rules;
        try {
          rules = sheet.cssRules;
        } catch {
          continue;
        }
        if (!rules) continue;
        for (const rule of Array.from(rules)) {
          const typeName = rule.constructor ? rule.constructor.name : '';
          if ((typeName === 'CSSMediaRule' || rule.media) && rule.cssRules) {
            const mediaText = (rule.media && rule.media.mediaText) || rule.conditionText || '';
            if (/\\bprint\\b/i.test(mediaText)) {
              for (const inner of Array.from(rule.cssRules || [])) {
                if (inner.cssText && /@page/i.test(inner.cssText)) {
                  pageRulesText.push(inner.cssText);
                } else if (inner.cssText) {
                  printRules.push(inner.cssText);
                }
              }
              continue;
            }
          }
          const txt = rule.cssText || '';
          if (/@page/i.test(txt)) {
            pageRulesText.push(txt);
          }
          if (/@media\\s+print\\b/i.test(txt)) {
            extractMediaPrintFromCssText(txt);
          }
        }
      }

      // Also scan same-origin linked CSS text + CSSOM pageRulesText for @page declarations
      const cssHrefs = Array.from(document.querySelectorAll('link[rel="stylesheet"]'))
        .map((l) => {
          try {
            return new URL(l.getAttribute('href') || l.href || '', location.href).href;
          } catch {
            return '';
          }
        })
        .filter((h) => h && h.startsWith(location.origin));
      const allPageCssText = pageRulesText.join('\\n');
      let rawCssPageLandscape = /landscape/i.test(allPageCssText);
      let rawCssRunningBoxes = /@top-right/i.test(allPageCssText) && /@bottom-left/i.test(allPageCssText) && /@bottom-right/i.test(allPageCssText) && /polycopie-page/i.test(allPageCssText);
      for (const href of cssHrefs) {
        try {
          const res = await fetch(href);
          if (res.ok) {
            const txt = await res.text();
            if (/@page[^}]*landscape/i.test(txt)) {
              rawCssPageLandscape = true;
            }
            if (/@top-right/i.test(txt) && /@bottom-left/i.test(txt) && /@bottom-right/i.test(txt) && /polycopie-page/i.test(txt)) {
              rawCssRunningBoxes = true;
            }
          }
        } catch {
          // ignore
        }
      }

      const styleEl = document.createElement('style');
      styleEl.setAttribute('data-e2e-print', '1');
      styleEl.textContent = printRules.join('\\n');
      document.head.appendChild(styleEl);
      await new Promise((r) => setTimeout(r, 80));

      const isEffectivelyHidden = (el) => {
        let cur = el;
        while (cur && cur.nodeType === 1) {
          const cs = getComputedStyle(cur);
          if (cs.display === 'none' || cs.visibility === 'hidden') return true;
          cur = cur.parentElement;
        }
        const r = el.getBoundingClientRect();
        return r.width === 0 && r.height === 0;
      };

      const checkHidden = (sel) => {
        const els = Array.from(document.querySelectorAll(sel));
        if (els.length === 0) return { present: false, allHidden: true };
        const allHidden = els.every((el) => isEffectivelyHidden(el));
        return { present: true, count: els.length, allHidden };
      };

      const printCssText = printRules.join('\\n');
      const hasCssPagebreakRule = /\\.pagebreak\\b[^}]*(?:break-before\\s*:\\s*page|page-break-before\\s*:\\s*always)/i.test(printCssText);
      const hasCssBreakInsideRule = /(?:break-inside|page-break-inside)\\s*:\\s*avoid/i.test(printCssText);

      const docEl = document.documentElement;
      const presHidden = checkHidden('.presentation-container, .presentation.bespoke-parent');
      const preEls = Array.from(document.querySelectorAll('main pre, article pre'));
      const preOverflow = preEls.filter((p) => p.scrollWidth > p.clientWidth + 4).length;
      const preWrapped = preEls.every((p) => {
        const ws = getComputedStyle(p).whiteSpace || '';
        return ws.includes('pre-wrap') || ws.includes('break-spaces') || p.scrollWidth <= p.clientWidth + 4;
      });
      const pagebreaks = Array.from(document.querySelectorAll('.pagebreak')).map((pb) => {
        const cs = getComputedStyle(pb);
        return (
          cs.breakBefore === 'page' ||
          cs.pageBreakBefore === 'always' ||
          hasCssPagebreakRule
        );
      });
      const breakInsideEls = Array.from(
        document.querySelectorAll('main .callout, main .alert, main table, main figure, article .callout, article .alert, article table, article figure')
      );
      const breakInsideAvoidRatio = breakInsideEls.length === 0
        ? 1
        : breakInsideEls.filter((el) => {
            const cs = getComputedStyle(el);
            return cs.breakInside === 'avoid' || cs.pageBreakInside === 'avoid' || hasCssBreakInsideRule;
          }).length / breakInsideEls.length;

      const articleEl = document.querySelector('main article, article, main') || document.body;
      const articleContrast = elementContrast(articleEl);
      const articleVisible = getComputedStyle(articleEl).display !== 'none';
      const mermaidPrintRects = Array.from(document.querySelectorAll('.mermaid svg')).map((s) => {
        const r = s.getBoundingClientRect();
        return { width: Math.round(r.width), height: Math.round(r.height), top: Math.round(r.top), bottom: Math.round(r.bottom) };
      });
      const printCoverEl = document.querySelector('.print-cover-page');
      const printCoverVisible = printCoverEl ? !isEffectivelyHidden(printCoverEl) : false;
      const printCoverText = printCoverEl ? (printCoverEl.textContent || '').trim() : '';
      const sommaireAnchorCount = Array.from(document.querySelectorAll('article .prose a[href^="#"], main .prose a[href^="#"]')).length;
      const topLeftContents = [];
      for (const stEl of Array.from(document.querySelectorAll('style[media="print"]'))) {
        const raw = stEl.textContent || '';
        const m = /@top-left\\s*\\{\\s*content\\s*:\\s*("(?:\\\\.|[^"\\\\])*")\\s*;?/i.exec(raw);
        if (m) {
          const probeStyle = document.createElement('style');
          probeStyle.textContent = '.e2e-topleft-probe::before { content: ' + m[1] + '; }';
          const probeEl = document.createElement('span');
          probeEl.className = 'e2e-topleft-probe';
          document.head.appendChild(probeStyle);
          document.body.appendChild(probeEl);
          const evaluated = getComputedStyle(probeEl, '::before').content;
          probeEl.remove();
          probeStyle.remove();
          topLeftContents.push({ raw: m[1], evaluated });
        }
      }

      return {
        unwrappedRuleCount: printRules.length,
        hasLandscapeAttr: Boolean(document.querySelector('[data-print-layout="landscape"]')),
        rawCssPageLandscape,
        rawCssRunningBoxes,
        topLeftContents,
        hasPrintCoverPage: Boolean(printCoverEl),
        printCoverVisible,
        printCoverText,
        sommaireAnchorCount,
        scrollWidth: docEl.scrollWidth,
        clientWidth: docEl.clientWidth,
        innerWidth: window.innerWidth,
        header: checkHidden('header:not(article header):not(main header):not(.presentation header), .navbar:not(article .navbar):not(main .navbar)'),
        footer: checkHidden('footer:not(article footer):not(main footer):not(.presentation footer), footer.footer'),
        aside: checkHidden('aside:not(.presentation aside)'),
        nav: checkHidden('nav:not(article nav):not(main nav):not(.presentation nav)'),
        toc: checkHidden('#TableOfContents, .toc, nav[aria-label*="table" i]'),
        actionBar: checkHidden('.action-bar, [data-print-trigger], [data-slides-trigger], button[onclick*="window.print"], button[onclick*="startPresentation"]'),
        presentation: presHidden,
        articleVisible,
        articleContrast,
        preCount: preEls.length,
        preOverflow,
        preWrapped,
        pagebreakCount: pagebreaks.length,
        pagebreaksOk: pagebreaks.every(Boolean),
        breakInsideAvoidRatio,
        mermaidPrintRects,
      };
    `);

    let pdfInfo = null;
    if (cmd.printPdf) {
      await ctx.evalJs(`document.querySelector('style[data-e2e-print]')?.remove();`);
      const pdfParams = {
        printBackground: true,
        landscape: requestedLandscape || printDom.hasLandscapeAttr,
        preferCSSPageSize: false,
        paperWidth: cmd.paperWidth ?? 8.27,
        paperHeight: cmd.paperHeight ?? 11.69,
        scale: cmd.scale ?? 1.0,
      };
      for (const k of ["marginTop", "marginBottom", "marginLeft", "marginRight"]) {
        if (cmd[k] !== undefined && cmd[k] !== null) {
          pdfParams[k] = cmd[k];
        }
      }
      const pdfRes = await session.send(
        "Page.printToPDF",
        pdfParams,
        ctx.sessionId,
        timeoutMs
      );
      const b64 = pdfRes?.data || "";
      const buf = Buffer.from(b64, "base64");
      pdfInfo = {
        byteLength: buf.length,
        validHeader: buf.subarray(0, 5).toString("ascii") === "%PDF-",
        pageCount: (buf.toString("latin1").match(/\/Type\s*\/Page\b(?!s)/g) || []).length,
        obscuraCapabilities: pdfRes?.obscuraCapabilities || null,
      };
    }

    return {
      ok: true,
      url: cmd.url,
      printDom,
      pdfInfo,
      consoleErrors: ctx.consoleErrors,
      pageErrors: ctx.pageErrors,
      failedRequests: ctx.failedRequests,
    };
  }, timeoutMs);
}

async function handleInspectDeckAllSlides(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 25000;
  return session.withPage(async (ctx) => {
    await ctx.navigate(cmd.url, 1280, 720, 250);
    const entered = await ctx.evalJs(`
      ${FIND_SLIDE_TRIGGER_JS}
      const t = findSlideTrigger();
      if (!t) return false;
      t.click();
      await new Promise((r) => setTimeout(r, 250));
      return Boolean(document.querySelector('.presentation.bespoke-parent'));
    `);
    if (!entered) {
      return { ok: false, url: cmd.url, error: "Failed to enter presentation mode" };
    }

    const slideScan = await ctx.evalJs(`
      const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
      const scaleParent = document.querySelector('.bespoke-scale-parent');
      const spCs = scaleParent ? getComputedStyle(scaleParent) : null;
      const out = [];
      for (let i = 0; i < slides.length; i++) {
        if (window.deck) window.deck.slide(i);
        await new Promise((r) => requestAnimationFrame(r));
        const s = slides[i];
        const sCs = getComputedStyle(s);
        const heading = (s.querySelector('h1, h2, h3')?.textContent || '').trim().slice(0, 60);
        const tableChecks = Array.from(s.querySelectorAll('table')).map((tbl) => {
          const cs = getComputedStyle(tbl);
          const thead = tbl.querySelector('thead');
          const tbody = tbl.querySelector('tbody');
          const tr = tbl.querySelector('tr');
          return {
            display: cs.display,
            theadDisplay: thead ? getComputedStyle(thead).display : null,
            tbodyDisplay: tbody ? getComputedStyle(tbody).display : null,
            trDisplay: tr ? getComputedStyle(tr).display : null,
            width: Math.round(tbl.getBoundingClientRect().width),
            theadWidth: thead ? Math.round(thead.getBoundingClientRect().width) : null,
            tbodyWidth: tbody ? Math.round(tbody.getBoundingClientRect().width) : null,
            trWidth: tr ? Math.round(tr.getBoundingClientRect().width) : null,
          };
        });
        out.push({
          index: i,
          scrollHeight: s.scrollHeight,
          clientHeight: s.clientHeight,
          scrollWidth: s.scrollWidth,
          clientWidth: s.clientWidth,
          visibility: sCs.visibility,
          opacity: parseFloat(sCs.opacity),
          scaleParentVisibility: spCs ? spCs.visibility : null,
          scaleParentOpacity: spCs ? parseFloat(spCs.opacity) : null,
          tableChecks,
          heading,
        });
      }
      if (window.deck) window.deck.slide(0);
      await new Promise((r) => requestAnimationFrame(r));
      return { slideCount: slides.length, slides: out };
    `);

    const scaleChecks = [];
    if (Array.isArray(cmd.scaleViewports)) {
      for (const [vw, vh] of cmd.scaleViewports) {
        await session.send(
          "Emulation.setDeviceMetricsOverride",
          { width: vw, height: vh, deviceScaleFactor: 1, mobile: vw < 600 },
          ctx.sessionId,
          timeoutMs
        );
        await ctx.evalJs(`
          window.dispatchEvent(new Event('resize'));
          await new Promise((r) => setTimeout(r, 150));
        `);
        const sc = await ctx.evalJs(`
          const sp = document.querySelector('.bespoke-scale-parent');
          const active = document.querySelector('.bespoke-slide.bespoke-active') || document.querySelector('.bespoke-slide');
          const r = active ? active.getBoundingClientRect() : { width: 0, height: 0, left: 0, right: 0 };
          return {
            transform: sp ? sp.style.transform : '',
            slideWidth: Number(r.width.toFixed(2)),
            slideHeight: Number(r.height.toFixed(2)),
            slideLeft: Number(r.left.toFixed(2)),
            slideRight: Number(r.right.toFixed(2)),
          };
        `);
        scaleChecks.push({ width: vw, height: vh, ...sc });
      }
    }

    return {
      ok: true,
      url: cmd.url,
      slideCount: slideScan.slideCount,
      slides: slideScan.slides,
      scaleChecks,
      consoleErrors: ctx.consoleErrors,
      pageErrors: ctx.pageErrors,
      failedRequests: ctx.failedRequests,
    };
  }, timeoutMs);
}

async function handleInspectRouteAudit(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 15000;
  return session.withPage(async (ctx) => {
    await ctx.navigate(cmd.url, 1280, 800, 150);
    const desktop = await ctx.evalJs(`
      ${CONTRAST_HELPERS_JS}
      const imgs = Array.from(document.querySelectorAll('img'));
      const brokenImages = imgs.filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.getAttribute('src') || '');
      const imgMissingAlt = imgs.filter((i) => !i.hasAttribute('alt')).length;
      const pFigureCount = Array.from(document.querySelectorAll('p')).filter((p) => Boolean(p.querySelector('figure'))).length;
      const credits = Array.from(document.querySelectorAll('.credits')).map((el) => ({
        contrast: elementContrast(el),
        linkContrasts: Array.from(el.querySelectorAll('a')).map((a) => elementContrast(a)),
      }));
      const callouts = Array.from(document.querySelectorAll('.callout, .alert'))
        .filter((el) => !el.closest('.presentation'))
        .map((el) => {
          const titleEl = el.querySelector('.font-bold');
          const titleCodeEls = Array.from(el.querySelectorAll('.font-bold code'));
          const bodyEl = el.querySelector('.callout-body');
          return {
            classes: el.className || '',
            contrast: elementContrast(el),
            titleContrast: titleEl ? elementContrast(titleEl) : null,
            titleCodeContrasts: titleCodeEls.map((c) => elementContrast(c)).filter((v) => v !== null),
            bodyContrast: bodyEl ? elementContrast(bodyEl) : null,
          };
        });
      const badges = Array.from(document.querySelectorAll('.badge-info, .badge-success, .badge-warning, .badge-error'))
        .filter((el) => !el.closest('.presentation'))
        .map((el) => ({
          classes: el.className || '',
          contrast: elementContrast(el),
        }));
      const h1 = document.querySelector('h1');
      const h1Rect = h1 ? h1.getBoundingClientRect() : null;
      return {
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        brokenImages,
        imgMissingAlt,
        pFigureCount,
        credits,
        callouts,
        badges,
        h1Info: {
          exists: Boolean(h1),
          inMain: Boolean(h1 && h1.closest('main')),
          inHeader: Boolean(h1 && h1.closest('header')),
          left: h1Rect ? Number(h1Rect.left.toFixed(2)) : null,
        },
      };
    `);

    await session.send(
      "Emulation.setDeviceMetricsOverride",
      { width: 375, height: 812, deviceScaleFactor: 1, mobile: true },
      ctx.sessionId,
      timeoutMs
    );
    await sleep(100);
    const mobile = await ctx.evalJs(`
      return {
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
      };
    `);

    let dark = null;
    if (cmd.checkDark !== false) {
      await session.send(
        "Emulation.setDeviceMetricsOverride",
        { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false },
        ctx.sessionId,
        timeoutMs
      );
      dark = await ctx.evalJs(`
        ${CONTRAST_HELPERS_JS}
        const toggle = document.querySelector('[data-theme-toggle]');
        if (!toggle) return { found: false };
        toggle.click();
        await new Promise((r) => setTimeout(r, 120));
        const theme = document.documentElement.getAttribute('data-theme');
        const credits = Array.from(document.querySelectorAll('.credits')).map((el) => ({
          contrast: elementContrast(el),
          linkContrasts: Array.from(el.querySelectorAll('a')).map((a) => elementContrast(a)),
        }));
        const callouts = Array.from(document.querySelectorAll('.callout, .alert'))
          .filter((el) => !el.closest('.presentation'))
          .map((el) => {
            const titleEl = el.querySelector('.font-bold');
            const titleCodeEls = Array.from(el.querySelectorAll('.font-bold code'));
            const bodyEl = el.querySelector('.callout-body');
            return {
              classes: el.className || '',
              contrast: elementContrast(el),
              titleContrast: titleEl ? elementContrast(titleEl) : null,
              titleCodeContrasts: titleCodeEls.map((c) => elementContrast(c)).filter((v) => v !== null),
              bodyContrast: bodyEl ? elementContrast(bodyEl) : null,
            };
          });
        const badges = Array.from(document.querySelectorAll('.badge-info, .badge-success, .badge-warning, .badge-error'))
          .filter((el) => !el.closest('.presentation'))
          .map((el) => ({
            classes: el.className || '',
            contrast: elementContrast(el),
          }));
        const uiIcons = Array.from(document.querySelectorAll('.h91-ui-icon'))
          .filter((el) => !el.closest('.presentation'))
          .map((el) => ({
            tag: el.tagName.toLowerCase(),
            fill: el.getAttribute('fill') || getComputedStyle(el).fill || '',
            contrast: elementContrast(el),
          }));
        const alertIcons = Array.from(document.querySelectorAll('.callout img, .alert img'))
          .map((el) => ({ src: el.getAttribute('src') || '', filter: getComputedStyle(el).filter }));
        const presIcons = Array.from(document.querySelectorAll('.presentation .h91-ui-icon'))
          .map((el) => ({
            tag: el.tagName.toLowerCase(),
            contrast: elementContrast(el),
          }));
        return { found: true, theme, credits, callouts, badges, uiIcons, alertIcons, presIcons };
      `);
    }

    return {
      ok: true,
      url: cmd.url,
      desktop,
      mobile,
      dark,
      consoleErrors: ctx.consoleErrors,
      pageErrors: ctx.pageErrors,
      failedRequests: ctx.failedRequests,
    };
  }, timeoutMs);
}

async function handleInspectSlideEdges(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 25000;
  const hashResults = [];
  for (const h of ["#0", "#1", "#invalid"]) {
    const r = await session.withPage(async (ctx) => {
      await ctx.navigate(`${cmd.url}${h}`, 1280, 720, 200);
      return ctx.evalJs(`
        ${FIND_SLIDE_TRIGGER_JS}
        const t = findSlideTrigger();
        if (t) t.click();
        await new Promise((r) => setTimeout(r, 200));
        const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
        return {
          hashInput: ${JSON.stringify(h)},
          activeIndex: slides.findIndex((s) => s.classList.contains('bespoke-active')),
          activeCount: document.querySelectorAll('.bespoke-slide.bespoke-active').length,
          counter: document.getElementById('presentation-counter')?.textContent || '',
        };
      `);
    }, timeoutMs);
    hashResults.push(r);
  }

  const queryRes = await session.withPage(async (ctx) => {
    await ctx.navigate(`${cmd.url}?slides=1`, 1280, 720, 250);
    const entered = await ctx.evalJs(`
      const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
      const hdr = document.querySelector('header');
      return {
        entered: Boolean(document.querySelector('.presentation.bespoke-parent')),
        activeIndex: slides.findIndex((s) => s.classList.contains('bespoke-active')),
        headerHiddenWhilePresenting: hdr ? (getComputedStyle(hdr).visibility === 'hidden' || getComputedStyle(hdr).display === 'none') : true,
      };
    `);
    await session.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }, ctx.sessionId, timeoutMs);
    await session.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }, ctx.sessionId, timeoutMs);
    await sleep(180);
    const searchAfterEscape = await ctx.evalJs(`return window.location.search;`);
    return { ...entered, searchAfterEscape };
  }, timeoutMs);

  const interactRes = await session.withPage(async (ctx) => {
    await ctx.navigate(cmd.url, 1280, 720, 250);
    await ctx.evalJs(`
      ${FIND_SLIDE_TRIGGER_JS}
      window.scrollTo(0, 600);
      await new Promise((r) => setTimeout(r, 50));
      const t = findSlideTrigger();
      window.__e2eTrigger = t;
      t.focus();
      t.click();
      await new Promise((r) => setTimeout(r, 250));
    `);

    const beforeKeys = await ctx.evalJs(`
      const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
      return {
        scrollY: Math.round(window.scrollY),
        activeIndex: slides.findIndex((s) => s.classList.contains('bespoke-active')),
        activeBullets: document.querySelectorAll('.bespoke-bullet-active').length,
      };
    `);

    // Space key advance
    await session.send("Input.dispatchKeyEvent", { type: "keyDown", key: " ", code: "Space", windowsVirtualKeyCode: 32 }, ctx.sessionId, timeoutMs);
    await session.send("Input.dispatchKeyEvent", { type: "keyUp", key: " ", code: "Space", windowsVirtualKeyCode: 32 }, ctx.sessionId, timeoutMs);
    await sleep(120);

    const afterSpace = await ctx.evalJs(`
      const slides = Array.from(document.querySelectorAll('.bespoke-slide'));
      return {
        activeIndex: slides.findIndex((s) => s.classList.contains('bespoke-active')),
        activeBullets: document.querySelectorAll('.bespoke-bullet-active').length,
      };
    `);

    // Ctrl+K while presenting must NOT open #search-modal
    await session.send("Input.dispatchKeyEvent", { type: "keyDown", key: "k", code: "KeyK", windowsVirtualKeyCode: 75, modifiers: 2 }, ctx.sessionId, timeoutMs);
    await session.send("Input.dispatchKeyEvent", { type: "keyUp", key: "k", code: "KeyK", windowsVirtualKeyCode: 75, modifiers: 2 }, ctx.sessionId, timeoutMs);
    await sleep(120);

    const searchModalOpenWhilePresenting = await ctx.evalJs(`
      return Boolean(document.getElementById('search-modal')?.open);
    `);

    // Escape exits and restores scrollY + trigger focus + body overflow + hash
    await session.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }, ctx.sessionId, timeoutMs);
    await session.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }, ctx.sessionId, timeoutMs);
    await sleep(180);

    const afterEscape = await ctx.evalJs(`
      const container = document.querySelector('.presentation-container');
      const cs = container ? getComputedStyle(container) : null;
      return {
        hidden: !container || cs.display === 'none',
        scrollY: Math.round(window.scrollY),
        focusRestored: document.activeElement === window.__e2eTrigger,
        bodyOverflow: document.body.style.overflow,
        hash: window.location.hash,
      };
    `);

    return { beforeKeys, afterSpace, searchModalOpenWhilePresenting, afterEscape };
  }, timeoutMs);

  return { ok: true, url: cmd.url, hashResults, queryRes, interactRes };
}

async function handleInspectSearchAndMermaid(session, cmd) {
  const timeoutMs = cmd.timeoutMs || 25000;
  const searchRes = await session.withPage(async (ctx) => {
    await ctx.navigate(cmd.searchUrl, 1280, 800, 200);
    const out = await ctx.evalJs(`
      const openBtn = document.getElementById('search-open-btn');
      const modal = document.getElementById('search-modal');
      const input = document.getElementById('search-input');
      const resultsEl = document.getElementById('search-results');
      if (!openBtn || !modal || !input || !resultsEl) return { ready: false };
      openBtn.click();
      await new Promise((r) => setTimeout(r, 150));
      const modalOpen = Boolean(modal.open);
      input.value = 'PostgreSQL';
      input.dispatchEvent(new Event('input', { bubbles: true }));
      const deadline = Date.now() + 3000;
      let links = [];
      while (Date.now() < deadline) {
        links = Array.from(resultsEl.querySelectorAll('a'));
        if (links.length > 0) break;
        await new Promise((r) => setTimeout(r, 50));
      }
      const linkInfos = links.map((a) => ({ href: a.getAttribute('href') || '', text: (a.textContent || '').trim() }));

      input.value = '<img src=x onerror=alert(1)>';
      input.dispatchEvent(new Event('input', { bubbles: true }));
      await new Promise((r) => setTimeout(r, 150));
      const injectedImgs = resultsEl.querySelectorAll('img').length;
      return { ready: true, modalOpen, linkCount: linkInfos.length, linkInfos: linkInfos.slice(0, 5), injectedImgs };
    `);
    return { ...out, consoleErrors: ctx.consoleErrors, pageErrors: ctx.pageErrors, failedRequests: ctx.failedRequests };
  }, timeoutMs);

  const mermaidRes = await session.withPage(async (ctx) => {
    await ctx.navigate(cmd.mermaidUrl, 1280, 800, 400);
    const res = await ctx.evalJs(`
      const waitSvg = async () => {
        const end = Date.now() + 8000;
        while (Date.now() < end) {
          const el = document.querySelector('.mermaid svg, pre.mermaid svg');
          if (el && el.getAttribute('viewBox')) return el;
          await new Promise((r) => setTimeout(r, 80));
        }
        return null;
      };
      const readSvgState = (m, svg) => {
        const r = svg.getBoundingClientRect();
        let bbox = null;
        try {
          const bb = svg.getBBox();
          bbox = { x: bb.x, y: bb.y, width: bb.width, height: bb.height };
        } catch (_) {}
        return {
          theme: m.dataset.mermaidTheme,
          hasSvg: true,
          height: Math.round(r.height),
          viewBox: svg.getAttribute('viewBox'),
          bbox,
        };
      };
      const waitTheme = async (expected) => {
        const end = Date.now() + 8000;
        while (Date.now() < end) {
          const m = document.querySelector('.mermaid, pre.mermaid');
          const svg = document.querySelector('.mermaid svg, pre.mermaid svg');
          if (
            m &&
            svg &&
            m.dataset.mermaidTheme === expected &&
            m.getAttribute('data-processed') === 'true' &&
            svg.getAttribute('viewBox')
          ) {
            return readSvgState(m, svg);
          }
          await new Promise((r) => setTimeout(r, 80));
        }
        const m = document.querySelector('.mermaid, pre.mermaid');
        const svg = document.querySelector('.mermaid svg, pre.mermaid svg');
        if (m && svg) return readSvgState(m, svg);
        return { theme: m ? m.dataset.mermaidTheme : null, hasSvg: Boolean(svg), height: 0, viewBox: null, bbox: null };
      };

      await waitSvg();
      const initial = await waitTheme('neutral');
      const toggle = document.querySelector('[data-theme-toggle]');
      if (!toggle) return { foundToggle: false, initial };
      toggle.click();
      const afterDark = await waitTheme('dark');
      toggle.click();
      const afterLight = await waitTheme('neutral');
      return { foundToggle: true, initial, afterDark, afterLight };
    `);
    return { ...res, consoleErrors: ctx.consoleErrors, pageErrors: ctx.pageErrors, failedRequests: ctx.failedRequests };
  }, timeoutMs);

  return { ok: true, searchRes, mermaidRes };
}

async function main() {
  const session = new ObscuraSession();
  await session.start();

  const cleanup = async () => {
    await session.stop();
    process.exit(0);
  };
  process.on("SIGINT", cleanup);
  process.on("SIGTERM", cleanup);

  const rl = readline.createInterface({
    input: process.stdin,
    crlfDelay: Infinity,
  });

  for await (const line of rl) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    let cmd;
    try {
      cmd = JSON.parse(trimmed);
    } catch (err) {
      process.stdout.write(JSON.stringify({ ok: false, error: `Invalid JSON: ${err.message}` }) + "\n");
      continue;
    }

    try {
      let result;
      if (cmd.op === "ping") {
        result = { ok: true, pong: true };
      } else if (cmd.op === "inspectPage") {
        result = await handleInspectPage(session, cmd);
      } else if (cmd.op === "inspectSlides") {
        result = await handleInspectSlides(session, cmd);
      } else if (cmd.op === "inspectPrint") {
        result = await handleInspectPrint(session, cmd);
      } else if (cmd.op === "inspectDeckAllSlides") {
        result = await handleInspectDeckAllSlides(session, cmd);
      } else if (cmd.op === "inspectRouteAudit") {
        result = await handleInspectRouteAudit(session, cmd);
      } else if (cmd.op === "inspectSlideEdges") {
        result = await handleInspectSlideEdges(session, cmd);
      } else if (cmd.op === "inspectSearchAndMermaid") {
        result = await handleInspectSearchAndMermaid(session, cmd);
      } else {
        result = { ok: false, error: `Unknown op: ${cmd.op}` };
      }
      process.stdout.write(JSON.stringify(result) + "\n");
    } catch (err) {
      process.stdout.write(
        JSON.stringify({
          ok: false,
          op: cmd.op,
          url: cmd.url,
          error: err?.stack || err?.message || String(err),
        }) + "\n"
      );
    }
  }

  await session.stop();
}

main().catch((err) => {
  process.stderr.write(`cdp_probe fatal: ${err?.stack || String(err)}\n`);
  process.exit(1);
});
