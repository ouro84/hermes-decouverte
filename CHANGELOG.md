# Changelog

Format des versions : `XX.YY.ZZ` (Majeure.Mineure.Fix), aligné sur les releases GitHub.

## [Unreleased]

### Added
- **`decouverte-bilan` mesure si le score sépare les deux groupes**, étape 4 bis. Il analysait les axes un à un et ne demandait jamais si la notation, au seuil configuré, rejette effectivement ce qui a été rejeté — la seule décision que le dispositif prenne. Sur `mangas` le 2026-08-24 : les quatre écartés notent 71, 67, 90 et 64 pour un seuil de 60, donc **aucun** n'aurait été rejeté, et l'abandon le mieux noté dépasse 9 des 14 œuvres gardées. L'étape est bornée à une fenêtre de poids homogènes — la comparaison de scores n'est licite que là, et une amorce en crée une. Elle refuse de proposer un seuil calculé sur l'échantillon, et quand aucun écarté ne tombe sous le seuil elle interdit le diff de poids : ce qui manque est un axe, et l'ajout d'axe appartient à `decouverte-setup`.
- **L'amorce déclarative d'un catalogue** (ADR 0013). Un domaine déclare les candidats déjà vus par Arnaud, avec le verdict qu'il leur donne et le pourquoi ; un troisième mode du run, `mode=amorce`, les note et les porte au catalogue. `decouverte-bilan`, écrite au jalon 4 et jamais exécutée — son plancher de huit statuts posés par domaine était à 1 sur `mangas`, 2 sur `webtoons`, 1 sur `carriere` au 2026-08-24 — devient exploitable le jour de la mise en service d'un domaine au lieu d'attendre des mois de candidats consommés.
  - Nouvelle étape 3 bis de `decouverte-setup`, optionnelle : elle réclame **les deux côtés**, aimés et lâchés. Une liste de coups de cœur seuls produit huit statuts d'un même groupe, et le tableau d'écarts du bilan reste incalculable.
  - Les exemples orientent `recherche.requetes` et le paragraphe `affinite_libre`. **Ils ne touchent ni les axes ni les poids** : le bilan refuse de bouger un poids sous huit statuts, avec trois candidats par groupe et un écart d'au moins 1,0 — fabriquer un axe depuis deux titres déclarés serait la même faute avec moins de données.
  - **La notation est aveugle.** `travail.tsv` ne porte pas le `verdict`, relu seulement au moment d'écrire au catalogue. Sans cette séparation, le run note en sachant ce qui a plu et le bilan « découvre » la corrélation que le run vient de fabriquer.
  - Seule exception à « l'agent ne pose que `proposee` », et elle est bornée : le statut vient de la configuration, l'écriture reste en ajout seul, et `retenue` ne s'écrit jamais — en archétype `quete`, elle rendrait le domaine dormant avant sa première recherche.
  - Ni filtre de disponibilité, ni bornes, ni seuil, ni quota sur les exemples : un candidat déjà lu n'a pas à être déclaré accessible, et un `abandonnee` qui note 80 est le signal le plus utile que le bilan puisse recevoir.
  - Troisième job par domaine, `decouverte <domaine> amorce`, et un bouton dans la vue du domaine. Créé seulement si le domaine déclare des exemples. Rejouable : la passe mécanique du dédoublonnage ignore ce qui est déjà au catalogue.
- **Tableau de bord, jalon 5 — première tranche, en lecture seule.** Conteneur sur le NAS, port 50009, joignable en LAN et par le tailnet. Deux écrans : une page d'accueil qui est un **état de santé** du dispositif, et une vue par domaine. Python, FastAPI, Jinja2, aucun framework JS, aucun build.
  - La page d'accueil croise trois sources que rien ne croisait : la configuration, les catalogues, et `cron/jobs.json`. Neuf contrôles, vérifiés un par un sur une copie : job absent, job en pause, dernier run en échec, somme des poids ≠ 100, YAML illisible, famille introuvable, quête dormante, majorité de périmés, quota du prochain run à zéro. Un domaine sain n'affiche aucun diagnostic — le silence est l'état normal.
  - Aucun registre de domaines : la page liste `domaines/*.yaml` à chaque affichage, un domaine déployé apparaît au chargement suivant sans redémarrage.
  - Vue d'un domaine : filtre par statut avec compteurs, périmés à part et toujours en fin de liste, tri par score, date ou nom, et la fiche de l'envoi dépliable sous chaque candidat.
  - Table dense au-delà de 720 px, cartes en dessous, par requête de conteneur.
- **Le tableau de bord écrit.** Statut et commentaire modifiables depuis la vue d'un domaine, sans recharger la page. Trois champs et pas un de plus — `statut`, `commentaire`, et `date_maj` qui se pose toute seule. Aucune ligne n'est jamais ajoutée ni supprimée.
  - Verrou par fichier, relecture **juste avant** d'écrire, `rename` atomique, et copie `.bak` avant chaque écriture. La fenêtre de collision avec un ajout de l'agent a été mesurée : une ligne perdue sur dix ajouts avant la relecture tardive, **zéro sur soixante** après.
  - `retenue` exige une confirmation qui énonce la conséquence. C'est le seul statut dont l'effet est irréversible sans geste.
  - Nouveau contrôle de santé : **quête gagnée** — un `retenue` posé mais pas encore constaté par le run. Sans lui, la page affichait « en service » alors que la décision était prise.
- **Les actions du tableau de bord**, par une file de fichiers : chercher maintenant, re-proposer les candidats en sommeil, reprendre un job en pause, réveiller une quête close. Le tableau de bord tourne dans un autre conteneur — ni `hermes`, ni socket Docker, et il n'en aura pas.
  - `scripts/executer-demandes.py`, job `--no-agent` chaque minute, ramasse les demandes et appelle `cron.jobs.trigger_job`. **Il ne lance aucun run lui-même** : `trigger_job` ne fait que poser `next_run_at`, c'est l'ordonnanceur qui déclenche. Un run dure de dix à quarante minutes ; un script d'une minute qui l'attendrait bloquerait la file.
  - Un second job par domaine porte la re-proposition, avec le modèle du domaine — ce qui compte pour `carriere` et son modèle non entraînant (ADR 0011).
  - Le réveil d'une quête retire le témoin **et** repasse le candidat retenu en `proposee`. L'un sans l'autre ne sert à rien : le run suivant reconstaterait le statut et redéposerait le témoin.
  - Déclencher une recherche sur un job en pause le remet en service — `trigger_job` efface `paused_at`. Le bouton le dit avant de l'envoyer.
- `deploiement/deployer.py --tableau` : saut 4, porte le tableau de bord et reconstruit son conteneur. Hors du déroulé par défaut — reconstruire une image à chaque déploiement de configuration coûterait des minutes pour rien.

### Changed
- **Les axes de `mangas` sont revus, sur la foi des commentaires et non des écarts par axe.** Deux ajouts — `univers_et_lore` (20) et `rythme_et_ampleur` (10) — mesurent ce que cinq des dix-sept motifs d'amorce citent des deux côtés et qu'aucun axe ne portait. `reception` est retiré : poids 10 pour un écart de +0,11, et 5/5 donné à deux œuvres abandonnées. `confort_de_tonalite` passe de 15 à 5, séparant −0,07 et jouant à l'envers aux extrêmes. Six axes deviennent sept, la somme reste à 100. **Les poids des deux nouveaux axes sont un pari** : aucun candidat n'a jamais été noté dessus.
- **Les liens externes du tableau de bord s'ouvrent dans un onglet neuf.** Les deux liens « Source » d'une fiche, et tout lien http(s) contenu dans le corps d'une fiche rendu depuis le markdown de l'envoi. Cliquer une source remplaçait la page d'arbitrage : filtres, tri et fiches dépliées étaient perdus, et rien ne les restaure. `rel="noopener noreferrer"` accompagne chaque `target` — le contenu des fiches vient de pages relevées par l'agent, il n'a pas à accéder à `window.opener`. Les liens neutralisés par la sanitisation (relatifs, `javascript:`, autres protocoles) restent en `href="#"` sans `target`.
- L'interface s'intitule **« Dashboard Découverte »**, fil d'Ariane compris. Le concept reste « tableau de bord » dans le code, les skills et le glossaire — c'est un nom de produit, pas un terme du domaine.
- **Les filtres de statut sont cumulatifs** sur la vue d'un domaine, et une puce « tous » les prend d'un coup. `?statuts=proposee,rejetee` montre les deux ; cliquer une puce l'ajoute ou la retire. Les périmés restent orthogonaux : ils ne répondent qu'à leur propre puce et passent toujours en fin de liste.

### Fixed
- **Le déploiement ne porte plus sur le NAS n'importe quel `.py` traînant dans `scripts/`.** Il envoyait `scripts/*.py`, donc tout le contenu du répertoire : un `analyze_mangas.py` écrit par une session de travail s'est retrouvé sur le NAS le 2026-08-24, où rien ne le réclamait. Inoffensif faute de job qui l'appelle, et surtout invisible. Les deux scripts d'exécution sont désormais nommés un par un dans `SCRIPTS_RUNTIME` ; un script déclaré mais absent fait échouer le déploiement, un script présent mais non déclaré est signalé et laissé sur place.
- **Un envoi n'écrase plus jamais un envoi existant.** L'heure dans le nom du fichier, ajoutée le 2026-08-23 pour empêcher deux runs du même jour de se marcher dessus, ne protégeait rien : le modèle l'inventait. Deux envois écrits à 10:23 et 16:04, sur des domaines dont les crons partent à 10h et à 7h, se sont tous deux appelés `-0700`. Le run vérifie désormais l'existence du nom avant d'écrire et suffixe `-bis` le cas échéant — une parade qui tient même quand l'heure est fausse. Et la skill dit en clair que `HHMM` est l'heure de l'horloge au moment de l'écriture, ni celle du cron, ni une valeur par défaut.
- **`decouverte-bilan` annonçait la mauvaise panne.** Lancée hors du dépôt — app desktop, Telegram, NAS — elle ne voit ni `etat-nas/` ni `config/`, et disait « aucun catalogue rapatrié » alors que les catalogues étaient à jour : ils étaient simplement invisibles depuis son répertoire courant. Elle distingue désormais deux pannes et deux messages, et dit en tête qu'elle ne tourne que depuis le dépôt. Annoncer le mauvais remède envoie réparer ce qui n'est pas cassé.
- **L'ordre des valeurs écrites au catalogue suit l'en-tête du fichier, pas celui du gabarit.** `mangas` porte `url notes_axes score`, `carriere` et `webtoons` l'inverse. Un run écrivant dans l'ordre du gabarit aurait mis le score sous `notes_axes` : aucune erreur nulle part, le tableau de bord lisant par nom, mais un score affiché à 0 pour toujours. L'en-tête du fichier fait loi et ne se réordonne jamais.
- **Le run écrit la ligne d'en-tête quand il crée un catalogue.** Rien ne le lui demandait : le tableau de bord lit les colonnes par nom et prend la première ligne non commentée pour l'en-tête, donc un catalogue né sans en-tête perdait son premier candidat et renommait toutes ses colonnes. Le gabarit attribuait par ailleurs cet en-tête à `decouverte-setup`, qui ne touche jamais à un catalogue.
- **L'idempotence des jobs ne tenait plus.** Le test était une sous-chaîne : `"decouverte mangas" in deja` est vrai dès que `decouverte mangas repropose` existe, et le job du domaine n'aurait jamais été recréé s'il avait disparu seul. `job_present` refuse désormais une occurrence suivie d'un suffixe de variante.
- **Le nom du fichier d'envoi porte l'heure** : `decouverte-<domaine>-AAAA-MM-JJ-HHMM.md`. Deux runs le même jour écrasaient le premier envoi, dont les candidats étaient pourtant déjà au catalogue en `proposee` — perdus, jamais lus, jamais reproposés. Quatre postes y sont passés le 2026-08-23 sur `carriere`.
- **Le posteur passe toutes les heures** au lieu d'une fois à 08:00. Quatre domaines sur six finissent après le passage unique et attendaient 23 h. `hermes cron` n'a pas de crochet de fin de job ; le posteur tourne en `--no-agent`, sans modèle, et reste silencieux quand il n'y a rien à envoyer.
- **L'url d'un candidat mène à une version lisible dans une langue du profil.** Le premier envoi `webtoons` renvoyait vers `comic.naver.com`, en coréen, pour une œuvre disponible en anglais et en français sur `webtoons.com`.
- **`carriere` rejette le hors-Toulouse sans full remote explicite.** Un poste parisien muet sur le télétravail était noté 3/5 sur `localisation_et_modalites` et passait le seuil. C'est désormais éliminatoire, avec la charge de la preuve inversée : l'absence de mention vaut rejet.
- Le garde-fou « un score au-dessus de 90 exige tous les axes à 4 ou 5 » est retiré. Il contredisait l'arithmétique qu'il devait protéger — un candidat à 91,6 avec un axe léger à 3/5 est un calcul juste. Le contrôle qui reste est le seul qui vaille : refaire l'addition.

### Added
- **Cinq nouveaux domaines** : `voitures` et `carriere` (archétype `quete`), `randonnee`, `jeux-video` et `webtoons` (archétype `flux`), rattachés à quatre familles — `voitures-familiales`, `opportunites-professionnelles`, `sorties-plein-air` et `fiction-narrative`.
- **Archétype `quete` implémenté** (ADR 0007, révision) : détection du statut `retenue`, témoin `dormant` déposé dans l'état du domaine, envoi de clôture, run neutralisé en deux lectures ensuite. Le cron n'est pas éteint — une skill de cron ne peut pas appeler `hermes cron delete`.
- **Péremption** : `peremption_jours` au domaine. Un candidat périmé sort du stock en attente et cesse d'être rappelé, sans que sa ligne au catalogue soit modifiée. `carriere` à 45 jours, `voitures` à 30.
- **Gabarits de configuration** : `gabarits/domaine.yaml` et `gabarits/famille.yaml`, toutes clés présentes, commentées, avec la mention de l'étape qui les lit. `decouverte-setup` les copie désormais au lieu de s'inspirer d'un domaine existant.
- `identite.affichage` accepte un gabarit — `"{intitule} — {entreprise}"` — en plus d'un nom de champ nu.
- ADR 0011 (données identifiantes contre modèle non entraînant) et ADR 0012 (grammaire unique des bornes).

### Changed
- **Le déployeur passe de PowerShell à Python** : `deploiement/deployer.py` remplace `deployer.ps1`, retiré. Le script PowerShell était correct mais inlançable en pratique — aucun modèle n'a su l'appeler seul, et ses paramètres à tirets ne survivent pas à un shell autre que PowerShell. Mêmes trois sauts, même simulation, même rapatriement ; les étapes qui écrivent dans le profil Hermès du poste s'auto-sautent hors Windows. Nouveau `--skills-nas`, qui porte les skills par `scp` sans attendre que le NAS tire le clone git de `hermes-sync`.
- `carriere` tourne sur `deepseek/deepseek-v4-flash-0731`, non entraînant, comme l'exige l'ADR 0011. Le job avait été mis en pause le temps de trancher.
- **`tonalite` devient `bornes`, `narration` devient `preferences`** (ADR 0012). Toute contrainte éliminatoire s'écrit `{ mesure, max ou min, unite ou echelle }`, au niveau famille comme au niveau domaine (`disponibilite.contraintes`). Le budget, cité par le filtre depuis le jalon 2 sans qu'aucun domaine ne le porte, est enfin exercé par `voitures`.
- La famille `jeux-video` est supprimée : le domaine rejoint `fiction-narrative`, son gameplay redevient un axe. Une famille homonyme de son unique domaine ne factorise rien.
- En archétype `quete`, `regulation` vaut toujours `absorbe` : on accumule pour comparer avant de décider.
- `suivi.statuts_surveilles: []` neutralise la détection des suites, pour un domaine dont les candidats n'ont pas de continuation — un sentier de randonnée n'a pas de saison 2.

### Fixed
- **L'interview produisait des domaines non exécutables.** `voitures` et `webtoons`, écrits par deux runs indépendants de `decouverte-setup`, divergeaient du schéma sur les six mêmes points : `axes` en mapping plat, `seuil`/`frequence`/`modele` à la racine au lieu de `envoi`/`execution`, `identite.champs` sans `discriminant`, `en_tete` au lieu de `affichage`, `famille` absente, clés de disponibilité inventées. Cause : le seul format montré par la skill était l'affichage d'écran des axes, le bloc `execution` n'était jamais nommé, et la référence de forme arrivait en une phrase à la dernière étape. Corrigé par les gabarits, une liste de contrôle avant écriture, et l'avertissement explicite « ce tableau est un affichage d'écran, pas le format du fichier ».
- L'interview écrivait la configuration hors du dépôt quand elle ne le trouvait pas — c'est ainsi que `webtoons`, créé depuis Telegram, a vécu une journée sur le NAS sans être versionné, déployé, ni doté d'un job. Elle s'arrête désormais et le dit.
- Deuxième piège du crontab documenté : `0 10 * * 1/2` n'est pas « un lundi sur deux » mais lundi, mercredi, vendredi, dimanche. `webtoons` le portait, commentaire faux à l'appui.
- Un champ d'identité nommé `statut` entrait en collision avec la colonne `statut` du catalogue, qui appartient à Arnaud. Renommé `statut_publication` dans `webtoons`.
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
