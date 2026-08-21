# Graph Report - Agent Hermes recherche matching  (2026-08-21)

## Corpus Check
- 21 files · ~17,542 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 168 nodes · 171 edges · 22 communities (19 shown, 3 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1dfedb27`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Contexte projet — Hermès Découverte
- Deroule
- Contraintes d'exécution des skills de ce dépôt
- Language
- Conventions — non négociables
- Decouverte
- [Unreleased]
- Le profil a trois niveaux : profil, famille, domaine
- Fichier plat sur le NAS, et un tableau de bord servi en local
- Gabarit d'envoi
- La configuration est versionnée, l'état reste sur le NAS
- Les domaines sont étanches : pas d'identité de candidat transverse
- Deux archétypes de domaine : flux et quête
- La découverte est séparée de la veille
- Le profil de goûts passe par le modèle gratuit
- La correspondance se calcule par axes pondérés, pas par jugement global
- Deroule
- deployer.ps1
- poster-decouverte.py
- creer-jobs.py
- L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell
- Racine résolue à l'exécution, et régime d'essai sur le poste

## God Nodes (most connected - your core abstractions)
1. `Contexte projet — Hermès Découverte` - 14 edges
2. `Deroule` - 13 edges
3. `Deroule` - 13 edges
4. `Contraintes d'exécution des skills de ce dépôt` - 8 edges
5. `Deroule` - 8 edges
6. `Etape()` - 7 edges
7. `Info()` - 7 edges
8. `Conventions — non négociables` - 7 edges
9. `Language` - 6 edges
10. `L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell` - 6 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (22 total, 3 thin omitted)

### Community 0 - "Contexte projet — Hermès Découverte"
Cohesion: 0.12
Nodes (15): Ce projet en une phrase, Contexte projet — Hermès Découverte, Dettes assumées, Documents de référence — à lire avant tout code, Feuille de route, graphify, Objectifs du projet, Options écartées (+7 more)

### Community 1 - "Deroule"
Cohesion: 0.11
Nodes (18): 0. Trouver ta racine, et ton regime, 10. Ajouter au catalogue, 11. Rendre compte, 1. Lire la configuration et composer le profil effectif, 2. Lire le catalogue, 3. Appliquer la regulation du debit, 4. Chercher, 5. Filtrer (+10 more)

### Community 2 - "Contraintes d'exécution des skills de ce dépôt"
Cohesion: 0.22
Nodes (8): Chemins et encodage, Contraintes d'exécution des skills de ce dépôt, Le budget de requêtes est étroit, Le catalogue s'écrit en ajout seul, Les YAML font foi, Rien d'identifiant dans les données, Une skill de cron n'a personne devant l'écran, Écrire pour un modèle faible

### Community 3 - "Language"
Cohesion: 0.22
Nodes (8): Ce qu'on évalue, Ce qui sort, Hermès Découverte, La mémoire, La notation, Language, Les trois niveaux de goût, Termes proscrits

### Community 4 - "Conventions — non négociables"
Cohesion: 0.29
Nodes (7): Changelog (`CHANGELOG.md`), Clés YAML, Commits (Conventional Commits), Conventions — non négociables, Langue d'échange, Vocabulaire du domaine, Workflow Git

### Community 5 - "Decouverte"
Cohesion: 0.12
Nodes (16): 10. L'envoi et le rythme, 11. Recapituler, puis ecrire, 12. Dire la suite, 1. Trouver le depot — sans le demander, 2. Le domaine, 3. La famille, 4. Construire la famille (seulement si elle n'existe pas), 5. Le profil, s'il n'existe pas encore (+8 more)

### Community 6 - "[Unreleased]"
Cohesion: 0.33
Nodes (5): Added, Changed, Changelog, Fixed, [Unreleased]

### Community 7 - "Le profil a trois niveaux : profil, famille, domaine"
Cohesion: 0.40
Nodes (4): Ce qui n'est pas hérité, Conséquences, La règle d'héritage, Le profil a trois niveaux : profil, famille, domaine

### Community 8 - "Fichier plat sur le NAS, et un tableau de bord servi en local"
Cohesion: 0.40
Nodes (4): Calendrier, Fichier plat sur le NAS, et un tableau de bord servi en local, Le tableau de bord, Pourquoi pas de base hébergée

### Community 9 - "Gabarit d'envoi"
Cohesion: 0.40
Nodes (4): Gabarit d'envoi, Quand il n'y a rien, Quand une quete se clot, Regles de redaction

### Community 10 - "La configuration est versionnée, l'état reste sur le NAS"
Cohesion: 0.50
Nodes (3): Conséquences, La configuration est versionnée, l'état reste sur le NAS, Révision du 2026-08-20 — l'état devient co-édité

### Community 11 - "Les domaines sont étanches : pas d'identité de candidat transverse"
Cohesion: 0.50
Nodes (3): Ce que la suite a confirmé, Conséquences, Les domaines sont étanches : pas d'identité de candidat transverse

### Community 12 - "Deux archétypes de domaine : flux et quête"
Cohesion: 0.50
Nodes (3): Ce que nous construisons maintenant, Conséquence de vocabulaire, Deux archétypes de domaine : flux et quête

### Community 16 - "Deroule"
Cohesion: 0.18
Nodes (10): 1. Trouver le depot et les catalogues, 2. Choisir le domaine et compter, 3. Le plancher : huit statuts poses, 4. Lire les notes par axe (huit statuts poses ou plus), 5. Lire les commentaires, 6. Proposer, en deux accords separes, 7. Ecrire, puis dire la suite, Bilan (+2 more)

### Community 17 - "deployer.ps1"
Cohesion: 0.51
Nodes (9): Controler(), Deployer-Config(), Deployer-ConfigLocale(), Deployer-Jobs(), Deployer-Skills(), Etape(), Info(), Rapatrier-Catalogues() (+1 more)

### Community 18 - "poster-decouverte.py"
Cohesion: 0.42
Nodes (8): Path, a_poster(), envoyer(), lire_env(), main(), Le titre de niveau 1 du Markdown, ou le nom du fichier a defaut., sortir(), sujet_du_fichier()

### Community 19 - "creer-jobs.py"
Cohesion: 0.36
Nodes (7): creer(), creer_posteur(), jobs_existants(), main(), Sortie brute de `hermes cron list`, ou une chaine vide si l'appel echoue., Cree le job d'un domaine. Rend True si un job a ete cree., Cree le job unique qui poste les envois. Rend True s'il a ete cree.

### Community 20 - "L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell"
Cohesion: 0.29
Nodes (6): Ce que la vérification a montré, Ce que nous perdons, et ce qu'on met à la place, L'envoi du mail, L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell, Pourquoi c'est le bon choix ici, Révision du 2026-08-21 — le script de mise à la poste reste dans ce dépôt

### Community 21 - "Racine résolue à l'exécution, et régime d'essai sur le poste"
Cohesion: 0.50
Nodes (3): La racine se cherche, elle ne se devine pas, Le régime d'essai, prix de la portabilité, Racine résolue à l'exécution, et régime d'essai sur le poste

## Knowledge Gaps
- **98 isolated node(s):** `Une skill de cron n'a personne devant l'écran`, `Le budget de requêtes est étroit`, `Les YAML font foi`, `Le catalogue s'écrit en ajout seul`, `Écrire pour un modèle faible` (+93 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Contexte projet — Hermès Découverte` connect `Contexte projet — Hermès Découverte` to `Conventions — non négociables`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **What connects `Une skill de cron n'a personne devant l'écran`, `Le budget de requêtes est étroit`, `Les YAML font foi` to the rest of the system?**
  _98 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Contexte projet — Hermès Découverte` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Should `Deroule` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._
- **Should `Decouverte` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._