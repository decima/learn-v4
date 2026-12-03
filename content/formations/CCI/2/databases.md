---
title: "202 — Bases de données (SQL & NoSQL)"
subtitle: "Déroulé pédagogique Qualiopi — École by CCI — Année 2 · 21h00 (3 jours × 7h00)"
type: "syllabus"
weight: 20
toc: false
slides: false
printLayout: "landscape"
---

<div class="flex flex-wrap gap-2 mb-5 not-prose print:hidden">
  <a href="/courses/fr-databases/" class="btn btn-outline btn-primary btn-sm">🗄️ Accéder au module de cours</a>
  <a href="/courses/fr-databases/polycopie.html" class="btn btn-outline btn-sm">📚 Polycopié complet</a>
  <a href="/formations/CCI/2/" class="btn btn-ghost btn-sm">📋 Tous les déroulés</a>
</div>

<div class="qualiopi-box not-prose">
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 print:grid-cols-4 gap-3 text-sm">
    <div><span class="text-xs opacity-70 block">Formateur</span><strong>Henri LARGET</strong></div>
    <div><span class="text-xs opacity-70 block">Formation</span><strong>École by CCI — Année 2 (2026–2027)</strong></div>
    <div><span class="text-xs opacity-70 block">Volume horaire</span><strong>21h00 (3 jours × 7h00)</strong></div>
    <div><span class="text-xs opacity-70 block">Évaluation</span><strong>Projet en équipe — Netflix Viewer multi-bases (100%)</strong></div>
  </div>
  <hr class="my-3 border-base-300">
  <div class="grid grid-cols-1 md:grid-cols-2 print:grid-cols-2 gap-3 text-xs leading-relaxed">
    <div>
      <p class="mb-1"><strong>Public visé :</strong> Étudiants en 2e année de développement informatique (Bac+2 / Titre pro Développeur).</p>
      <p class="mb-1"><strong>Prérequis :</strong> Module Structures de données, bases SQL (SELECT/JOIN) et notions de développement Node.js ou Python.</p>
      <p class="mb-0"><strong>Accessibilité :</strong> Supports accessibles en ligne (HTML, mode clair/sombre) et PDF ; environnement Docker multi-bases reproductible pour l&#x27;autonomie.</p>
    </div>
    <div>
      <p class="mb-1"><strong>Méthodes pédagogiques :</strong> Pédagogie active orientée pratique (70% TPs) sur infrastructure dédiée (5 SGBD Docker + Search Lab + Redis Arena), synthèses collectives et étude de cas.</p>
      <p class="mb-1"><strong>Modalités d'évaluation &amp; suivi :</strong> Questionnaire de positionnement à l&#x27;entrée, 5 TPs formatifs, évaluation sommative par projet applicatif en équipe noté sur barème (100%), questionnaire de sortie.</p>
      <p class="mb-0"><strong>Ressources en ligne :</strong> <a href="https://h91.co" class="link link-primary" target="_blank" rel="noopener noreferrer">h91.co</a></p>
    </div>
  </div>
  <div class="mt-3 text-xs">
    <strong>Objectifs pédagogiques opérationnels (Qualiopi) :</strong>
    <ul class="list-disc pl-5 mt-1 mb-0 space-y-0.5"><li>Concevoir et interroger une base relationnelle avec PostgreSQL (DDL, jointures, agrégations).</li><li>Mettre en œuvre des bases NoSQL spécialisées : Clé-Valeur (Redis), Document (MongoDB), Moteur de recherche full-text/vectoriel (Elasticsearch) et Graphe (Neo4j).</li><li>Comparer les familles de SGBD (SQL, NoSQL, TSDB, vectoriel) pour choisir l&#x27;architecture adaptée à un cas d&#x27;usage métier.</li></ul>
  </div>
</div>

## Déroulé détaillé des séances

<div class="overflow-x-auto print:overflow-visible not-prose">
<table class="table table-xs w-full border border-base-300 [&_th]:border [&_td]:border [&_th]:border-base-300 [&_td]:border-base-300">
  <thead>
    <tr class="bg-base-200">
      <th class="text-center">Jour</th>
      <th>Objectifs de la journée</th>
      <th>Séquence &amp; contenu</th>
      <th class="text-center">Durée</th>
      <th>Support / Ressource</th>
      <th class="text-center">Méthode</th>
    </tr>
  </thead>
  <tbody>
  <tr>
    <td rowspan="7" class="text-center font-bold align-middle whitespace-nowrap">Jour 1<br><span class="text-xs font-normal opacity-70">7h00</span></td>
    <td rowspan="7" class="align-middle"><strong>Relationnel (PostgreSQL) &amp; Clé-Valeur (Redis)</strong><ul class="list-disc pl-4 mt-1 mb-0 space-y-0.5 text-xs"><li>Rappels SQL, DDL/CRUD &amp; requêtes analytiques</li><li>Bases en mémoire, structures Redis (KV, List, Set, ZSet)</li></ul></td>
    <td>Accueil, présentation du module &amp; questionnaire d&#x27;entrée</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:30</td>
    <td><a href="/courses/fr-databases/presentation_databases/" class="link link-primary">Présentation &amp; henri.run/r/trQ</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>Cours : PostgreSQL &amp; rappels SQL</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-databases/postgresql/" class="link link-primary">Cours — PostgreSQL</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP1 : Modélisation &amp; requêtes PostgreSQL (Space Travel, IMDB)</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-databases/exercices/1_tp_postgresql/" class="link link-primary">TP1 — PostgreSQL</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Débriefing &amp; correction TP1</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : Redis &amp; structures de données en mémoire</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-databases/redis/" class="link link-primary">Cours — Redis</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP2 : Files, Sets, Leaderboards &amp; Redis Arena</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-databases/exercices/2_tp_redis/" class="link link-primary">TP2 — Redis</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Débriefing &amp; correction TP2</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td rowspan="7" class="text-center font-bold align-middle whitespace-nowrap">Jour 2<br><span class="text-xs font-normal opacity-70">7h00</span></td>
    <td rowspan="7" class="align-middle"><strong>Document (MongoDB) &amp; Recherche (Elasticsearch)</strong><ul class="list-disc pl-4 mt-1 mb-0 space-y-0.5 text-xs"><li>Modèle documentaire, filtres &amp; pipelines d&#x27;agrégation</li><li>Indexation, full-text, facettes &amp; recherche vectorielle/hybride</li></ul></td>
    <td>Retour sur le Jour 1 &amp; questions</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : MongoDB (documents, index, agrégations)</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-databases/mongodb/" class="link link-primary">Cours — MongoDB</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP3 : Import, requêtes &amp; agrégations MongoDB</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-databases/exercices/3_tp_mongodb/" class="link link-primary">TP3 — MongoDB</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Débriefing &amp; correction TP3</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : Elasticsearch (full-text, agrégations &amp; recherche vectorielle)</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">01:00</td>
    <td><a href="/courses/fr-databases/elasticsearch/" class="link link-primary">Cours — Elasticsearch</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP4 : Recherche full-text, vectorielle &amp; Search Lab</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-databases/exercices/4_tp_elasticsearch/" class="link link-primary">TP4 — Elasticsearch</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Débriefing &amp; correction TP4</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td rowspan="7" class="text-center font-bold align-middle whitespace-nowrap">Jour 3<br><span class="text-xs font-normal opacity-70">7h00</span></td>
    <td rowspan="7" class="align-middle"><strong>Graphes (Neo4j), Synthèse &amp; Évaluation</strong><ul class="list-disc pl-4 mt-1 mb-0 space-y-0.5 text-xs"><li>Modèle graphe (nœuds, relations, Cypher)</li><li>Comparatif SGBD, hébergement &amp; ouverture (TSDB, vectoriel)</li><li>Lancement &amp; démarrage accompagné du projet Netflix Viewer</li></ul></td>
    <td>Retour sur le Jour 2 &amp; questions</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : Neo4j &amp; langage Cypher</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-databases/neo4j/" class="link link-primary">Cours — Neo4j</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP5 : Création &amp; traversée de graphes (LEGO)</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-databases/exercices/5_tp_neo4j/" class="link link-primary">TP5 — Neo4j</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Débriefing &amp; correction TP5</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : Conclusion, comparatif SGBD, hébergement &amp; ouverture</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-databases/conclusion/" class="link link-primary">Cours — Conclusion</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>Présentation projet Netflix Viewer &amp; démarrage accompagné</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-databases/evaluation/" class="link link-primary">Évaluation — Netflix Viewer</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-warning">Évaluation</span></td>
  </tr>
  <tr>
    <td>Questionnaire de sortie &amp; rétrospective du module</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:30</td>
    <td><a href="https://henri.run/r/OTc" class="link link-primary" target="_blank" rel="noopener noreferrer">henri.run/r/OTc</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-info">Questionnaire</span></td>
  </tr>
  </tbody>
</table>
</div>

