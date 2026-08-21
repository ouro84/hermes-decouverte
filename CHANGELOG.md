# Changelog

Format des versions : `XX.YY.ZZ` (Majeure.Mineure.Fix), aligné sur les releases GitHub.

## [Unreleased]

### Added
- Bases du dépôt : `git`, repo GitHub privé, `.gitattributes` imposant LF pour le NAS QTS.
- `CLAUDE.md` réécrit pour le projet Découverte (l'ancien décrivait l'agent de recherche d'emploi).
- `AGENTS.md` : contraintes d'exécution applicables à toute skill du dépôt.
- `CONTEXT.md` : glossaire du domaine, avec les termes proscrits.
- Cinq ADR fondateurs (`docs/adr/0001` à `0005`).
- Modèle de données : `config/profil.yaml`, `config/domaines/mangas.yaml`, `gabarits/catalogue.tsv`, `gabarits/envoi.md` — avec un jeu d'exemple mangas, à remplacer par la première interview.
- `deploiement/deployer.ps1` : les deux sauts (dépôt → profil Hermès du poste, config → NAS par `scp`), avec `-Simulation`.
- Ordonnancement par le **cron natif d'Hermès** plutôt que par un script shell et la crontab QTS : un modèle et un prompt maître par domaine, et plus aucune ligne de crontab à coller à la main (ADR 0009).
- **Racine résolue à l'exécution** et **régime d'essai** : la skill est appelable depuis le poste comme depuis Telegram ; hors du NAS elle produit un envoi suffixé `-essai` et n'écrit pas dans le catalogue (ADR 0010).
- Skill `decouverte` (archétype `flux`) : composition du profil effectif sur trois niveaux, régulation du débit, recherche bornée, filtres, dédoublonnage en deux passes, notation par axes avec règle de non-décision de l'affinité libre, détection des suites, envoi, ajout au catalogue, mode `repropose`.

### Fixed
- Le premier essai a rendu des scores inventés (un 100/100 sur une fiche nommant pourtant un axe faible), une suite fabriquée sur un catalogue vide, et aucune exploration. Quatre correctifs : notes par axe écrites **avant** le score et affichées dans la fiche, échelle bornée (100 interdit, >90 exige tous les axes à 4 ou 5), garde-fou « catalogue vide ⇒ aucune suite », et recherche obligatoire dont le nombre est reporté au compte rendu.

- Deuxième essai : l'arithmétique des scores est désormais exacte (93, 92, 89 recalculés à la main, tous justes) et les quatre recherches ont bien été lancées. Restait un trou de comptabilité — 15 candidats trouvés, 3 notés, 12 disparus. La skill note maintenant **tous** les survivants, le quota s'appliquant après notation, et le compte rendu doit boucler : `trouves = ecartes + doublons + notes`, `notes = retenus + sous le seuil`.

- Skill `decouverte-setup` : l'interview de mise en place. Trouve le dépôt, réutilise une famille existante quand il y en a une, **propose** les axes pondérés à amender, tient la somme à 100 et le plafond de 25 sur l'affinité libre, et n'écrit aucun fichier sans accord explicite.
- `deploiement/creer-jobs.py` et saut 3 du déployeur : le bloc `execution` d'un domaine devient un job du cron natif. Script exécuté dans le conteneur, pour que les apostrophes du prompt maître ne traversent pas trois étages d'échappement shell.

- Première interview réelle, trois défauts corrigés : le dépôt se détecte au lieu d'être demandé, chaque question dit ce qu'elle change en aval, et l'interview refuse un crontab restreignant à la fois le jour du mois et le jour de la semaine — `0 7 1-7 * 6` annonçait « premier samedi du mois » et serait parti une dizaine de fois par mois.
- L'interview ne réutilise plus une famille en silence : elle la montre en entier et demande si elle tient toujours. Elle porte les bornes et l'affinité libre, donc une bonne part de la note.
- `profil.yaml` réduit à ce qui est réellement lu : `budget` et `decision` retirés, aucun filtre ni axe ne les consultait.

- `scripts/poster-decouverte.py` : poste par mail tout envoi nouveau dans `out/decouverte/`, puis le déplace dans `envoyes/`. Générique — il ne connaît aucun domaine, en ajouter un ne demande pas d'y toucher. N'appelle pas l'agent : job `--no-agent --script` du cron natif, sortie vide quand il n'y a rien à poster. Conventions SMTP et garde-fou de cloisonnement repris tels quels de `hermes-mail-recap.py`.

- **Mise en service le 2026-08-21** : deux jobs actifs sur le NAS — `decouverte mangas` le 1er de chaque mois à 7 h, `decouverte mise a la poste` tous les jours à 8 h. Premier envoi réel attendu le 1er septembre.

- Skill `decouverte-bilan` : lit les catalogues rapatriés, sépare les candidats retenus des écartés, compare la moyenne de chaque axe entre les deux groupes, et propose un diff justifié. **Plancher à huit statuts posés** avant tout ajustement de poids ; en dessous, elle s'en tient aux commentaires. Deux accords séparés, domaine et famille, la famille listant nommément les autres domaines qu'elle affecte.
- `deployer.ps1 -Rapatrier` : descend les catalogues du NAS dans `etat-nas/`, en lecture seule et hors dépôt. Le bilan écrit une configuration qui vit ici et lit un état qui vit là-bas ; cette copie comble l'écart sans rien renvoyer.

- Audit des clés de configuration : chaque clé doit avoir un lecteur. `toolsets` retiré (`hermes cron create` n'en accepte pas — remplacé par `effort`, qui lui est appliqué via `--reasoning-effort`), `objet` retiré (le sujet du mail vient du titre de l'envoi), `identite.affichage` désormais nommé par la skill de run, `archetype_par_defaut` exploité par l'interview.

- Premier run réel sur le NAS : échec par saturation de contexte, pas par défaut de logique. La skill accumulait résultats de recherche et pages extraites jusqu'à 132 k tokens. Elle pose désormais tout dans un `travail.tsv` au fil de l'eau — écriture après chaque recherche, notation par lots de cinq, pitch écrit et page oubliée — et le domaine `mangas` porte son propre modèle, `gemini-3.6-flash`.
- Cascade Gemini rétablie dans le `config.yaml` du NAS : son retrait du 17 août reposait sur un quota jugé mort, qui est en fait une limite de débit par modèle.

- **Run de validation concluant le 2026-08-21** : `completed` en 4 min 30 contre un run precedent jamais abouti en 28 min. `travail.tsv` rempli au fil de l'eau, cinq scores recalcules a la main et tous exacts, catalogue ecrit en regime reel.
- Ambiguite du seuil levee : un score exactement egal au seuil passe. « Depasse le seuil » laissait le cas limite a l'interpretation du modele.

- **Chaîne complète prouvée le 2026-08-22** : mail reçu. cron natif → skill → recherche → notation → catalogue → envoi → boîte aux lettres, avec le déplacement du fichier dans `envoyes/` après envoi réussi.

### Changed
- Modèle refondu en **trois niveaux** (profil, famille, domaine) : le premier modèle ne tenait que pour la fiction narrative. Nouveau `config/familles/fiction-narrative.yaml`, règle d'héritage `_ajoutes` / `_retires` (ADR 0006).
- **« Candidat »** remplace « œuvre » comme terme du modèle ; chaque domaine déclare son libellé d'affichage (ADR 0007).
- Deux **archétypes** de domaine, `flux` et `quete`, déclarés dès maintenant, seul `flux` implémenté (ADR 0007).
- **Identité déclarée par le domaine** et dédoublonnage en deux passes, mécanique puis holistique plafonnée ; en cas d'hésitation, on propose.
- L'agent devient **écrivain en ajout seul** sur le catalogue, qui gagne les notes par axe et devient co-éditable (ADR 0004, révision).
- **Régulation du débit** par domaine : `absorbe`, `reduit`, `saute`.
- Tableau de bord acté en **jalon 5** : conteneur sur le NAS, LAN et Tailscale, pas de base hébergée (ADR 0008).
