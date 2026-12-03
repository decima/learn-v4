#!/usr/bin/env python3
"""Minimal local embedding HTTP service (FastEmbed / multilingual-e5-small) for Elasticsearch TP."""

from __future__ import annotations

import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from fastembed import TextEmbedding

MODEL_NAME = os.environ.get("EMBED_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
PORT = int(os.environ.get("PORT", "8085"))
# Mot de passe affiché dans les exemples de la page (échappé pour être inséré dans un <script>)
PASSWORD_JS = json.dumps(os.environ.get("EMBEDDER_PASSWORD") or "MOT_DE_PASSE").replace("<", "\\u003c")

print(f"[embedder] Loading model {MODEL_NAME} ...")
MODEL = TextEmbedding(model_name=MODEL_NAME)
DIMS = len(next(MODEL.embed(["query: warmup"])))
print(f"[embedder] Ready on :{PORT} (dims={DIMS})")

INDEX_HTML = f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>API Embeddings — Générateur de vecteurs ({MODEL_NAME})</title>
  <style>
    body {{ font-family: ui-monospace, monospace; max-width: 860px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; color: #18181b; }}
    h1, h2 {{ margin-top: 1.8rem; }}
    textarea {{ width: 100%; height: 90px; font-family: inherit; padding: .6rem; box-sizing: border-box; }}
    button {{ margin-top: .6rem; margin-right: .4rem; padding: .5rem 1rem; cursor: pointer; font-weight: bold; }}
    pre {{ background: #f4f4f5; padding: 1rem; overflow-x: auto; max-height: 320px; border: 1px solid #d4d4d8; border-radius: 4px; }}
    code {{ background: #f4f4f5; padding: .15rem .3rem; border-radius: 3px; }}
    pre code {{ background: none; padding: 0; }}
    .meta {{ color: #52525b; font-size: .9rem; margin-top: .4rem; }}
    hr {{ border: none; border-top: 1px solid #e4e4e7; margin: 2rem 0; }}
  </style>
</head>
<body>
  <h1>Générateur de vecteurs (Embeddings)</h1>
  <p>Modèle : <code>{MODEL_NAME}</code> (<strong>{DIMS}</strong> dimensions, multilingue FR/EN)</p>

  <textarea id="q" placeholder="Ex: un jeu coopératif pour sauver le monde d'une épidémie"></textarea><br>
  <button onclick="run()">Générer le vecteur</button>
  <button onclick="copyOut()">Copier le vecteur</button>
  <div id="meta" class="meta"></div>
  <pre id="out">Le tableau JSON du vecteur apparaîtra ici...</pre>

  <hr>

  <h2>Documentation API</h2>
  <p>Endpoints disponibles sur <code id="base-url"></code> :</p>
  <ul>
    <li><code>GET /health</code> — statut du service, modèle et nombre de dimensions.</li>
    <li><code>POST /embed</code> — vectorise un texte (<code>{{ "text": "..." }}</code> → <code>{{ "vector": [...], "dims": {DIMS} }}</code>).</li>
    <li><code>POST /embed-batch</code> — vectorise une liste de textes (<code>{{ "texts": ["...", "..."] }}</code> → <code>{{ "vectors": [[...]], "dims": {DIMS} }}</code>).</li>
  </ul>

  <h3>Exemple <code>curl</code></h3>
  <pre><code id="doc-curl"></code></pre>

  <h3>Exemple JavaScript (<code>fetch</code>)</h3>
  <pre><code id="doc-fetch"></code></pre>

  <script>
    const ORIGIN = window.location.origin;
    const PASSWORD = {PASSWORD_JS};
    document.getElementById('base-url').textContent = ORIGIN;
    document.getElementById('doc-curl').textContent =
`curl -s -u ":${{PASSWORD}}" -X POST ${{ORIGIN}}/embed \\
  -H "Content-Type: application/json" \\
  -d '{{"text": "un jeu coopératif pour sauver le monde d\\u0027une épidémie"}}'`;

    document.getElementById('doc-fetch').textContent =
`const res = await fetch("${{ORIGIN}}/embed", {{
  method: "POST",
  headers: {{
    "Content-Type": "application/json",
    "Authorization": "Basic " + btoa(":${{PASSWORD}}")
  }},
  body: JSON.stringify({{
    text: "un jeu coopératif pour sauver le monde d'une épidémie"
  }})
}});
const {{ vector, dims }} = await res.json();
console.log(dims, vector);`;

    async function run() {{
      const text = document.getElementById('q').value.trim();
      if (!text) return;
      document.getElementById('out').textContent = 'Calcul du vecteur...';
      document.getElementById('meta').textContent = '';
      const t0 = performance.now();
      const r = await fetch(ORIGIN + '/embed', {{
        method: 'POST',
        credentials: 'same-origin',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ text, mode: 'query' }})
      }});
      if (!r.ok) {{
        document.getElementById('out').textContent = `Erreur HTTP ${{r.status}} : ${{await r.text()}}`;
        return;
      }}
      const data = await r.json();
      const ms = Math.round(performance.now() - t0);
      document.getElementById('meta').textContent = `${{data.dims}} dimensions · ${{ms}} ms`;
      document.getElementById('out').textContent = JSON.stringify(data.vector);
    }}
    function copyOut() {{
      navigator.clipboard.writeText(document.getElementById('out').textContent);
    }}
  </script>
</body>
</html>
"""


def format_text(text: str, mode: str) -> str:
    cleaned = text.strip()
    if "e5" in MODEL_NAME.lower():
        prefix = "passage: " if mode == "passage" else "query: "
        return prefix + cleaned
    return cleaned


class EmbedHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json({"status": "ok", "model": MODEL_NAME, "dims": DIMS})
            return
        if self.path in ("/", "/index.html"):
            raw = INDEX_HTML.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception as err:
            self._send_json({"error": f"Invalid JSON: {err}"}, HTTPStatus.BAD_REQUEST)
            return

        mode = body.get("mode", "query")

        if self.path == "/embed":
            text = body.get("text")
            if not isinstance(text, str) or not text.strip():
                self._send_json({"error": "Field 'text' (non-empty string) is required"}, HTTPStatus.BAD_REQUEST)
                return
            vec = next(MODEL.embed([format_text(text, mode)])).tolist()
            self._send_json({"vector": [round(float(x), 6) for x in vec], "dims": DIMS})
            return

        if self.path == "/embed-batch":
            texts = body.get("texts")
            if not isinstance(texts, list) or not texts:
                self._send_json({"error": "Field 'texts' (non-empty list) is required"}, HTTPStatus.BAD_REQUEST)
                return
            formatted = [format_text(str(t), mode) for t in texts]
            vectors = [[round(float(x), 6) for x in v.tolist()] for v in MODEL.embed(formatted, batch_size=64)]
            self._send_json({"vectors": vectors, "dims": DIMS})
            return

        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", PORT), EmbedHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
