import bespoke from "bespoke";
import keys from "bespoke-keys";
import classes from "bespoke-classes";
import progress from "bespoke-progress";
import touch from "bespoke-touch";
import bullets from "bespoke-bullets";
import scale from "bespoke-scale";
import hash from "bespoke-hash";

let deck = null;
let isPresenting = false;
let enteredFullscreen = false;
let lastTriggerEl = null;
let savedScrollY = 0;
let suppressInitialHashSync = false;

function updateCounter(index) {
  const counter = document.getElementById("presentation-counter");
  if (counter && deck) {
    counter.textContent = `${index + 1} / ${deck.slides.length}`;
  }
}

function syncActiveCover(slideEl) {
  const container = document.querySelector(".presentation-container");
  if (container) {
    container.classList.toggle("has-active-cover", Boolean(slideEl?.classList?.contains("has-cover")));
  }
}

function syncSlideHash(index) {
  try {
    const nextHash = `#${index + 1}`;
    if (window.location.hash !== nextHash) {
      history.replaceState(null, "", window.location.pathname + window.location.search + nextHash);
    }
  } catch (_) {}
}

function gatePlugin(deckInstance) {
  const guard = () => isPresenting;
  deckInstance.on("next", guard);
  deckInstance.on("prev", guard);
  deckInstance.on("slide", guard);
  deckInstance.on("activate", (e) => {
    if (!isPresenting) return false;
    updateCounter(e.index);
    syncActiveCover(e.slide);
    if (!suppressInitialHashSync) {
      syncSlideHash(e.index);
    }
    requestAnimationFrame(() => {
      window.dispatchEvent(new CustomEvent("h91:render-mermaid", { detail: { container: e.slide } }));
    });
  });
}

function startPresentation(selector) {
  const presentation = document.querySelector(selector);
  if (!presentation) return;
  const container = presentation.closest(".presentation-container");
  if (!container) return;

  lastTriggerEl = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  savedScrollY = window.scrollY;
  isPresenting = true;
  suppressInitialHashSync = Boolean(window.location.hash);
  document.body.classList.add("is-presenting");
  container.classList.remove("hidden");
  container.classList.add("is-presenting");
  document.body.style.overflow = "hidden";

  if (!deck) {
    const plugins = [
      gatePlugin,
      keys(),
      classes(),
      progress(),
      touch(),
      bullets("reveal, reveal li, [reveal] > :not(ul):not(ol), [reveal] li, .bullet, .fragment"),
      scale("transform"),
      hash(),
    ];
    deck = bespoke.from(presentation, plugins);
    window.deck = deck;
    updateCounter(deck.slide());
    syncActiveCover(deck.slides[deck.slide()]);
    setTimeout(() => {
      suppressInitialHashSync = false;
      if (isPresenting && deck) {
        const idx = deck.slide();
        updateCounter(idx);
        syncActiveCover(deck.slides[idx]);
        syncSlideHash(idx);
      }
    }, 0);
  } else {
    suppressInitialHashSync = false;
    window.dispatchEvent(new Event("resize"));
    const hashNum = parseInt(window.location.hash.slice(1), 10);
    if (!Number.isNaN(hashNum) && hashNum >= 1 && hashNum <= deck.slides.length) {
      deck.slide(hashNum - 1);
    } else {
      deck.slide(0);
    }
    const idx = deck.slide();
    updateCounter(idx);
    syncActiveCover(deck.slides[idx]);
    syncSlideHash(idx);
  }

  requestAnimationFrame(() => {
    window.dispatchEvent(new CustomEvent("h91:render-mermaid", { detail: { container: presentation } }));
  });

  if (container.requestFullscreen && !document.fullscreenElement) {
    container
      .requestFullscreen()
      .then(() => {
        enteredFullscreen = true;
      })
      .catch(() => {
        enteredFullscreen = false;
      });
  }
}

function exitPresentation() {
  if (!isPresenting) return;
  isPresenting = false;
  suppressInitialHashSync = false;

  const container = document.querySelector(".presentation-container");
  if (container) {
    container.classList.remove("is-presenting", "has-active-cover");
    container.classList.add("hidden");
  }
  document.body.classList.remove("is-presenting");
  document.body.style.overflow = "";

  if (document.fullscreenElement && document.exitFullscreen) {
    document.exitFullscreen().catch(() => {});
  }
  enteredFullscreen = false;

  try {
    const url = new URL(window.location.href);
    let changed = false;
    if (url.searchParams.has("slides")) {
      url.searchParams.delete("slides");
      changed = true;
    }
    if (url.hash) {
      url.hash = "";
      changed = true;
    }
    if (changed) {
      history.replaceState(null, "", url.pathname + url.search);
    }
  } catch (_) {}

  if (savedScrollY > 0 && Math.abs(window.scrollY - savedScrollY) > 2) {
    window.scrollTo(0, savedScrollY);
  }

  if (lastTriggerEl && typeof lastTriggerEl.focus === "function") {
    try {
      lastTriggerEl.focus({ preventScroll: true });
    } catch (_) {}
  }
  lastTriggerEl = null;
}

window.startPresentation = startPresentation;
window.exitPresentation = exitPresentation;

document.addEventListener("fullscreenchange", () => {
  if (enteredFullscreen && !document.fullscreenElement && isPresenting) {
    exitPresentation();
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && isPresenting) {
    e.preventDefault();
    exitPresentation();
  }
  const presActive = isPresenting || Boolean(document.querySelector(".presentation-container.is-presenting .bespoke-parent"));
  if (!presActive && (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    const modal = document.getElementById("search-modal");
    if (modal && typeof modal.showModal === "function") {
      modal.showModal();
      loadSearchIndex();
      const input = document.getElementById("search-input");
      if (input) setTimeout(() => input.focus(), 20);
    }
  }
});

/* Theme Toggle */
function syncThemeIcons(theme) {
  document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
    const lightIcon = btn.querySelector(".theme-icon-light");
    const darkIcon = btn.querySelector(".theme-icon-dark");
    if (theme === "h91-dark") {
      lightIcon?.classList.remove("hidden");
      darkIcon?.classList.add("hidden");
    } else {
      lightIcon?.classList.add("hidden");
      darkIcon?.classList.remove("hidden");
    }
  });
}

function initThemeToggle() {
  const current = document.documentElement.getAttribute("data-theme") || "h91-light";
  syncThemeIcons(current);
  document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const active = document.documentElement.getAttribute("data-theme") || "h91-light";
      const next = active === "h91-dark" ? "h91-light" : "h91-dark";
      document.documentElement.setAttribute("data-theme", next);
      try {
        localStorage.setItem("h91-theme", next);
      } catch (_) {}
      syncThemeIcons(next);
      window.dispatchEvent(new CustomEvent("h91:theme-changed", { detail: { theme: next } }));
    });
  });
}

/* Navbar Dropdowns: close others & close on outside click */
function initDropdowns() {
  const dropdowns = Array.from(document.querySelectorAll("details.nav-dropdown, header details.dropdown"));
  dropdowns.forEach((d) => {
    d.addEventListener("toggle", () => {
      if (d.open) {
        dropdowns.forEach((other) => {
          if (other !== d) other.open = false;
        });
      }
    });
  });
  document.addEventListener("click", (e) => {
    dropdowns.forEach((d) => {
      if (d.open && !d.contains(e.target)) {
        d.open = false;
      }
    });
  });
}

/* Client-Side Search (/index.json) */
let searchIndex = null;

async function loadSearchIndex() {
  if (searchIndex) return searchIndex;
  try {
    const res = await fetch("/index.json");
    if (!res.ok) return [];
    searchIndex = await res.json();
  } catch (_) {
    searchIndex = [];
  }
  return searchIndex;
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function initSearch() {
  const openBtn = document.getElementById("search-open-btn");
  const modal = document.getElementById("search-modal");
  const input = document.getElementById("search-input");
  const resultsEl = document.getElementById("search-results");
  if (!openBtn || !modal || !input || !resultsEl) return;

  openBtn.addEventListener("click", () => {
    modal.showModal();
    loadSearchIndex();
    setTimeout(() => input.focus(), 20);
  });

  input.addEventListener("input", async () => {
    const q = input.value.trim().toLowerCase();
    if (q.length < 2) {
      resultsEl.innerHTML = '<p class="text-base-content/60 py-4 text-center">Tapez au moins 2 caractères pour rechercher.</p>';
      return;
    }
    const items = await loadSearchIndex();
    const matches = items
      .filter((item) => {
        const hay = `${item.title || ""} ${item.subtitle || ""} ${item.section || ""} ${item.summary || ""}`.toLowerCase();
        return hay.includes(q);
      })
      .slice(0, 15);

    if (matches.length === 0) {
      resultsEl.innerHTML = '<p class="text-base-content/60 py-4 text-center">Aucun résultat trouvé.</p>';
      return;
    }

    const sectionLabels = {
      courses: "Cours",
      formations: "Formations",
      guide: "Guides",
      about: "À propos",
    };

    resultsEl.innerHTML = matches
      .map((m) => {
        const sectionLabel = sectionLabels[m.section] || "";
        return `
      <a href="${escapeHtml(m.permalink)}" class="block py-2.5 px-2 hover:bg-base-200 rounded-lg no-underline transition-colors">
        <div class="flex items-center justify-between gap-2">
          <span class="font-semibold text-base-content">${escapeHtml(m.title)}</span>
          ${sectionLabel ? `<span class="badge badge-ghost badge-xs">${escapeHtml(sectionLabel)}</span>` : ""}
        </div>
        ${m.subtitle ? `<div class="text-xs text-base-content/70 mt-0.5">${escapeHtml(m.subtitle)}</div>` : ""}
        ${m.summary ? `<div class="text-xs text-base-content/60 mt-1 line-clamp-2">${escapeHtml(m.summary)}</div>` : ""}
      </a>`;
      })
      .join("");
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initThemeToggle();
  initDropdowns();
  initSearch();

  const params = new URLSearchParams(window.location.search);
  if (params.get("slides") === "1" && document.querySelector("#presentation")) {
    startPresentation("#presentation");
  }
});
