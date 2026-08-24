# Graph Report - Agent Hermes recherche matching  (2026-08-24)

## Corpus Check
- 31 files · ~47,598 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 355 nodes · 568 edges · 30 communities (27 shown, 3 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.54)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `66968a6a`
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
- Decouverte
- Des données identifiantes sont admises, contre un modèle non entraînant
- Une grammaire unique pour toute contrainte éliminatoire
- Candidat
- panneau.js
- executer-demandes.py
- Candidat
- Candidat

## God Nodes (most connected - your core abstractions)
1. `Domaine` - 33 edges
2. `Candidat` - 25 edges
3. `Catalogue` - 15 edges
4. `vue_domaine()` - 15 edges
5. `Deroule` - 15 edges
6. `Deroule` - 15 edges
7. `Contexte projet — Hermès Découverte` - 14 edges
8. `evaluer()` - 12 edges
9. `main()` - 11 edges
10. `Refus` - 11 edges

## Surprising Connections (you probably didn't know these)
- `_agir()` --indirect_call--> `erreur()`  [INFERRED]
  scripts/executer-demandes.py → tableau-de-bord/app/principal.py
- `Refus` --uses--> `Candidat`  [INFERRED]
  tableau-de-bord/app/ecriture.py → tableau-de-bord/app/lecture.py
- `Refus` --uses--> `Domaine`  [INFERRED]
  tableau-de-bord/app/ecriture.py → tableau-de-bord/app/lecture.py
- `Bouge` --uses--> `Candidat`  [INFERRED]
  tableau-de-bord/app/ecriture.py → tableau-de-bord/app/lecture.py
- `Bouge` --uses--> `Domaine`  [INFERRED]
  tableau-de-bord/app/ecriture.py → tableau-de-bord/app/lecture.py

## Import Cycles
- None detected.

## Communities (30 total, 3 thin omitted)

### Community 0 - "Contexte projet — Hermès Découverte"
Cohesion: 0.09
Nodes (22): Ce projet en une phrase, Changelog (`CHANGELOG.md`), Clés YAML, Commits (Conventional Commits), Contexte projet — Hermès Découverte, Conventions — non négociables, Dettes assumées, Documents de référence — à lire avant tout code (+14 more)

### Community 1 - "Deroule"
Cohesion: 0.08
Nodes (24): 0 bis. Verifier que le domaine n'est pas dormant, 0. Trouver ta racine, et ton regime, 10. Ajouter au catalogue, 11. Rendre compte, 1. Lire la configuration et composer le profil effectif, 2 bis. La quete est-elle gagnee ?, 2. Lire le catalogue, 3. Appliquer la regulation du debit (+16 more)

### Community 2 - "Contraintes d'exécution des skills de ce dépôt"
Cohesion: 0.22
Nodes (8): Chemins et encodage, Contraintes d'exécution des skills de ce dépôt, Le budget de requêtes est étroit, Le catalogue s'écrit en ajout seul, Les YAML font foi, Rien d'identifiant dans les données, Une skill de cron n'a personne devant l'écran, Écrire pour un modèle faible

### Community 3 - "Language"
Cohesion: 0.22
Nodes (8): Ce qu'on évalue, Ce qui sort, Hermès Découverte, La mémoire, La notation, Language, Les trois niveaux de goût, Termes proscrits

### Community 4 - "Conventions — non négociables"
Cohesion: 0.18
Nodes (21): datetime, Catalogue, Domaine, _filtres(), Une puce par statut, plus « tous » et « perimes ». Cliquer une puce     l'ajoute, _alerte(), _court(), _critique() (+13 more)

### Community 5 - "Decouverte"
Cohesion: 0.10
Nodes (19): 10. La recherche, 11. L'envoi et le rythme, 12. Recapituler, puis ecrire, 13. Dire la suite, 1. Trouver le depot — sans le demander, 2. Le domaine, 3 bis. Les candidats deja vus — optionnel, mais tres rentable, 3. La famille (+11 more)

### Community 6 - "[Unreleased]"
Cohesion: 0.18
Nodes (10): Added, Added, Changed, Changed, Changed, Changelog, Fixed, Fixed (+2 more)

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
Cohesion: 0.40
Nodes (4): Ce que nous construisons maintenant, Conséquence de vocabulaire, Deux archétypes de domaine : flux et quête, Révision du 2026-08-22 — la clôture n'éteint pas le cron, elle neutralise le run

### Community 16 - "Deroule"
Cohesion: 0.17
Nodes (11): 1. Trouver le depot et les catalogues, 2. Choisir le domaine et compter, 3. Le plancher : huit statuts poses, 4 bis. Le score separe-t-il les deux groupes ?, 4. Lire les notes par axe (huit statuts poses ou plus), 5. Lire les commentaires, 6. Proposer, en deux accords separes, 7. Ecrire, puis dire la suite (+3 more)

### Community 17 - "deployer.ps1"
Cohesion: 0.27
Nodes (23): controler(), copie_atomique(), deployer_config(), deployer_config_locale(), deployer_jobs(), deployer_skills(), deployer_skills_nas(), deployer_tableau() (+15 more)

### Community 18 - "poster-decouverte.py"
Cohesion: 0.42
Nodes (8): a_poster(), envoyer(), lire_env(), main(), Path, Le titre de niveau 1 du Markdown, ou le nom du fichier a defaut., sortir(), sujet_du_fichier()

### Community 19 - "creer-jobs.py"
Cohesion: 0.21
Nodes (13): creer(), creer_posteur(), creer_ramasseur(), creer_variante(), job_present(), jobs_existants(), main(), Cree un job declenchable a la main pour un `mode=` du run.      Meme prompt que (+5 more)

### Community 20 - "L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell"
Cohesion: 0.29
Nodes (6): Ce que la vérification a montré, Ce que nous perdons, et ce qu'on met à la place, L'envoi du mail, L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell, Pourquoi c'est le bon choix ici, Révision du 2026-08-21 — le script de mise à la poste reste dans ce dépôt

### Community 21 - "Racine résolue à l'exécution, et régime d'essai sur le poste"
Cohesion: 0.50
Nodes (3): La racine se cherche, elle ne se devine pas, Le régime d'essai, prix de la portabilité, Racine résolue à l'exécution, et régime d'essai sur le poste

### Community 22 - "Decouverte"
Cohesion: 0.09
Nodes (39): date, HTTPException, Request, _charger_domaine(), charger_domaines(), _date_envoi(), decouverte(), _en_html() (+31 more)

### Community 23 - "Des données identifiantes sont admises, contre un modèle non entraînant"
Cohesion: 0.40
Nodes (4): Ce qui est décidé, Conséquences, Des données identifiantes sont admises, contre un modèle non entraînant, Le premier cas

### Community 24 - "Une grammaire unique pour toute contrainte éliminatoire"
Cohesion: 0.40
Nodes (4): Ce que la règle de lecture devient, Ce qui est décidé, Conséquences, Une grammaire unique pour toute contrainte éliminatoire

### Community 25 - "Candidat"
Cohesion: 0.13
Nodes (22): Bouge, cle(), _cle_de_ligne(), deposer_demande(), modifier(), Exception, Path, La seule partie du tableau de bord qui ecrit.  Elle ne touche qu'a TROIS champs (+14 more)

### Community 26 - "panneau.js"
Cohesion: 0.31
Nodes (8): bloc(), compteur(), confirmer(), dire(), direAction(), jumeaux(), lancerAction(), retirerDeLaVue()

### Community 27 - "executer-demandes.py"
Cohesion: 0.33
Nodes (8): _agir(), _ancre(), main(), _maintenant(), _maintenant_localise(), L'heure courante d'Hermes, avec son fuseau.      `_hermes_now` est prive : s'il, L'occurrence la plus recente de l'expression cron du job, ou None.      POURQUOI, Rend une chaine vide si tout va bien, le probleme sinon.

### Community 28 - "Candidat"
Cohesion: 0.33
Nodes (5): Ce qui est décidé, Conséquences, L'amorce déclarative d'un catalogue, L'exception au statut `proposee`, Pourquoi ce n'est pas l'option écartée le 2026-08-21

### Community 29 - "Candidat"
Cohesion: 0.12
Nodes (13): afficher(), Candidat, `axe:note;axe:note` -> [(axe, note)]. Tolere les separateurs bavards., Les `proposee` encore valables. Les perimes n'en font pas partie —         c'est, Compose le nom du candidat selon `identite.affichage` du domaine.      Deux form, _est_perime(), _inverse_date(), Tri decroissant sur une date ISO, sans conversion : on inverse l'ordre     lexic (+5 more)

## Knowledge Gaps
- **123 isolated node(s):** `Une skill de cron n'a personne devant l'écran`, `Le budget de requêtes est étroit`, `Les YAML font foi`, `Le catalogue s'écrit en ajout seul`, `Écrire pour un modèle faible` (+118 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Domaine` connect `Conventions — non négociables` to `Candidat`, `Candidat`, `Decouverte`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Why does `Candidat` connect `Candidat` to `Candidat`, `Conventions — non négociables`, `Decouverte`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Why does `Vue` connect `Conventions — non négociables` to `Candidat`, `Decouverte`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Domaine` (e.g. with `Bouge` and `Refus`) actually correct?**
  _`Domaine` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `Candidat` (e.g. with `Bouge` and `Refus`) actually correct?**
  _`Candidat` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Catalogue` (e.g. with `Mesure` and `Vue`) actually correct?**
  _`Catalogue` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Une skill de cron n'a personne devant l'écran`, `Le budget de requêtes est étroit`, `Les YAML font foi` to the rest of the system?**
  _123 weakly-connected nodes found - possible documentation gaps or missing edges._