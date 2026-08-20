# Contexte projet — Hermès Découverte

> Dernière mise à jour : 2026-08-20
> Stack : skills Markdown pour Hermes Agent · configuration YAML · déploiement PowerShell

---

## Règle de mise à jour de ce fichier

Ce fichier est un critère de merge. Toute PR ou modification qui introduit un nouveau piège, modifie une convention, ou solde une dette documentée ici doit obligatoirement mettre ce fichier à jour dans le même commit.

Cas déclencheurs :
- Nouveau comportement non-évident découvert (surtout côté NAS ou modèle gratuit).
- Nouveau domaine mis en service, s'il impose une exception à la mécanique générique.
- Une dette listée en « Pièges » est soldée, ou une décision d'ADR est révisée.

---

## Ce projet en une phrase

Trois skills Hermès qui, à intervalle régulier et sans intervention, cherchent des **œuvres** dans un **domaine**, les notent contre le **profil** d'Arnaud, et envoient par mail celles qui passent la barre.

---

## Objectifs du projet

- Constituer et maintenir le **profil** (invariants transversaux) et les **critères de domaine**, par une interview de mise en place, jamais à la main.
- Chercher et qualifier les œuvres d'un domaine, en écartant celles déjà vues via le **catalogue**.
- Noter chaque œuvre sur 100 par **axes pondérés**, et n'envoyer que ce qui dépasse le seuil.
- Résumer l'œuvre et ses à-côtés (auteur, autres œuvres) dans une **fiche**.
- Apprendre des retours pour ajuster les poids — par diff proposé et validé, jamais en autonomie.

---

## Vision

Un deuxième domaine ne doit coûter qu'une interview. Toute la mécanique — recherche, filtre, notation, mémoire, envoi — est générique ; seul le contenu de `domaines/<domaine>.yaml` change.

---

## Documents de référence — à lire avant tout code

| Fichier | Rôle |
|---------|------|
| `CONTEXT.md` | Glossaire du domaine. La langue du projet, non négociable. |
| `docs/adr/` | Décisions structurantes et leurs raisons. |
| `AGENTS.md` | Contraintes d'exécution que toute skill de ce dépôt doit respecter. |
| `CHANGELOG.md` | Journal des livraisons. |
| `../Hermes NAS/PLAN.md` | La machine : conteneur, cron, sync, sauvegardes. Ce projet n'y touche pas. |

**Ne jamais improviser un choix ou une modification de règles que ces documents ont déjà tranché.**

---

## Stack technique

| Rôle | Techno | Version |
|------|--------|---------|
| Exécution des skills | Hermes Agent (conteneur Docker sur NAS QNAP) | voir `../Hermes NAS/env.local` |
| Modèles | OpenRouter, paliers gratuits, chaîne de repli | voir `config.yaml` du profil Hermès |
| Configuration | YAML, clés en français | — |
| Déploiement | PowerShell (`deploiement/deployer.ps1`), `scp` vers `nas-hermes` | — |
| Graphe de connaissance | graphify | 0.9.16 |

---

## Structure de dossiers cible

```
skills/decouverte/
  decouverte/SKILL.md          le run périodique
  decouverte-setup/SKILL.md    l'interview de mise en place
  decouverte-bilan/SKILL.md    l'ajustement des poids, à la demande
config/
  profil.yaml                  invariants transversaux
  domaines/<domaine>.yaml      critères, sources, disponibilité
gabarits/
  envoi.md                     structure du mail et de chaque fiche
  catalogue.tsv                format de la mémoire d'un domaine
deploiement/deployer.ps1
docs/adr/
```

Sur le NAS, en miroir : `/opt/data/skills/decouverte/`, `/opt/data/decouverte/`, sortie dans `/opt/data/out/decouverte/`.

---

## Outils disponibles

| Outil | Usage |
|-------|-------|
| `gh` (GitHub CLI) | Issues du backlog, PR. Compte `ouro84`. |
| `graphify` | Graphe de connaissance du dépôt (`graphify update .` après modification). |
| `ssh`/`scp` vers `nas-hermes` | Déploiement de la configuration. Alias et port dans `../Hermes NAS/env.local`. |

---

## Conventions — non négociables

### Langue d'échange
Toute communication avec l'utilisateur se fait en français, sans exception. Les termes techniques, noms d'API, de librairies, de variables, de commandes et le vocabulaire spécifique (ex: "commit", "fetch", "hook", "state") restent en anglais quand c'est l'usage naturel du domaine.

### Vocabulaire du domaine
Le glossaire de `CONTEXT.md` fait foi dans le code, les skills, les YAML et les échanges. En particulier : **« sujet » est proscrit** (ambigu entre domaine et œuvre), **« matching » est remplacé par correspondance** (forme courte : score), et **« veille » est réservé** à la skill `research/veille-quotidienne`, qui n'a rien à voir avec ce projet.

### Clés YAML
En français, sans accent dans les noms de fichiers et de chemins. Précédent maison : `topics.yaml` de la veille utilise `requetes`, `fenetre_heures`, `ignorer`.

### Changelog (`CHANGELOG.md`)
Toute PR qui livre une feature (produit ou technique) ajoute sa ligne sous `## [Unreleased]` de `CHANGELOG.md`, dans le même commit que l'implémentation — jamais après coup. Format des versions : `XX.YY.ZZ` (Majeure.Mineure.Fix), aligné sur les releases GitHub. À chaque release GitHub effective, le contenu d'`[Unreleased]` est basculé dans une nouvelle section versionnée et datée.

### Commits (Conventional Commits)
Format strict : `type: description courte`
- `feat:` Nouvelle fonctionnalité (ex: `feat: add screen shake animation on damage`)
- `fix:` Correction de bug (ex: `fix: prevent negative gold balance`)
- `chore:` Tâches de maintenance (ex: `chore: setup vitest config`)
- `docs:` Documentation technique uniquement.

### Workflow Git
Branche par jalon ou par feature, PR vers `main`. Fins de ligne **LF** imposées par `.gitattributes` — voir les pièges.

---

## Règles de code

- Une skill est un contrat lisible par un modèle faible : phrases courtes, déroulé numéroté, formats montrés en exemple plutôt que décrits.
- Aucune skill n'invente de critère, de source ou de poids. Ces valeurs viennent des YAML, qui font foi.
- Aucune skill n'écrit dans `profil.yaml` ni dans `domaines/*.yaml` de sa propre initiative. Seuls `decouverte-setup` (interview) et `decouverte-bilan` (après accord explicite) y touchent.
- Tout format de fichier d'état doit être manipulable **sans code** : lecture, réécriture intégrale, rien de plus.

---

## Pièges et décisions non-évidentes

- **Aucun `execute_code` dans une skill lancée par cron.** Ni `python -c`, ni `sh -c`, ni script inline. Ces appels exigent une approbation humaine ; personne n'est devant l'écran, le run reste cinq minutes en `waiting_for_approval` puis échoue. C'est la raison du point précédent sur les formats de fichiers.
- **Palier gratuit OpenRouter : 20 requêtes/minute, par compte.** Les appels auxiliaires (compression, titres) y comptent. Un run trop dense déclenche des 429 en cascade. D'où : un run par domaine, décalés d'au moins 30 min, et un plafond sur les œuvres re-vérifiées.
- **Le modèle global est gratuit, donc entraînant.** Ce qui passe par l'agent part potentiellement dans un jeu d'entraînement tiers. Assumé pour des goûts de lecture (ADR 0002), mais **aucune donnée identifiante dans `profil.yaml`**.
- **`hermes-sync` ne fait circuler que `SOUL.md` et les skills.** Les données ne montent ni ne descendent. D'où la séparation configuration/état de l'ADR 0004, et le `scp` explicite du déploiement.
- **Le `sed` de QTS ne connaît pas le retour chariot** et supprime les `r` de fin de ligne des fichiers CRLF, silencieusement. `.gitattributes` impose LF. Ne jamais « corriger » un fichier par un `sed -i` de conversion sur le NAS : contrôler par `md5sum`.
- **Pas d'accent dans les noms de fichiers et de chemins** destinés au NAS. `decouverte`, jamais `découverte`.
- **`docker exec` doit tourner en `-u $HERMES_UID:$HERMES_GID`.** En root, les fichiers écrits dans `/opt/data` appartiennent à `admin` et deviennent inaccessibles au service (34 h de panne WhatsApp le 2026-08-15).

### Dettes assumées

- **Sources par recherche web uniquement.** Les API structurées (AniList en GraphQL POST, MangaDex en REST) sont hors de portée sans `execute_code`. Si la qualité des candidats déçoit sur un domaine, on lui ajoute un collecteur Python sous `data/local/bin/`, sur le modèle de `hermes-mail-recap.py` — domaine par domaine, sans toucher aux autres.
- **Retour utilisateur par conversation, pas par réponse au mail.** Le parsing IMAP est l'évolution naturelle, à ne construire que si le geste conversationnel ne se fait jamais.

---

@AGENTS.md

## graphify

Le graphe n'est **pas encore instancié** : au jalon 1 le dépôt ne contient que de la documentation, sur laquelle un graphe n'apporte rien. Il sera construit au jalon 3, quand les skills et les YAML existeront.

Règles, une fois `graphify-out/` en place :
- Pour une question sur le dépôt, lancer d'abord `graphify query "<question>"` si `graphify-out/graph.json` existe. `graphify path "<A>" "<B>"` pour les relations, `graphify explain "<concept>"` pour un concept précis.
- Lire `graphify-out/GRAPH_REPORT.md` uniquement pour une revue d'architecture large.
- Après modification, lancer `graphify update .` (AST seul, sans coût d'API).
