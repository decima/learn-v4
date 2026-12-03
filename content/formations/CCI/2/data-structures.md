---
title: "201 — Structures de données"
subtitle: "Déroulé pédagogique Qualiopi — École by CCI — Année 2 · 14h00 (2 jours × 7h00)"
type: "syllabus"
weight: 10
toc: false
slides: false
printLayout: "landscape"
---

<div class="flex flex-wrap gap-2 mb-5 not-prose print:hidden">
  <a href="/courses/fr-data-struct/" class="btn btn-outline btn-primary btn-sm">🧱 Accéder au module de cours</a>
  <a href="/courses/fr-data-struct/polycopie.html" class="btn btn-outline btn-sm">📚 Polycopié complet</a>
  <a href="/formations/CCI/2/" class="btn btn-ghost btn-sm">📋 Tous les déroulés</a>
</div>

<div class="qualiopi-box not-prose">
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 print:grid-cols-4 gap-3 text-sm">
    <div><span class="text-xs opacity-70 block">Formateur</span><strong>Henri LARGET</strong></div>
    <div><span class="text-xs opacity-70 block">Formation</span><strong>École by CCI — Année 2 (2026–2027)</strong></div>
    <div><span class="text-xs opacity-70 block">Volume horaire</span><strong>14h00 (2 jours × 7h00)</strong></div>
    <div><span class="text-xs opacity-70 block">Évaluation</span><strong>Projet en équipe — Aventure textuelle CLI (100%)</strong></div>
  </div>
  <hr class="my-3 border-base-300">
  <div class="grid grid-cols-1 md:grid-cols-2 print:grid-cols-2 gap-3 text-xs leading-relaxed">
    <div>
      <p class="mb-1"><strong>Public visé :</strong> Étudiants en 2e année de développement informatique (Bac+2 / Titre pro Développeur).</p>
      <p class="mb-1"><strong>Prérequis :</strong> Notions de base en algorithmique et pratique d&#x27;au moins un langage impératif (JS, PHP, Python ou Go).</p>
      <p class="mb-0"><strong>Accessibilité :</strong> Supports accessibles en ligne (HTML, mode clair/sombre) et exportables en PDF ; aménagements possibles sur demande.</p>
    </div>
    <div>
      <p class="mb-1"><strong>Méthodes pédagogiques :</strong> Alternance d&#x27;apports théoriques courts (présentation interactive), de travaux pratiques guidés (Go / PHP / JS) et de corrections collectives.</p>
      <p class="mb-1"><strong>Modalités d'évaluation &amp; suivi :</strong> Questionnaire de positionnement à l&#x27;entrée, suivi formatif sur 3 TPs, évaluation sommative par projet en équipe (barème /20), questionnaire de satisfaction à la sortie.</p>
      <p class="mb-0"><strong>Ressources en ligne :</strong> <a href="https://h91.co" class="link link-primary" target="_blank" rel="noopener noreferrer">h91.co</a></p>
    </div>
  </div>
  <div class="mt-3 text-xs">
    <strong>Objectifs pédagogiques opérationnels (Qualiopi) :</strong>
    <ul class="list-disc pl-5 mt-1 mb-0 space-y-0.5"><li>Modéliser des données métier en choisissant des types primitifs et composites adaptés.</li><li>Sélectionner, valider et convertir des formats d&#x27;échange, multimédias et de présentation (CSV, JSON, XML, YAML, TOML, SVG, HTML, Markdown, LaTeX).</li><li>Implémenter et manipuler des structures de données linéaires et non linéaires (piles, files, listes chaînées, tables de hachage, arbres, graphes) en évaluant leur complexité (Big O).</li></ul>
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
    <td rowspan="8" class="text-center font-bold align-middle whitespace-nowrap">Jour 1<br><span class="text-xs font-normal opacity-70">7h00</span></td>
    <td rowspan="8" class="align-middle"><strong>Types &amp; Formats de données</strong><ul class="list-disc pl-4 mt-1 mb-0 space-y-0.5 text-xs"><li>Modélisation (primitifs, tableaux, structs)</li><li>Encodage (ASCII, UTF-8) &amp; multimédia (bitmap/SVG, audio, vidéo)</li><li>Formats d&#x27;échange (CSV, JSON, XML, YAML, TOML) &amp; présentation (HTML, Markdown, LaTeX)</li></ul></td>
    <td>Accueil, présentation du module et attentes</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td><a href="/courses/fr-data-struct/presentation_datastruct/" class="link link-primary">Présentation du module</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>Questionnaire de positionnement d&#x27;entrée</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td><a href="https://henri.run/r/0h5" class="link link-primary" target="_blank" rel="noopener noreferrer">henri.run/r/0h5</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-info">Questionnaire</span></td>
  </tr>
  <tr>
    <td>Cours : Types de données (primitifs, composites, mémoire)</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-data-struct/1_data_types/" class="link link-primary">Cours — Types de données</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP1 : Modélisation et choix de types</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">01:45</td>
    <td><a href="/courses/fr-data-struct/exercices/1_tp_data_types/" class="link link-primary">TP1 — Types de données</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Mise en commun &amp; correction TP1</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:30</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : Formats d&#x27;échange, encodage, multimédia &amp; présentation</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td><a href="/courses/fr-data-struct/2_formats/" class="link link-primary">Cours — Formats de données</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP2 : Manipulation SVG, JSON, XML, CSV &amp; Markdown</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">02:15</td>
    <td><a href="/courses/fr-data-struct/exercices/2_tp_formats/" class="link link-primary">TP2 — Formats de données</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Mise en commun &amp; correction TP2</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:30</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td rowspan="7" class="text-center font-bold align-middle whitespace-nowrap">Jour 2<br><span class="text-xs font-normal opacity-70">7h00</span></td>
    <td rowspan="7" class="align-middle"><strong>Structures complexes, Big O &amp; Projet</strong><ul class="list-disc pl-4 mt-1 mb-0 space-y-0.5 text-xs"><li>Complexité algorithmique (Big O)</li><li>Piles (LIFO), Files (FIFO), Listes chaînées, HashMap</li><li>Arbres, Arbres binaires &amp; Graphes</li></ul></td>
    <td>Retour sur le Jour 1 &amp; questions</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Cours : Listes, piles, files, HashMap, arbres, graphes &amp; Big O</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">01:00</td>
    <td><a href="/courses/fr-data-struct/3_list_trees_graphs/" class="link link-primary">Cours — Listes, arbres et graphes</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-primary">Présentation</span></td>
  </tr>
  <tr>
    <td>TP3 : Listes, piles, files, HashMap, arbres &amp; parcours de graphes</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">04:00</td>
    <td><a href="/courses/fr-data-struct/exercices/3_tp_list_trees_graphs/" class="link link-primary">TP3 — Listes, arbres et graphes</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-success">Travaux Pratiques</span></td>
  </tr>
  <tr>
    <td>Mise en commun &amp; correction collective TP3</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:45</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  <tr>
    <td>Présentation &amp; cadrage de l&#x27;évaluation</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:30</td>
    <td><a href="/courses/fr-data-struct/exercices/eval_fr_data_struct/" class="link link-primary">Évaluation — Aventure textuelle</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-warning">Évaluation</span></td>
  </tr>
  <tr>
    <td>Questionnaire de sortie</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td><a href="https://henri.run/r/FZU" class="link link-primary" target="_blank" rel="noopener noreferrer">henri.run/r/FZU</a></td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-info">Questionnaire</span></td>
  </tr>
  <tr>
    <td>Rétrospective du module</td>
    <td class="text-center whitespace-nowrap font-mono text-xs">00:15</td>
    <td>—</td>
    <td class="text-center"><span class="badge badge-sm whitespace-nowrap badge-neutral">Échange</span></td>
  </tr>
  </tbody>
</table>
</div>

