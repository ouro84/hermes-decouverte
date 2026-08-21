# Graph Report - Agent Hermes recherche matching  (2026-08-20)

## Corpus Check
- 14 files · ~8,725 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 99 nodes · 85 edges · 16 communities (13 shown, 3 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b6313710`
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

## God Nodes (most connected - your core abstractions)
1. `Contexte projet — Hermès Découverte` - 14 edges
2. `Deroule` - 12 edges
3. `Contraintes d'exécution des skills de ce dépôt` - 8 edges
4. `Conventions — non négociables` - 7 edges
5. `Language` - 6 edges
6. `Decouverte` - 6 edges
7. `Le profil a trois niveaux : profil, famille, domaine` - 4 edges
8. `Fichier plat sur le NAS, et un tableau de bord servi en local` - 4 edges
9. `Gabarit d'envoi` - 4 edges
10. `[Unreleased]` - 3 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Communities (16 total, 3 thin omitted)

### Community 0 - "Contexte projet — Hermès Découverte"
Cohesion: 0.13
Nodes (14): Ce projet en une phrase, Contexte projet — Hermès Découverte, Dettes assumées, Documents de référence — à lire avant tout code, Feuille de route, graphify, Objectifs du projet, Outils disponibles (+6 more)

### Community 1 - "Deroule"
Cohesion: 0.17
Nodes (12): 10. Ajouter au catalogue, 11. Rendre compte, 1. Lire la configuration et composer le profil effectif, 2. Lire le catalogue, 3. Appliquer la regulation du debit, 4. Chercher, 5. Filtrer, 6. Dedoublonner en deux passes (+4 more)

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
Cohesion: 0.33
Nodes (5): Ce que tu ne fais jamais, Contrainte d'execution — a lire avant tout, Decouverte, Fichiers, Mode re-proposition

### Community 6 - "[Unreleased]"
Cohesion: 0.40
Nodes (4): Added, Changed, Changelog, [Unreleased]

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

## Knowledge Gaps
- **66 isolated node(s):** `Une skill de cron n'a personne devant l'écran`, `Le budget de requêtes est étroit`, `Les YAML font foi`, `Le catalogue s'écrit en ajout seul`, `Écrire pour un modèle faible` (+61 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Contexte projet — Hermès Découverte` connect `Contexte projet — Hermès Découverte` to `Conventions — non négociables`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Why does `Deroule` connect `Deroule` to `Decouverte`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Why does `Conventions — non négociables` connect `Conventions — non négociables` to `Contexte projet — Hermès Découverte`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **What connects `Une skill de cron n'a personne devant l'écran`, `Le budget de requêtes est étroit`, `Les YAML font foi` to the rest of the system?**
  _66 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Contexte projet — Hermès Découverte` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._