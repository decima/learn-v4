(() => {
  const TOKEN_RE = /\{\{\s*([a-zA-Z0-9_]+)(?:\s*\|\s*([a-zA-Z0-9_]+))?\s*\}\}/g;

  const PRESETS = [
    {
      id: "hybrid",
      label: "Hybride (BM25 + kNN)",
      index: "boardgames",
      method: "POST",
      endpoint: "_search",
      variables: {
        prompt: "un jeu coopératif pour sauver le monde d'une épidémie",
        kw: "cooperative disease",
        max_time: "60",
        min_rating: "7.0",
        size: "8",
      },
      template: JSON.stringify(
        {
          size: "{{size|int}}",
          _source: ["name", "year_published", "playing_time", "rating_average", "categories", "mechanics", "description"],
          query: {
            bool: {
              must: [{ multi_match: { query: "{{kw}}", fields: ["name^3", "description"], boost: 0.3 } }],
              filter: [
                { range: { playing_time: { lte: "{{max_time|int}}" } } },
                { range: { rating_average: { gte: "{{min_rating|float}}" } } },
              ],
            },
          },
          knn: {
            field: "embedding",
            query_vector: "{{prompt|embed}}",
            k: 15,
            num_candidates: 100,
            boost: 0.7,
            filter: {
              bool: {
                filter: [
                  { range: { playing_time: { lte: "{{max_time|int}}" } } },
                  { range: { rating_average: { gte: "{{min_rating|float}}" } } },
                ],
              },
            },
          },
        },
        null,
        2
      ),
    },
    {
      id: "knn",
      label: "Vectoriel kNN (FR -> EN)",
      index: "boardgames",
      method: "POST",
      endpoint: "_search",
      variables: {
        prompt: "construire des lignes de train à travers les villes d'un continent",
        k: "10",
      },
      template: JSON.stringify(
        {
          size: "{{k|int}}",
          _source: ["name", "year_published", "playing_time", "rating_average", "categories", "mechanics", "description"],
          knn: {
            field: "embedding",
            query_vector: "{{prompt|embed}}",
            k: "{{k|int}}",
            num_candidates: 100,
          },
        },
        null,
        2
      ),
    },
    {
      id: "bm25",
      label: "BM25 + Highlight",
      index: "boardgames",
      method: "POST",
      endpoint: "_search",
      variables: {
        kw: "dragon dungeon",
        size: "8",
      },
      template: JSON.stringify(
        {
          size: "{{size|int}}",
          _source: ["name", "year_published", "playing_time", "rating_average", "categories", "mechanics"],
          query: {
            multi_match: {
              query: "{{kw}}",
              fields: ["name^3", "description"],
              fuzziness: "AUTO",
            },
          },
          highlight: {
            fields: {
              description: { fragment_size: 180, number_of_fragments: 2 },
            },
          },
        },
        null,
        2
      ),
    },
    {
      id: "aggs",
      label: "Facettes / Agrégations",
      index: "boardgames",
      method: "POST",
      endpoint: "_search",
      variables: {
        min_votes: "500",
      },
      template: JSON.stringify(
        {
          size: 0,
          query: {
            range: { users_rated: { gte: "{{min_votes|int}}" } },
          },
          aggs: {
            top_mechanics: { terms: { field: "mechanics", size: 10 } },
            rating_stats: { stats: { field: "rating_average" } },
          },
        },
        null,
        2
      ),
    },
    {
      id: "dnd5e_fr",
      label: "D&D 5e FR (Hybride)",
      index: "dnd5e_fr",
      method: "POST",
      endpoint: "_search",
      variables: {
        prompt: "un sort de feu qui explose dans une grande zone et brûle tous les ennemis",
        kw: "feu explosion",
        category: "sort",
        size: "8",
      },
      template: JSON.stringify(
        {
          size: "{{size|int}}",
          _source: ["name", "original_name", "category", "materials", "habitat", "description"],
          query: {
            bool: {
              must: [{ multi_match: { query: "{{kw}}", fields: ["name^3", "description"], boost: 0.3 } }],
              filter: [{ term: { category: "{{category}}" } }],
            },
          },
          knn: {
            field: "embedding",
            query_vector: "{{prompt|embed}}",
            k: 15,
            num_candidates: 100,
            boost: 0.7,
            filter: { term: { category: "{{category}}" } },
          },
          highlight: {
            fields: { description: { fragment_size: 180, number_of_fragments: 2 } },
          },
        },
        null,
        2
      ),
    },
    {
      id: "geo",
      label: "Géo Festivals",
      index: "festivals",
      method: "POST",
      endpoint: "_search",
      variables: {
        lat: "45.904775",
        lon: "6.124210",
        radius: "100km",
      },
      template: JSON.stringify(
        {
          size: 10,
          query: {
            bool: {
              filter: {
                geo_distance: {
                  distance: "{{radius}}",
                  geocodage_xy: { lat: "{{lat|float}}", lon: "{{lon|float}}" },
                },
              },
            },
          },
          aggs: {
            disciplines: { terms: { field: "discipline_dominante", size: 10 } },
          },
        },
        null,
        2
      ),
    },
  ];

  const state = {
    variables: {},
    manualVars: new Set(),
    lastCompiledRaw: null,
    lastMeta: { method: "POST", index: "boardgames", endpoint: "_search" },
  };

  const els = {
    statusPill: document.getElementById("status-pill"),
    presetButtons: document.getElementById("preset-buttons"),
    methodSelect: document.getElementById("method-select"),
    indexSelect: document.getElementById("index-select"),
    endpointSelect: document.getElementById("endpoint-select"),
    varsContainer: document.getElementById("variables-container"),
    addVarBtn: document.getElementById("add-var-btn"),
    editor: document.getElementById("query-editor"),
    runBtn: document.getElementById("run-btn"),
    dryRunBtn: document.getElementById("dry-run-btn"),
    mappingBtn: document.getElementById("mapping-btn"),
    metricsBar: document.getElementById("metrics-bar"),
    errorBox: document.getElementById("error-box"),
    tabFormatted: document.getElementById("tab-formatted"),
    rawOutput: document.getElementById("raw-output"),
    compiledOutput: document.getElementById("compiled-output"),
    copyKibanaBtn: document.getElementById("copy-kibana-btn"),
  };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function detectTemplateVariables(text) {
    const map = new Map();
    let m;
    TOKEN_RE.lastIndex = 0;
    while ((m = TOKEN_RE.exec(text)) !== null) {
      const name = m[1];
      const flt = m[2] || "str";
      if (!map.has(name)) map.set(name, new Set());
      map.get(name).add(flt);
    }
    for (const manual of state.manualVars) {
      if (!map.has(manual)) map.set(manual, new Set(["custom"]));
    }
    return map;
  }

  function renderVariablesPanel() {
    const detected = detectTemplateVariables(els.editor.value);
    els.varsContainer.innerHTML = "";

    if (detected.size === 0) {
      els.varsContainer.innerHTML = '<span style="font-size:0.8rem;opacity:0.65;">Aucune variable {{...}} dans le template.</span>';
      return;
    }

    for (const [name, filters] of detected.entries()) {
      if (!(name in state.variables)) state.variables[name] = "";
      const row = document.createElement("div");
      row.className = "var-row";

      const keyDiv = document.createElement("div");
      keyDiv.className = "var-key";
      const badges = [...filters].map((f) => `<span class="filter-tag">${escapeHtml(f)}</span>`).join("");
      keyDiv.innerHTML = `<code>${escapeHtml(name)}</code>${badges}`;

      const input = document.createElement("input");
      input.type = "text";
      input.className = "lab-input";
      input.value = state.variables[name];
      input.placeholder = `Valeur pour {{${name}}}...`;
      input.addEventListener("input", (e) => {
        state.variables[name] = e.target.value;
      });

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "ax-btn ax-btn--outline lab-btn--xs";
      removeBtn.textContent = "×";
      removeBtn.title = "Retirer variable manuelle";
      removeBtn.style.visibility = state.manualVars.has(name) ? "visible" : "hidden";
      removeBtn.addEventListener("click", () => {
        state.manualVars.delete(name);
        delete state.variables[name];
        renderVariablesPanel();
      });

      row.appendChild(keyDiv);
      row.appendChild(input);
      row.appendChild(removeBtn);
      els.varsContainer.appendChild(row);
    }
  }

  function loadPreset(preset) {
    els.methodSelect.value = preset.method;
    els.endpointSelect.value = preset.endpoint;
    if ([...els.indexSelect.options].some((o) => o.value === preset.index)) {
      els.indexSelect.value = preset.index;
    }
    state.variables = { ...preset.variables };
    state.manualVars.clear();
    els.editor.value = preset.template;
    renderVariablesPanel();
  }

  function setError(message) {
    if (!message) {
      els.errorBox.hidden = true;
      els.errorBox.textContent = "";
      return;
    }
    els.errorBox.hidden = false;
    els.errorBox.textContent = message;
  }

  function switchTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
      panel.classList.toggle("is-active", panel.id === `tab-${tabName}`);
    });
  }

  function renderAggregations(aggs) {
    if (!aggs || Object.keys(aggs).length === 0) return "";
    let html = "";
    for (const [name, agg] of Object.entries(aggs)) {
      html += `<div class="agg-block"><h3>Agrégation : ${escapeHtml(name)}</h3>`;
      if (Array.isArray(agg.buckets)) {
        for (const b of agg.buckets) {
          const label = b.key_as_string || b.key;
          html += `<div class="agg-row"><span>${escapeHtml(label)}</span><strong>${b.doc_count}</strong></div>`;
        }
      } else {
        for (const [k, v] of Object.entries(agg)) {
          const val = typeof v === "number" ? Number(v.toFixed(3)) : JSON.stringify(v);
          html += `<div class="agg-row"><span>${escapeHtml(k)}</span><strong>${escapeHtml(val)}</strong></div>`;
        }
      }
      html += "</div>";
    }
    return html;
  }

  function renderHits(esResp) {
    const aggHtml = renderAggregations(esResp.aggregations);
    const hits = esResp.hits && Array.isArray(esResp.hits.hits) ? esResp.hits.hits : [];

    if (!hits.length && !aggHtml) {
      if (typeof esResp.count === "number") {
        els.tabFormatted.innerHTML = `<div class="agg-block"><h3>Comptage (_count)</h3><div class="agg-row"><span>Total documents</span><strong>${esResp.count}</strong></div></div>`;
        return;
      }
      els.tabFormatted.innerHTML = '<p class="empty-state">Aucun document retourné (voir l’onglet JSON Brut ES).</p>';
      return;
    }

    let cardsHtml = "";
    if (hits.length) {
      cardsHtml = '<div class="hits-list">';
      for (const hit of hits) {
        const src = hit._source || {};
        const title = src.name || src.nom_du_festival || hit._id;
        const score = typeof hit._score === "number" ? hit._score.toFixed(3) : "—";
        const meta = [];
        if (src.year_published) meta.push(`Année: ${src.year_published}`);
        if (src.playing_time) meta.push(`${src.playing_time} min`);
        if (src.rating_average) meta.push(`★ ${Number(src.rating_average).toFixed(2)}`);
        if (src.category) meta.push(`Catégorie: ${src.category}`);
        if (src.original_name && src.original_name !== src.name) meta.push(`EN: ${src.original_name}`);
        if (src.habitat) meta.push(`Habitat: ${src.habitat}`);
        if (src.discipline_dominante) meta.push(src.discipline_dominante);
        if (src.region_principale_de_deroulement) meta.push(src.region_principale_de_deroulement);

        const tags = [...(src.categories || []).slice(0, 4), ...(src.mechanics || []).slice(0, 4)];
        const tagsHtml = tags.length
          ? `<div class="hit-tags">${tags.map((t) => `<span class="hit-tag">${escapeHtml(t)}</span>`).join("")}</div>`
          : "";

        let descHtml = "";
        if (hit.highlight && hit.highlight.description) {
          descHtml = `<p class="hit-desc">${hit.highlight.description.join(" … ")}</p>`;
        } else if (src.description) {
          const shortDesc = src.description.length > 260 ? src.description.slice(0, 260) + "…" : src.description;
          descHtml = `<p class="hit-desc">${escapeHtml(shortDesc)}</p>`;
        }

        cardsHtml += `
          <div class="hit-card">
            <div class="hit-top">
              <h4 class="hit-title">${escapeHtml(title)}</h4>
              <span class="ax-badge ax-badge--primary">score ${score}</span>
            </div>
            ${meta.length ? `<div class="hit-meta">${meta.map(escapeHtml).join(" · ")}</div>` : ""}
            ${descHtml}
            ${tagsHtml}
          </div>`;
      }
      cardsHtml += "</div>";
    }

    els.tabFormatted.innerHTML = aggHtml + cardsHtml;
  }

  async function executeQuery(dryRun = false) {
    setError("");
    els.runBtn.disabled = true;
    els.dryRunBtn.disabled = true;

    const payload = {
      index: els.indexSelect.value,
      method: els.methodSelect.value,
      endpoint: els.endpointSelect.value,
      template: els.editor.value,
      variables: state.variables,
      dry_run: dryRun,
    };

    try {
      const resp = await fetch("/api/execute", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();

      if (!resp.ok) {
        setError(`[${data.stage || "erreur"}] ${data.error || "Erreur inconnue"}`);
        els.metricsBar.innerHTML = `<span class="ax-badge">HTTP ${resp.status}</span>`;
        return;
      }

      state.lastCompiledRaw = data.compiled_raw;
      state.lastMeta = { method: payload.method, index: payload.index, endpoint: payload.endpoint };
      els.compiledOutput.textContent = JSON.stringify(data.compiled_preview, null, 2);

      if (dryRun) {
        els.metricsBar.innerHTML = `
          <span class="ax-badge ax-badge--primary">DRY RUN</span>
          <span class="ax-badge">Embed: ${data.embed_ms} ms (${data.embed_calls} appel)</span>
        `;
        switchTab("compiled");
        return;
      }

      const esResp = data.es_response || {};
      const totalHits = esResp.hits && esResp.hits.total ? esResp.hits.total.value : null;
      els.metricsBar.innerHTML = `
        <span class="ax-badge ax-badge--primary">ES ${data.es_status}</span>
        ${totalHits !== null ? `<span class="ax-badge">${totalHits} hits</span>` : ""}
        <span class="ax-badge">ES: ${data.es_ms} ms</span>
        ${data.embed_calls > 0 ? `<span class="ax-badge">Embed: ${data.embed_ms} ms</span>` : ""}
      `;

      els.rawOutput.textContent = JSON.stringify(esResp, null, 2);
      if (data.es_status >= 400) {
        setError(JSON.stringify(esResp.error || esResp, null, 2));
        switchTab("raw");
      } else {
        renderHits(esResp);
        switchTab("formatted");
      }
    } catch (err) {
      setError(`Erreur réseau : ${err.message}`);
    } finally {
      els.runBtn.disabled = false;
      els.dryRunBtn.disabled = false;
    }
  }

  async function inspectMapping() {
    setError("");
    const idx = els.indexSelect.value;
    try {
      const resp = await fetch(`/api/mapping?index=${encodeURIComponent(idx)}`);
      const data = await resp.json();
      if (!resp.ok) {
        setError(data.error || "Impossible de lire le mapping");
        return;
      }
      els.rawOutput.textContent = JSON.stringify(data.mapping, null, 2);
      els.metricsBar.innerHTML = `<span class="ax-badge ax-badge--primary">MAPPING /${escapeHtml(idx)}</span>`;
      switchTab("raw");
    } catch (err) {
      setError(`Erreur réseau : ${err.message}`);
    }
  }

  async function bootstrap() {
    // Render preset buttons
    for (const preset of PRESETS) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "ax-btn ax-btn--outline lab-btn--xs";
      btn.textContent = preset.label;
      btn.addEventListener("click", () => loadPreset(preset));
      els.presetButtons.appendChild(btn);
    }

    // Tabs
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    // Editor events
    els.editor.addEventListener("input", renderVariablesPanel);
    els.editor.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        executeQuery(false);
      }
    });

    els.addVarBtn.addEventListener("click", () => {
      const name = window.prompt("Nom de la variable (ex: category, min_year) :");
      if (!name || !/^[a-zA-Z0-9_]+$/.test(name.trim())) return;
      const clean = name.trim();
      state.manualVars.add(clean);
      if (!(clean in state.variables)) state.variables[clean] = "";
      renderVariablesPanel();
    });

    els.runBtn.addEventListener("click", () => executeQuery(false));
    els.dryRunBtn.addEventListener("click", () => executeQuery(true));
    els.mappingBtn.addEventListener("click", inspectMapping);

    els.copyKibanaBtn.addEventListener("click", async () => {
      if (!state.lastCompiledRaw) {
        await executeQuery(true);
      }
      if (!state.lastCompiledRaw) return;
      const snippet = `${state.lastMeta.method} /${state.lastMeta.index}/${state.lastMeta.endpoint}\n${JSON.stringify(state.lastCompiledRaw, null, 2)}`;
      await navigator.clipboard.writeText(snippet);
      if (window.d3ci && window.d3ci.toast) {
        window.d3ci.toast.success("Requête copiée pour Kibana Dev Tools", "SEARCH LAB");
      }
    });

    // Load health & indices
    try {
      const [healthRes, idxRes] = await Promise.all([fetch("/api/health"), fetch("/api/indices")]);
      const health = await healthRes.json();
      const idxData = await idxRes.json();

      const embOk = health.embedder && health.embedder.status === "ok";
      els.statusPill.textContent = embOk ? `EMBEDDER OK (${health.embedder.dims}d)` : "EMBEDDER DOWN";

      els.indexSelect.innerHTML = "";
      for (const item of idxData.indices || []) {
        const opt = document.createElement("option");
        opt.value = item.index;
        opt.textContent = `${item.index} (${item.docs_count.toLocaleString("fr-FR")} docs)`;
        els.indexSelect.appendChild(opt);
      }
    } catch (err) {
      els.statusPill.textContent = "ERREUR API";
      setError(`Impossible de joindre le backend : ${err.message}`);
    }

    loadPreset(PRESETS[0]);
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
