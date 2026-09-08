# Contexte projet — Hermès Découverte

> Dernière mise à jour : 2026-08-24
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

Trois skills Hermès qui, à intervalle régulier et sans intervention, cherchent des **candidats** dans un **domaine**, les notent contre le **profil** d'Arnaud, et envoient par mail ceux qui passent la barre — plus un tableau de bord pour suivre et arbitrer.

---

## Objectifs du projet

- Constituer et maintenir les trois niveaux de goût — **profil**, **famille**, **critères de domaine** — par une interview de mise en place, jamais à la main.
- Chercher et qualifier les candidats d'un domaine, en écartant ceux déjà vus via le **catalogue**.
- Noter chaque candidat sur 100 par **axes pondérés**, et n'envoyer que ce qui dépasse le seuil.
- Résumer le candidat et ses à-côtés dans une **fiche**.
- Apprendre des retours pour ajuster les poids — par diff proposé et validé, jamais en autonomie.

---

## Vision

Un deuxième domaine ne doit coûter qu'une interview. Toute la mécanique — recherche, filtre, notation, mémoire, envoi — est générique ; seul le contenu de la configuration change. La généricité vit dans la **mécanique**, jamais dans le contenu du profil : c'est l'erreur du premier modèle, corrigée par l'ADR 0006.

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
| Déploiement | Python (`deploiement/deployer.py`), `scp` vers `nas-hermes` | — |
| Tableau de bord (jalon 5) | conteneur Docker sur le NAS, Python + FastAPI + Jinja2, port 50009 | LAN et Tailscale |
| Graphe de connaissance | graphify | 0.9.16 |

NAS : QNAP TS-X53D, Celeron J4125 x86_64, ~11 Go utilisables dont 4 pris par Hermès. Docker 27.1.2, Compose v2 par Container Station.

---

## Structure de dossiers cible

```
skills/decouverte/
  decouverte/SKILL.md          le run périodique, et ses modes `repropose` et `amorce`
  decouverte/envoi.md          gabarit du mail, lu à l'exécution
  decouverte-setup/SKILL.md    l'interview de mise en place
  decouverte-bilan/SKILL.md    l'ajustement des poids, à la demande
etat-nas/                      copie de lecture des catalogues (hors dépôt)
config/
  profil.yaml                  niveau 1 — l'universel
  familles/<famille>.yaml      niveau 2 — fiction-narrative, sorties-plein-air...
  domaines/<domaine>.yaml      niveau 3 — axes, sources, identité, disponibilité
gabarits/
  domaine.yaml                 forme de référence d'un domaine, copiée par l'interview
  famille.yaml                 forme de référence d'une famille, copiée par l'interview
  catalogue.tsv                format de la mémoire d'un domaine (documentation)
scripts/
  poster-decouverte.py         poste les envois par mail, tourne sur le NAS
  normaliser-catalogues.py     ramene les lignes au bon nombre de champs, horaire
deploiement/
  deployer.py                  trois sauts : poste, NAS, scripts et jobs
  creer-jobs.py                cree les jobs, execute dans le conteneur
tableau-de-bord/
  Dockerfile, compose.yaml     conteneur, port 50009, user 1000:100
  app/lecture.py               YAML, catalogues, jobs.json, temoins, fiches
  app/sante.py                 les controles de sante, un par regle
  app/principal.py             les routes
  app/gabarits/, app/statique/ rendu
docs/adr/
```

Sur le NAS, en miroir : `/opt/data/skills/decouverte/`, `/opt/data/decouverte/<domaine>/catalogue.tsv`, sortie dans `/opt/data/out/decouverte/`.

---

## Feuille de route

| Jalon | Contenu | État |
|-------|---------|------|
| 1 | Bases : git, repo privé, CLAUDE.md, AGENTS.md, CONTEXT.md, ADR | fait |
| 2 | Modèle de données : trois niveaux, identité, catalogue, gabarit d'envoi | fait |
| 3 | Skill `decouverte` en archétype `flux`, puis graphify | fait — trois essais, format et arithmétique validés le 2026-08-21 |
| 4 | `decouverte-setup`, déployeur, mise à la poste : **en service, chaîne mail prouvée le 2026-08-22**. `decouverte-bilan` écrite mais jamais exécutée — elle exige huit statuts posés **par domaine**, relevé du 2026-08-24 : 1 sur `mangas`, 2 sur `webtoons`, 1 sur `carriere`, aucun catalogue sur les trois autres. **L'amorce déclarative (ADR 0013) est écrite le 2026-08-24 pour franchir ce plancher : reste à la passer sur un domaine.** | en cours |
| 5 | Tableau de bord : accueil en état de santé et vue par domaine **en service le 2026-08-23, en lecture seule**. Reste l'écriture des statuts, les actions, et la file de demandes | en cours |

L'archétype `quete` **est implémenté** depuis le 2026-08-22 : témoin `dormant`, étape 2 bis du run, envoi de clôture, régulation forcée à `absorbe`, pas de bloc `suivi` (ADR 0007, révision). Le cron n'est pas éteint — une skill de cron ne peut pas appeler `hermes cron delete` — c'est le run qui se neutralise en deux lectures.

Six domaines en service : `mangas`, `webtoons`, `jeux-video`, `randonnee` (flux), `voitures`, `carriere` (quête). Quatre familles.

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
Le glossaire de `CONTEXT.md` fait foi dans le code, les skills, les YAML et les échanges. En particulier : **« sujet » est proscrit** (ambigu entre domaine et candidat), **« œuvre » n'est pas générique** (un téléphone n'en est pas une — dire candidat), **« matching » est remplacé par correspondance** (forme courte : score), et **« veille » est réservé** à la skill `research/veille-quotidienne`, qui n'a rien à voir avec ce projet.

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
- Aucune skill n'écrit dans la configuration de sa propre initiative. Seuls `decouverte-setup` (interview) et `decouverte-bilan` (après accord explicite) y touchent.
- **L'agent n'écrit dans le catalogue qu'en ajout**, en fin de fichier, et ne modifie jamais une ligne existante. Il ne pose que le statut `proposee`. Tous les autres statuts appartiennent à Arnaud (ADR 0004, révision). **Seule exception, le run en `mode=amorce`** (ADR 0013) : le statut y vient d'un `verdict` écrit par Arnaud dans `amorce.exemples`, l'écriture reste en ajout seul, et `retenue` ne s'écrit jamais.
- **Aucun chemin absolu en dur dans une skill.** Elle résout sa racine à l'exécution sur une liste de candidats, et le régime en découle : `/opt/data` = réel, ailleurs = essai, sans écriture au catalogue (ADR 0010).
- Tout format de fichier d'état doit être manipulable **sans code** : lire, ajouter, rien de plus.
- **Les gabarits font foi pour la forme.** `gabarits/domaine.yaml` et `gabarits/famille.yaml` portent toutes les clés, commentées, avec la mention de l'étape qui les lit. `decouverte-setup` les **copie** ; elle ne s'inspire pas d'un domaine existant. Deux domaines ont été perdus par cette nuance : ce que la skill montrait à l'écran — un tableau d'axes aligné en trois colonnes — est ce que le modèle a écrit dans le YAML.
- **Toute contrainte éliminatoire s'écrit `{ mesure, max ou min, unite ou echelle }`** (ADR 0012), en `bornes` au niveau famille et en `disponibilite.contraintes` au niveau domaine. Ne jamais nommer une clé d'après le premier cas d'usage : `tonalite` a fini par dire quatre choses différentes dans quatre familles, dont `kilometrage_max: 5`.
- **Une famille identifiante impose un modèle non entraînant à tous ses domaines** (ADR 0011). `opportunites-professionnelles` décrit un parcours réel ; `carriere` doit donc porter un `execution.modele` qui n'entraîne pas. `profil.yaml`, lu par tous les domaines, reste hors de cette exception.

---

## Pièges et décisions non-évidentes

- **Aucun `execute_code` dans une skill lancée par cron.** Ni `python -c`, ni `sh -c`, ni script inline. Ces appels exigent une approbation humaine ; personne n'est devant l'écran, le run reste cinq minutes en `waiting_for_approval` puis échoue. C'est la raison du point précédent sur les formats de fichiers.
- **Le contexte d'un run est la ressource critique, avant le budget de requêtes.** Le run du 2026-08-21 est mort de ça : 67 k tokens après 8 min, 132 k après 20, puis chaque appel expirait à 240 s et le run tournait à vide sans rien écrire. Une skill de découverte pose ses résultats dans un fichier de travail au fil de l'eau et n'en garde rien en mémoire de conversation.
- **Le modèle par défaut du NAS ne suffit pas pour un run de découverte.** `poolside/laguna-s-2.1:free` a calé sur le contexte ci-dessus. Le domaine `mangas` porte donc son propre `execution.modele` — c'est précisément à ça que sert cette clé (ADR 0009).
- **La clé Google du NAS n'est pas morte.** Son retrait du 2026-08-17 reposait sur « quota épuisé en permanence » ; vérifié le 2026-08-21, AI Studio répond et expose 50 modèles. Ces 429 sont des limites de débit **par modèle** (« retry in 9.3s »), d'où la cascade intra-Google rétablie dans son `config.yaml`.
- **Palier gratuit OpenRouter : 20 requêtes/minute, par compte.** Les appels auxiliaires (compression, titres) y comptent. Un run trop dense déclenche des 429 en cascade. D'où : un run par domaine, décalés d'au moins 30 min, et un plafond sur les candidats re-vérifiés.
- **Le modèle global est gratuit, donc entraînant.** Ce qui passe par l'agent part potentiellement dans un jeu d'entraînement tiers. Assumé pour des goûts de lecture (ADR 0002), mais **aucune donnée identifiante dans `profil.yaml`**.
- **Un déploiement ne devine pas ce qu'il transporte.** `scp scripts/*.py` envoyait sur le NAS tout ce qui traînait dans le répertoire — un script d'analyse jetable y est arrivé le 2026-08-24, sans que rien ne le signale. Le déployeur nomme désormais ses scripts un par un (`SCRIPTS_RUNTIME`). Même leçon que la configuration hors dépôt : ce qui part sans être déclaré ne produit aucune erreur, seulement du silence.
- **`hermes-sync` ne fait circuler que `SOUL.md` et les skills.** Les données ne montent ni ne descendent. D'où la séparation configuration/état de l'ADR 0004, et le `scp` explicite du déploiement.
- **Le `sed` de QTS ne connaît pas le retour chariot** et supprime les `r` de fin de ligne des fichiers CRLF, silencieusement. `.gitattributes` impose LF. Ne jamais « corriger » un fichier par un `sed -i` de conversion sur le NAS : contrôler par `md5sum`.
- **Un crontab qui restreint le jour du mois ET le jour de la semaine déclenche sur l'union, pas l'intersection.** `0 7 1-7 * 6` part les 1 à 7 *et* tous les samedis. L'un des deux champs doit valoir `*`. Cron ne sait pas dire « premier samedi du mois ».
- **Le pas d'un champ crontab ne compte pas les semaines.** `0 10 * * 1/2` n'est pas « un lundi sur deux » : le pas s'applique aux valeurs du champ, soit lundi, mercredi, vendredi, dimanche. Le domaine `webtoons` le portait, avec un commentaire qui affirmait le contraire. Cron ne sait dire ni « premier samedi du mois », ni « une semaine sur deux ».
- **Une interview qui ne trouve pas le dépôt ne doit rien écrire ailleurs.** `decouverte-setup` lancée depuis Telegram a écrit `webtoons.yaml` sous `/opt/data/decouverte/domaines/` : hors dépôt, donc jamais versionné, jamais déployé, jamais doté d'un job. Il a vécu une journée sans que rien ne le signale — la configuration hors dépôt ne produit aucune erreur, seulement du silence.
- **L'heure du nom d'un fichier d'envoi est inventée par le modèle, et la protection ne tenait pas.** Le 2026-08-24, deux envois écrits à 10:23 et 16:04, sur des domaines dont les crons partent à 10h et à 7h, se sont tous deux appelés `-0700` : ni l'heure réelle, ni celle du cron, un `0700` constant. Deux runs d'un même domaine le même jour écrivaient donc encore dans le même fichier. La parade qui tient n'est pas l'heure mais la **vérification** : le run regarde si le nom existe et suffixe `-bis` plutôt que d'écraser. Ne jamais croire une protection fondée sur une valeur que le modèle produit librement.
- **Le nom d'un fichier d'envoi porte l'heure, pas seulement le jour.** Deux runs du même domaine le même jour — un déclenchement manuel après le run programmé — écrivaient dans le même fichier, et le second écrasait le premier. Les candidats du premier sont pourtant déjà au catalogue en `proposee` : jamais lus, jamais reproposés, perdus. Constaté le 2026-08-23 sur `carriere`, quatre postes dont le meilleur score du jour.
- **Un envoi écrit dans `out/decouverte/envoyes/` ne part jamais.** Ce dossier appartient au posteur, qui y déplace ce qu'il a déjà mis à la poste ; il ne le relit pas. Le run `voitures` du 2026-08-24 y a déposé son envoi — la skill disait `<racine>/out/decouverte/`, mais le modèle a listé le répertoire, vu le sous-dossier, et écrit dedans. Aucune erreur, aucun mail, et le compte rendu affichait fièrement le mauvais chemin. La skill interdit désormais le sous-répertoire en clair. Même classe que la configuration hors dépôt et que l'heure inventée : ce qui part au mauvais endroit ne produit aucune erreur, seulement du silence.
- **Le posteur ne connaît pas l'heure des runs.** Il tournait à 08:00, quand quatre domaines sur six finissent après — chaque envoi attendait 23 h. `hermes cron` n'a pas de crochet de fin de job : la seule façon de rapprocher le mail du run est de faire passer le posteur souvent. Il tourne donc toutes les heures ; en `--no-agent`, sans modèle, et silencieux quand il n'y a rien.
- **L'url d'un candidat doit mener à une version lisible.** Le filtre de disponibilité garde une œuvre parce qu'elle existe en français ou en anglais ; le lien de la fiche doit mener à cette version-là. Un webtoon coréen référencé par `comic.naver.com` est un candidat déclaré disponible que personne ne peut lire.
- **`retenue` est interdit dans une amorce de quête.** L'étape 2 bis du run clôt la quête dès qu'une ligne porte ce statut : un domaine amorcé avec un candidat `retenue` devient dormant au passage suivant, avant d'avoir cherché une seule fois. L'amorce d'une quête n'a donc que des écartés — elle sert au dédoublonnage et aux commentaires, pas au tableau d'écarts du bilan, qui a besoin des deux groupes.
- **`decouverte-bilan` ne tourne que depuis le dépôt, et son message d'erreur le cachait.** Elle lit `etat-nas/` et écrit dans `config/` : lancée depuis l'app desktop, elle ne trouve ni l'un ni l'autre et annonçait « aucun catalogue rapatrié » — alors que les catalogues étaient à jour dans le dépôt, invisibles depuis son répertoire courant. Le profil Hermès du poste (`~/AppData/Local/hermes/decouverte/`) ne porte aucun `catalogue.tsv` et n'en portera pas : le rapatriement sert le bilan, pas le run. La skill distingue désormais les deux pannes. Même classe de trou que `decouverte-setup` depuis Telegram.
- **La cascade de repli change le modèle en cours de route, et le catalogue n'en garde aucune trace.** Les trois passes d'amorce de `mangas` du 2026-08-24 ont tourné sur `gemini-3.6-flash`, `gemini-3.5-flash` puis `gemini-3.5-flash-lite` — le job déclare `gemini-3.6-flash`, la cascade décide du reste, et le compte rendu du run est le seul endroit où ça se lit. Or `decouverte-bilan` compare des `notes_axes` ligne à ligne : une colonne de plus serait un changement de schéma, donc la parade est le seuil de 1,0 point, désormais justifié aussi par là. **Une amorce vaut mieux en une seule passe** — la relance reste bon marché en requêtes, elle ne l'est pas en comparabilité.
- **L'ordre des colonnes d'un catalogue n'est pas le même partout.** `mangas` porte `url notes_axes score`, `carriere` et `webtoons` portent `url score notes_axes` — chacun cohérent avec son propre en-tête, aucun conforme à l'autre. Le tableau de bord lit par nom, donc rien ne casse ; mais un run qui écrit dans l'ordre du gabarit plutôt que dans l'ordre du fichier met le score sous `notes_axes`, et le domaine affiche 0 pour toujours, sans erreur nulle part. **L'en-tête du fichier fait loi, et ne se réordonne jamais.**
- **Le nombre de champs d'une ligne de catalogue est écrit par le modèle, et il dérape. Trois relevés, et la parade en prose a échoué.** `jeux-video` le 2026-08-25 : 13 champs pour 12 colonnes sur ses six lignes, une tabulation finale de trop. `voitures` le 2026-09-04 : 11 pour 13, `date_maj` et `commentaire` jamais écrits. `carriere` le 2026-09-07 : 14 pour 13 sur les trois lignes du run, **une tabulation vide au milieu**, après un `remuneration` vide — et c'est la forme la plus chère, parce que tout ce qui suit glisse d'un cran : `url` porte la référence de l'annonce, `score` porte l'url donc vaut 0, `statut` porte la chaîne des notes par axe, et le candidat sort du compte des candidats en attente. Rien ne lève d'erreur, jamais.
  - **La cause est un cran plus haut que le catalogue.** Le décalage de `carriere` était déjà dans `travail.tsv` — 11 champs pour un en-tête à 10 — et l'étape 10 l'a fidèlement recopié. La règle de comptage de l'étape 10 ne sert à rien quand le modèle **copie** au lieu de composer. Elle est donc portée aussi à l'étape 4, qui écrit le brouillon. Écarté par vérification : ni le contenu (la ligne du 2026-09-01, `remuneration` vide aussi, compte 13 juste), ni la configuration (`identite.champs` donne bien 13 colonnes).
  - **La leçon de fond : ce comptage ne reste pas dans les mains du modèle.** La parade du 2026-08-25 était une règle en prose, en gras, avec l'exemple et le compte exact — elle a échoué les deux fois suivantes, sur les deux formes qu'elle décrit. Troisième itération du même correctif, donc c'est l'architecture du garde-fou qui était fausse, pas sa formulation. Le comptage est désormais du code : `scripts/normaliser-catalogues.py`, job `decouverte normalisation`, toutes les heures à la minute 50, `--no-agent`. Il n'accepte une réparation que si elle est la **seule** à rendre la ligne plausible (`date_ajout` ISO, `url` http, `score` entier, `statut` du vocabulaire, `notes_axes` avec un `axe:note`) ; sinon il laisse et le dit. Il saute tout catalogue touché depuis moins d'un quart d'heure — un run y ajoute pendant quarante minutes sans respecter aucun verrou — et prend le même `catalogue.lock` que le tableau de bord.
  - **`ecriture.py` ne répare plus rien, et c'est ce qui corrige le pire du défaut.** Son `_normaliser` tronquait le *dernier* champ d'une ligne de 14 : le décalage restait, la tabulation parasite étant au milieu. Or la clé se construit sur les champs discriminants, qui précèdent le décalage — elle correspondait donc quand même, et un changement de statut écrivait `statut` par-dessus la colonne `notes_axes`. Rejoué sur la ligne réelle le 2026-09-08 : l'ancien code accepte et remplace les six notes par axe par le mot `jamais`. **Compenser un mauvais compte demande de savoir OÙ la tabulation est en trop, ce qu'un `[:attendus]` ne sait pas.** Un seul réparateur, celui qui le sait ; ailleurs on constate et on refuse.
  - **La dernière ligne mal comptée n'est plus invisible.** `lecture.py` lui accordait le bénéfice du doute (« un ajout est peut-être en cours ») ; elle devenait alors irréparable, puisque réparer passait par une modification de statut. Un candidat par domaine disparaissait pour de bon — constaté sur `carriere` et `voitures`. Seules les lignes de moins de trois champs gardent ce doute.
  - `gabarits/catalogue.tsv` montrait lui-même une ligne à 10 champs sous un en-tête à 12 (corrigé le 2026-08-25). **Ne jamais laisser un gabarit contredire sa propre règle** : c'est ce que le modèle recopie.
- **Un catalogue ne peut pas naître sans sa ligne d'en-tête.** Le tableau de bord lit les colonnes **par nom** et prend la première ligne non commentée pour l'en-tête : un fichier qui commence par un candidat perd ce candidat et renomme toutes les colonnes. Rien ne demandait au run d'écrire cet en-tête avant le 2026-08-24, et `gabarits/catalogue.tsv` l'attribuait à `decouverte-setup`, qui ne touche jamais à un catalogue. Vérifié en SSH le 2026-08-24 : les trois catalogues existants (`mangas`, `carriere`, `webtoons`) en portent un — les runs l'écrivaient sans qu'aucune règle ne l'exige. Les trois autres domaines n'ont pas encore de catalogue.
- **Un champ d'identité ne peut pas s'appeler `statut`.** Le catalogue porte déjà une colonne `statut`, qui appartient à Arnaud. `webtoons` déclarait un `statut` de parution : renommé `statut_publication`.
- **Aucune clé de configuration que rien ne lise, à aucun niveau.** Audit du 2026-08-21 : `toolsets` (aucun `--toolsets` sur `hermes cron create`), `objet` (le sujet du mail vient du titre de niveau 1 de l'envoi), `archetype_par_defaut` et `identite.affichage` étaient déclarés sans lecteur — les deux en ont un depuis (l'interview pour le premier, l'étape 4 du run pour le second). Refaire l'audit après chaque changement de modèle — une clé morte ment sur ce que le système fait. Audit du 2026-08-22 : `voitures` portait onze clés mortes, dont le seul budget du dispositif.
- **Rien n'entre dans `profil.yaml` que la mécanique ne lise.** `budget` et `decision` y ont séjourné sans lecteur (retirés le 2026-08-21). Il ne reste que `langues`, lu par le filtre de disponibilité, et `temps`, lu par l'axe `format_et_longueur`.
- **Pas d'accent dans les noms de fichiers et de chemins** destinés au NAS. `decouverte`, jamais `découverte`.
- **Lancer `hermes` depuis un shell d'agent exige la racine d'Avast.** Avast intercepte le TLS du poste (`aswMonFltProxy`) et signe avec une racine présente dans le magasin Windows, mais absente de certifi. `curl` passe — il utilise Schannel, donc le magasin Windows — pendant que Python échoue en `CERTIFICATE_VERIFY_FAILED`. L'IHM d'Hermès, elle, fonctionne normalement : le problème n'est ni Hermès ni le modèle. Remède, un faisceau concaténé :
  ```sh
  cat <venv>/Lib/site-packages/certifi/cacert.pem "C:/ProgramData/Avast Software/Avast/wscert.pem" > ca.pem
  SSL_CERT_FILE=ca.pem REQUESTS_CA_BUNDLE=ca.pem hermes -z "..." --skills decouverte --cli
  ```
- **`-m` et `--provider` sont ignorés en mode `-z`.** Testé en nom nu, en alias et en forme `openrouter/...` : le run part toujours sur le modèle par défaut du profil. Pour essayer un autre modèle depuis le poste, il faut changer ce défaut.
- **L'alias SSH `nas-hermes` ne déclare pas d'`IdentityFile`.** Sans `-i ~/.ssh/id_ed25519_qnap`, `ssh` essaie les clés par défaut, échoue, bascule sur le mot de passe et **reste bloqué** à attendre une saisie. Tout appel automatisé passe `-i` et `-o BatchMode=yes`.
- **`hermes cron list` ne montre pas les jobs en pause, et `creer-jobs.py` en recréait un par-dessus.** Constaté le 2026-09-08, en déployant : `decouverte webtoons` était en pause depuis la veille, donc absent de la liste, donc jugé absent, donc **recréé**. Le domaine s'est retrouvé avec deux entrées dans `jobs.json` — une en pause, une active — et il repartait le lundi suivant alors qu'il avait été arrêté. Un déploiement de routine défaisait une décision, en annonçant fièrement « job cree ». La source de vérité pour savoir ce qui existe est `cron/jobs.json`, pas la sortie d'une commande d'affichage : `jobs_existants()` le lit désormais, avec repli annoncé sur `hermes cron list` s'il est illisible. **Retenir la classe du piège : une commande d'affichage filtre, un fichier d'état non.** Le tableau de bord, lui, lisait déjà `jobs.json` — d'où l'affichage « en pause » qui était juste pendant que le déployeur se trompait.
- **Un nom de job est le préfixe d'un autre.** `decouverte mangas`, `decouverte mangas repropose`, `decouverte mangas amorce` : tester la présence d'un job par `nom in sortie_de_cron_list` rend vrai pour le domaine dès qu'une variante existe. Le job du domaine ne serait alors jamais recréé s'il disparaissait seul. Le piège est **retiré** depuis le 2026-09-08, pas contourné : `jobs_existants()` rend un ensemble de noms entiers, lus dans `jobs.json`, et `job_present` compare au caractère près. Ne pas y revenir par une recherche de sous-chaîne.
- **`trigger_job` ne déclenche plus rien, et rend « ok » quand même.** Il pose `next_run_at` à maintenant, à la seconde près ; or l'ordonnanceur d'Hermès refuse depuis peu tout `next_run_at` qui n'est pas une **occurrence exacte** de l'expression cron du job — il y voit une édition sauvage de `jobs.json`, réancre sur l'horaire naturel et passe au suivant, en journalisant `re-anchoring ... without firing`. Les quatre demandes du tableau de bord du 2026-08-24 sont mortes là, toutes rapportées « ok ». Trois entrées d'Hermès en meurent : `hermes cron run`, `POST /api/jobs/{id}/run`, et tout appel direct à `trigger_job`. La seule qui marche encore est l'outil agent `cron_job action=run`, qui exécute par `_execute_job_now` sans passer par `get_due_jobs`. La parade de `executer-demandes.py` est d'ancrer sur l'**occurrence précédente** : elle satisfait la garde par construction, la branche du run manqué tire une fois, tout de suite. Coût assumé, `catch_up_occurrences` gonfle et le log annonce un run manqué qui n'en est pas. Remonté en amont : [NousResearch/hermes-agent#94010](https://github.com/NousResearch/hermes-agent/issues/94010).
- **Un déclenchement posé n'est pas un run.** Le ramasseur des demandes travaille donc en deux temps, `demandes/` → `en-cours/` → `faites/` : il pose l'ancre, puis constate au passage suivant. Le témoin du tir est `cron.executions.latest_execution(job_id)` — une ligne y est écrite pour tout job jugé dû, **avant** le claim et donc avant le début du run. Ne pas prendre `last_run_at` pour ce témoin : il n'est écrit qu'à la fin, et un run de découverte dure quarante minutes. Trois états, séparés par l'ancre : nouvelle exécution = tiré ; ancre intacte = l'ordonnanceur n'a pas encore regardé ; ancre déplacée sans exécution = **déclenchement perdu**, et c'est ce dernier cas qui est resté muet le 2026-08-24.
- **`trigger_job` réveille un job en pause**, et notre parade le fait aussi : `enabled: True`, `paused_at` et `paused_reason` effacés. Déclencher une recherche sur un domaine en pause le remet donc en service pour de bon — ce n'est pas un run isolé. Le tableau de bord le dit avant d'envoyer la demande. En revanche l'ancrage ne fait que **programmer** : c'est l'ordonnanceur qui exécute, au tic suivant, donc un consommateur de demandes ne bloque jamais.
- **Un job déclenchable à la main seulement s'écrit `0 3 29 2 *`.** croniter refuse `0 0 30 2 *` (`CroniterBadDateError`) — une date qui n'existe jamais n'est pas une expression valide. Le 29 février, si : la prochaine occurrence tombe en 2028, donc le job ne part en pratique que sur demande, tout en portant le modèle du domaine. C'est ce qui permet à la re-proposition de `carriere` de ne pas repasser sur le modèle global gratuit. Mettre le job en pause ne marcherait pas : le déclenchement le réveillerait. **Ces jobs sont les plus exposés au piège précédent** : `hermes cron run` ne les démarre pas, et leur occurrence précédente est 2024-02-29 — c'est celle que `executer-demandes.py` leur pose, vérifiée le 2026-08-24 sur `webtoons repropose`.
- **`python:3.12-slim` n'embarque pas la base des fuseaux.** `ZoneInfo("Europe/Paris")` lève au démarrage, et Windows fait pareil. Le paquet `tzdata` la fournit — il est dans `requirements.txt` du tableau de bord, et le code retombe sur le fuseau système plutôt que de refuser de démarrer.
- **`docker compose` par SSH sur QTS a besoin d'un `HOME` accessible.** Le shell SSH pointe `HOME` sur `/share/homes/arnaud`, que la CLI docker ne peut pas créer : elle échoue en `mkdir … permission denied` avant même de parler au démon. Préfixer `HOME=/tmp DOCKER_CONFIG=/tmp/.docker`.
- **`subprocess.run(text=True)` décode avec le codec de la console Windows.** La sortie d'un `docker build` le fait tomber en `UnicodeDecodeError` avant qu'on ait lu le résultat. Toujours passer `encoding="utf-8", errors="replace"`.
- **PowerShell 5.1 lit l'UTF-8 sans BOM comme de l'ANSI.** Aucun caractère non-ASCII dans un `.ps1` — pas même un tiret cadratin, qui ressort en `â€”`.
- **Le cron natif d'Hermès tourne sur le NAS** et sait exécuter une skill : c'est lui qui ordonnance la découverte (ADR 0009). Le `PLAN.md:2151` du projet *Hermes NAS*, qui l'écarte comme « non documenté », est périmé — la veille elle-même y a migré.
- **Le partage SMB du NAS n'est pas monté sur le poste.** `\\KNAS\Container` répond mais refuse l'accès (erreur système 5). Le tableau de bord du jalon 5 contourne le problème en servant le fichier depuis le NAS plutôt qu'en le partageant.
- **`scp` prend un chemin hôte, `docker exec` un chemin conteneur.** `/share/CACHEDEV1_DATA/Container/hermes/data` et `/opt/data` désignent le même répertoire, mais un `docker exec` sur le chemin hôte rend `No such file or directory` sur un fichier pourtant déposé. Le déployeur tient les deux jeux de variables séparés.
- **`docker exec` doit tourner en `-u $HERMES_UID:$HERMES_GID`.** En root, les fichiers écrits dans `/opt/data` appartiennent à `admin` et deviennent inaccessibles au service (34 h de panne WhatsApp le 2026-08-15).

### Options écartées

- **Amorcer le catalogue depuis `/share/Data/*`.** Le conteneur monte `Livres`, `Jeux`, `Films`, `SeriesTV`, de quoi pré-remplir un catalogue avec ce qu'Arnaud possède déjà. Écarté le 2026-08-21 : le rapport coût/résultat ne le justifie pas. Ne pas le reproposer sans élément nouveau.

### Dettes assumées

- **Sources par recherche web uniquement.** Les API structurées (AniList en GraphQL POST, MangaDex en REST) sont hors de portée sans `execute_code`. Si la qualité des candidats déçoit sur un domaine, on lui ajoute un collecteur Python sous `data/local/bin/`, sur le modèle de `hermes-mail-recap.py` — domaine par domaine, sans toucher aux autres.
- **On ne peut pas créer ni déployer un domaine depuis Telegram.** À reprendre, c'est un vrai trou. `decouverte-setup` lancée depuis le NAS ne trouve pas `config/domaines/` et s'arrête ; le déployeur, même passé en Python le 2026-08-22, a besoin du dépôt. La cause n'est pas le langage du script : la source de vérité est un dépôt git qui n'existe que sur le poste. Le débloquer suppose un clone du dépôt sur le NAS — le mécanisme existe déjà pour le profil (`data/local/dist`) — et une skill de déploiement qui s'en serve. Tant que ce n'est pas fait, la création d'un domaine est un geste de poste.
- **Retour utilisateur par conversation, pas par réponse au mail.** Le parsing IMAP est l'évolution naturelle, à ne construire que si le geste conversationnel ne se fait jamais.

---

@AGENTS.md

## graphify

Le graphe n'est **pas encore instancié** : au jalon 1 le dépôt ne contient que de la documentation, sur laquelle un graphe n'apporte rien. Il sera construit au jalon 3, quand les skills et les YAML existeront.

Règles, une fois `graphify-out/` en place :
- Pour une question sur le dépôt, lancer d'abord `graphify query "<question>"` si `graphify-out/graph.json` existe. `graphify path "<A>" "<B>"` pour les relations, `graphify explain "<concept>"` pour un concept précis.
- Lire `graphify-out/GRAPH_REPORT.md` uniquement pour une revue d'architecture large.
- Après modification, lancer `graphify update .` (AST seul, sans coût d'API).
