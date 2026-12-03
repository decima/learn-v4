---
title: "4 — Tests de charge"
subtitle: "Principes des tests de charge, stress tests, endurance et outils"
type: "1_course"
level: 2
weight: 4
---

Faire un test de performance (benchmark), c’est évaluer les performances relatives d'un système, d’une application ou d’un outil, en exécutant un certain nombre de tests et d'essais standard contre lui.
Les tests de performance se situent au dessus des tests fonctions et en dessous des tests d’acception.

On appelle test de charge les tests qui permettent d’estimer combien un système peut traiter d’informations pour trouver les limites du système.

{{< figure src="images/05_test_de_charge_08.png" width="80%" align="center" >}}

---

## Méthodologie

Les tests de performance doivent être implémentés et réalisés tout au long du cycle de développement, et ce le plus tôt possible. **Un résultat plus ou moins précis maintenant vaut mieux qu’un résultat très précis plus tard.**

- **Tester de façon large**, puis de façon **approfondie**
- Tester dans un **environnement contrôlé**
- L’environnement de test doit être dans la mesure du possible **identique à l’environnement de production**, à défaut à une **échelle étalonnée reconnue fiable**

#### **Étape 1 :** Analyse de Référence (l’analyse préliminaire consiste en l’enregistrement d’un ou de plusieurs scénarios pour mieux comprendre l’application et l’étendue du test).

- **Définir le système à tester**, les **processus métie**r, et les **objectifs** (métiers, techniques, économiques)
- Définir **les scénarios**, par rapport à une analyse complète des risques métiers et techniques
- Définir le **modèle de charge**, par rapport au modèle d’usage de l’application
- **Caractériser les données** pour chaque scénario
- Enregistrer les scénarios

#### **Étape 2 :** Tests sur Environnement de Recette

- Mettre en œuvre des moyens et **définir la plateforme de test**
- **Exécuter les tests de charge.**
- **Analyser les résultats.**

#### **Étape 3 :** Test sur Environnement de Production

- Mettre en œuvre des moyens et définir la plateforme de test
- **Exécuter les tests de charge**
- **Analyser les résultats**
- **Optimiser le système**

---

## Résultats attendus

Les résultats attendus par le bilan de test doit être découpé selon 3 vues :

- **Vue Métier** : nombre de clients de l’application connectés, nombre de processus métier réalisés.
- **Vue Utilisateur** : Temps de réponse des transactions, taux d’erreur.
- **Vue Technique** : Consommations des ressources systèmes (CPU, Mémoire, I/O), consommations applicative (métriques applicative telles que sessions, attentes dans les pools threads/connexions, etc…).
Ces résultats s’inscrivent dans la mesure de la **qualité** du travail.
