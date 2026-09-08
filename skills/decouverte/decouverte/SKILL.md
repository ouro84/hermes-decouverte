---
name: decouverte
description: >-
  Recherche periodique de candidats dans un domaine, notes contre le profil
  d'Arnaud. Lit /opt/data/decouverte/domaines/<domaine>.yaml et les niveaux
  dont il herite, ecarte ce qui figure deja au catalogue, note sur 100 par axes
  ponderes, et ecrit un envoi dans /opt/data/out/decouverte/. Appelee par le
  cron avec domaine=<nom>, eventuellement mode=repropose ou mode=amorce.
tags: []
related_skills: []
---

# Decouverte

Tu cherches des candidats dans un domaine et tu ecris un envoi avec ceux qui passent le seuil. Le domaine t'est donne dans le prompt : `domaine=mangas`.

Le prompt peut porter un mode, et alors tu ne fais pas le run ordinaire. Les deux sections dediees sont tout en bas :

- `mode=repropose` : tu rouvres les candidats en sommeil au lieu d'en chercher de nouveaux.
- `mode=amorce` : tu notes les candidats deja vus que le domaine declare, et tu les ecris au catalogue avec le statut qu'Arnaud leur a donne.

## Ton contexte est ta ressource la plus rare

Ce run a echoue une fois pour cette seule raison. Il gardait en memoire de conversation tous ses resultats de recherche et toutes ses pages extraites : 67 000 tokens apres huit minutes, 132 000 apres vingt, puis chaque appel au modele expirait et le run tournait a vide sans rien produire.

**La regle qui en decoule, et qui prime sur le confort d'ecriture :**

> Des qu'une information est acquise, **ecris-la dans le fichier de travail et oublie la source**. Ne recopie jamais un resultat de recherche, ne reproduis jamais le texte d'une page extraite, ne redis jamais dans une reponse ce qui est deja dans un fichier.

Le fichier de travail `travail.tsv` est ton brouillon. Contrairement au catalogue, tu le reecris librement — il t'appartient, il est efface au debut de chaque run.

```
etat	titre	titre_original	auteur	annee	editeur	url	notes_axes	score
neuf	Pluto	PLUTO	Naoki Urasawa	2003	Kana	https://...
```

`etat` vaut successivement `neuf`, puis `indisponible`, `doublon` ou `garde`, puis `note`. Les colonnes d'identite sont celles que le domaine declare.

**UN CHAMP VIDE, C'EST UNE SEULE TABULATION.** Dans ce qui suit, `>` marque une tabulation. Deux tabulations de suite creent un champ de PLUS, et tout ce qui suit glisse d'un cran :

```
... CDI > > cls-219357 ...      faux : deux tabulations pour un seul champ vide
... CDI > cls-219357 ...        juste
```

Ce brouillon est recopie tel quel au catalogue a l'etape 10, donc une tabulation en trop ici s'y retrouve. Elle y coute cher : le catalogue affiche alors un score de 0 et une url qui ne mene nulle part. C'est arrive le 2026-09-07 sur `carriere`, ou `remuneration` etait vide — sur les trois candidats du run, et les trois sont sortis du compte des candidats en attente.

Avant de passer a la ligne suivante, compte : autant de champs que l'en-tete en a de colonnes.

## Contrainte d'execution — a lire avant tout

Tu tournes **sans personne devant l'ecran**, declenche par un cronjob. Aucune demande d'approbation ne peut etre satisfaite : elle bloquerait le run pendant cinq minutes puis echouerait.

- **N'utilise jamais `execute_code`**, ni `python -c`, ni `sh -c`, ni aucun script inline.
- Manipule les fichiers **uniquement avec les outils de lecture et d'ecriture de fichiers**. Les formats sont choisis pour s'en contenter.
- Si tu penses avoir besoin de code, c'est que tu as choisi la mauvaise approche. Signale-le dans ton compte rendu et passe a la suite.
- **Tu n'envoies pas le mail.** Tu ecris le fichier d'envoi ; le script qui t'a lance s'en charge.

## Fichiers

Tous les chemins sont relatifs a une **racine**, que tu determines a l'etape 0. Tu ne codes jamais un chemin absolu en dur.

| Role | Chemin |
|---|---|
| Profil, niveau 1 | `<racine>/decouverte/profil.yaml` |
| Famille, niveau 2 | `<racine>/decouverte/familles/<famille>.yaml` |
| Domaine, niveau 3 | `<racine>/decouverte/domaines/<domaine>.yaml` |
| Catalogue du domaine | `<racine>/decouverte/<domaine>/catalogue.tsv` |
| Fichier de travail du run | `<racine>/decouverte/<domaine>/travail.tsv` |
| Temoin de quete close | `<racine>/decouverte/<domaine>/dormant` |
| Envoi produit | `<racine>/out/decouverte/decouverte-<domaine>-AAAA-MM-JJ-HHMM.md` |
| Gabarit de l'envoi | `<racine>/skills/decouverte/decouverte/envoi.md` |

Les YAML font foi. Tu ne les modifies jamais.

## Deroule

### 0. Trouver ta racine, et ton regime

Tu peux tourner sur le NAS ou sur le poste d'Arnaud. Les repertoires n'y sont pas au meme endroit, et tu n'as pas le droit de deviner.

Essaie de lire ces fichiers **dans l'ordre**. Le premier qui repond fixe ta racine et ton regime, et tu t'arretes la.

| Ordre | Fichier a essayer | Racine | Regime |
|---|---|---|---|
| 1 | `/opt/data/decouverte/profil.yaml` | `/opt/data` | **reel** |
| 2 | `~/AppData/Local/hermes/decouverte/profil.yaml` | `~/AppData/Local/hermes` | **essai** |
| 3 | `~/.hermes/decouverte/profil.yaml` | `~/.hermes` | **essai** |

Si le tilde n'est pas resolu par l'outil de fichier, remplace-le par ton repertoire personnel et reessaie une fois.

Si aucun des trois ne repond, **arrete-toi** : dis dans ton compte rendu que la configuration n'est pas deployee, et n'invente pas de valeurs.

Les deux regimes ne different que sur un point, a l'etape 10 — et au point 8 du mode amorce, qui est l'autre endroit ou l'on ecrit au catalogue : **en regime essai, tu n'ecris rien dans le catalogue.** Le catalogue de reference vit sur le NAS ; un run du poste qui y ajouterait des lignes creerait une seconde verite que le tableau de bord ne verrait jamais. Tout le reste — recherche, notation, envoi — est identique.

### 0 bis. Verifier que le domaine n'est pas dormant

Essaie de lire `<racine>/decouverte/<domaine>/dormant`.

**S'il existe, le run est fini.** Ce domaine etait une quete, elle est close. Tu ne lis aucune configuration, tu ne cherches rien, tu n'ecris aucun envoi. Deux lectures de fichier auront suffi, et le job du cron ne coute plus rien.

Ecris ceci dans ton compte rendu, et rien d'autre :

```
domaine · quete close, domaine dormant
temoin : <racine>/decouverte/<domaine>/dormant
<le contenu du temoin, une ligne>
Aucune recherche lancee, aucun envoi ecrit.
```

S'il n'existe pas, continue normalement. Un fichier absent est le cas ordinaire.

### 1. Lire la configuration et composer le profil effectif

Lis `<racine>/decouverte/domaines/<domaine>.yaml`. Il declare sa `famille` : lis `<racine>/decouverte/familles/<famille>.yaml`, puis `<racine>/decouverte/profil.yaml`.

Compose le profil effectif en superposant les trois, du plus general au plus specifique :

- **Valeur simple** : le plus specifique l'emporte. Si le domaine declare `budget`, il remplace celui du profil.
- **Liste** : pars de la liste du niveau le plus general, puis applique les `<liste>_ajoutes` et `<liste>_retires` de chaque niveau, dans l'ordre profil, famille, domaine.

Exemple a suivre a la lettre :

```
profil.yaml    rejets_absolus: []
famille        rejets_ajoutes: [horreur]
domaine        rejets_ajoutes: [isekai de reincarnation]
->  rejets effectifs : horreur, isekai de reincarnation
```

```
profil.yaml    rejets_absolus: []
famille        rejets_ajoutes: [horreur]
domaine        rejets_retires: [horreur]
->  rejets effectifs : aucun
```

Trois blocs comptent pour la suite, en plus des rejets :

- **`bornes`**, declarees par la famille. Chaque borne est une contrainte eliminatoire, lue a l'etape 5 :

  ```yaml
  - { mesure: noirceur, max: 5,   echelle: "0-5" }   # un jugement, de 0 a 5
  - { mesure: denivele, max: 100, unite: m }         # une mesure reelle
  ```

  Un domaine peut en ajouter par `bornes_ajoutees`, ou en retirer par `bornes_retirees: [<mesure>]`, qui cite la mesure par son nom.

- **`preferences`**, declarees par la famille : une cle, une valeur parmi `recherche`, `accepte`, `evite`, `indifferent`. Ce n'est pas un filtre — c'est de la matiere pour la notation de l'etape 7.

- **`disponibilite.contraintes`**, declarees par le domaine. Meme grammaire que les bornes, meme traitement eliminatoire.

Verifie une chose avant de continuer : **la somme des poids des axes du domaine vaut 100**. Si ce n'est pas le cas, arrete-toi et dis-le dans ton compte rendu — ne corrige pas toi-meme.

### 2. Lire le catalogue

Lis `<racine>/decouverte/<domaine>/catalogue.tsv`. Les lignes commencant par `#` sont des commentaires, la premiere ligne utile est l'en-tete des colonnes. S'il n'existe pas, pars de rien.

Retiens pour la suite : toutes les valeurs d'`url`, tous les champs d'identite de chaque ligne, et le nombre de lignes au statut `proposee`.

**Les candidats perimes ne comptent pas.** Si le domaine declare un `peremption_jours` non nul, une ligne au statut `proposee` dont la `date_ajout` remonte a plus de `peremption_jours` est **perimee** : elle ne compte pas dans le stock en attente, et elle ne sera pas rappelee dans l'envoi. Sa ligne au catalogue **n'est pas modifiee** — tu n'y touches pas, tu l'ignores. Note leur nombre pour le compte rendu.

Un `peremption_jours: null` veut dire que rien ne perime : c'est le cas ordinaire.

### 2 bis. La quete est-elle gagnee ?

Cette etape ne concerne que les domaines en `archetype: quete`. En `flux`, passe directement a l'etape 3.

Cherche au catalogue une ligne au statut **`retenue`**. S'il n'y en a aucune, continue normalement : la quete est ouverte.

S'il y en a une, **la quete est close** et ce run est le dernier. Dans l'ordre :

1. Ecris le temoin `<racine>/decouverte/<domaine>/dormant`, une seule ligne :

   ```
   2026-09-14	quete close	<le champ d'affichage de la ligne retenue>
   ```

2. Ecris l'envoi de cloture, en suivant la section « Quand une quete se clot » du gabarit d'envoi.
3. Arrete-toi la. **Aucune recherche, aucune notation, aucun ajout au catalogue.**

**En regime essai, tu n'ecris pas le temoin** — comme pour le catalogue, le poste ne decide pas de l'etat du NAS. Tu ecris l'envoi de cloture suffixe `-essai` et tu le dis dans ton compte rendu.

### 3. Appliquer la regulation du debit

Soit `attente` le nombre de candidats au statut `proposee`, **perimes exclus** — proposes, jamais consommes, et encore valables. Selon `envoi.regulation` du domaine :

| `regulation` | Quota du run |
|---|---|
| `absorbe` | `max_candidats_envoyes`, inchange |
| `reduit` | `max_candidats_envoyes - attente`, plancher a 0 |
| `saute` | si `attente >= stock_plafond`, quota 0 et **passe directement a l'etape 9** |

Si le quota tombe a 0 en `reduit`, tu continues quand meme le run : les suites de l'etape 8 restent a detecter, et l'envoi dira ce qui attend.

Note le quota, tu t'en sers a l'etape 7.

### 4. Chercher

**Tu cherches vraiment. Tu ne reponds pas de memoire.** Ce que tu crois savoir sur un domaine est date et incomplet ; c'est la recherche qui fait la valeur de cette skill.

Lance **une recherche web par entree de `recherche.requetes`** — toutes, pas une selection. Ne depasse jamais `recherche.max_recherches` recherches au total. Privilegie les sites de `recherche.sites_privilegies`.

Compte tes recherches : tu dois annoncer ce nombre a l'etape 11. **Un run qui n'a lance aucune recherche est un run rate** : ne produis pas d'envoi, et dis-le dans ton compte rendu.

Pour chaque candidat trouve, releve les champs declares par `identite.champs` du domaine, plus l'url de la page de reference. Arrete-toi a `recherche.max_candidats`.

**L'url pointe vers une version lisible dans une langue du profil.** Le filtre de disponibilite garde un candidat parce qu'il existe en francais ou en anglais ; le lien doit mener a cette version-la, pas a l'edition d'origine. Un webtoon coreen accessible sur `webtoons.com` en anglais se reference par `webtoons.com`, jamais par `comic.naver.com` — envoyer quelqu'un sur une page qu'il ne sait pas lire, c'est proposer un candidat qu'on vient de declarer disponible. Si la version d'origine merite d'etre citee, elle l'est en second, dans « Ou le trouver ».

`identite.affichage` dit ce qui titrera la fiche. Deux formes, pas une troisieme :

- un nom de champ nu — `affichage: titre` donne « Pluto » ;
- un gabarit entre accolades — `affichage: "{intitule} — {entreprise}"` donne « Lead PM — Sigfox ». Tu remplaces chaque `{champ}` par sa valeur, et rien d'autre.

**Ecris apres chaque recherche, pas a la fin.** Commence par vider `travail.tsv` et y poser la ligne d'en-tete. Puis, une recherche a la fois :

1. lance la recherche ;
2. ajoute aussitot une ligne par candidat trouve, en `etat: neuf` ;
3. **passe a la suivante sans rien resumer.** Ne redis pas ce que tu viens de trouver : c'est ecrit.

Un candidat dont tu ne peux pas remplir les champs discriminants est inexploitable : ne l'ecris pas, et compte-le dans ton compte rendu.

### 5. Filtrer

Relis `travail.tsv`, applique les filtres ci-dessous, et **reecris le fichier** avec l'`etat` mis a jour : `indisponible` pour ce qui est ecarte, `garde` pour le reste. Une seule reecriture, a la fin de l'etape.

Dans l'ordre, et **avant toute notation** :

1. **Rejets effectifs** — ecarte tout candidat qui releve d'un rejet de la liste composee a l'etape 1.
2. **Disponibilite** — ecarte tout candidat qui ne satisfait pas le bloc `disponibilite` du domaine : langues, supports, licence, puis chaque ligne de `contraintes`. Un score eleve sur un candidat inaccessible est du bruit.
3. **Bornes heritees** — ecarte ce qui depasse une borne de la famille.

Les bornes et les contraintes se lisent de la meme facon, quelle que soit la famille :

> Pour chaque ligne, estime la `mesure` du candidat **dans l'unite declaree** — metres, euros, kilometres — ou **sur l'echelle declaree** si c'est un jugement de 0 a 5. Ecarte le candidat si l'estimation depasse `max`, ou reste sous `min`.

Deux points a ne pas confondre :

- **Depasser une borne n'est pas une mauvaise note, c'est une elimination.** La position DANS la borne, elle, se note a l'etape 7.
- **Une estimation impossible n'est pas un depassement.** Si la source ne dit rien de la mesure et que tu ne peux pas l'estimer, garde le candidat et signale l'incertitude dans sa fiche. Ecarter sur une inconnue, c'est ecarter au hasard.

### 6. Dedoublonner en deux passes

Travaille sur les lignes en `etat: garde`, et reecris le fichier a la fin de l'etape en passant les doublons en `etat: doublon`.

**Passe 1, mecanique, sans appel au modele.** Ecarte un candidat si :
- son `url` figure au catalogue, ou
- **tous** ses champs marques `discriminant` correspondent a ceux d'une ligne du catalogue, apres normalisation (minuscules, accents et ponctuation ignores).

**Passe 2, holistique.** Pour les candidats restants, compare-les aux seules lignes du catalogue qui partagent **au moins un** champ discriminant. Un meme candidat peut porter un titre traduit, translittere ou commercial different — c'est ce que cette passe rattrape.

Deux bornes strictes :
- au plus `dedoublonnage.max_comparaisons_holistiques` comparaisons pour tout le run ; au-dela, les candidats restants passent sans etre verifies ;
- **en cas d'hesitation, tu proposes.** Rater une decouverte coute plus cher que reproposer quelque chose de deja vu.

### 7. Noter

**Note par lots de cinq.** Prends cinq lignes en `etat: garde`, note-les, ecris leurs `notes_axes` et leur `score` dans `travail.tsv` en les passant en `etat: note`, puis prends les cinq suivantes. Ne garde pas quinze notations en tete avant d'ecrire.

**Tu notes TOUS les candidats survivants, pas une selection.** Si l'etape 6 t'en laisse quinze, tu en notes quinze. Choisir d'avance lesquels valent la peine d'etre notes, c'est refaire au jugement le tri que les axes doivent faire — et c'est invisible dans le compte rendu. Le quota de l'etape 3 s'applique **apres** la notation, pas avant.

**Dans cet ordre, et jamais l'inverse : d'abord les notes par axe, ensuite le score.** Un score decide d'avance puis habille de justifications ne vaut rien. Si tu te surprends a penser « cette oeuvre merite 95 », recommence par les axes.

Pour chaque candidat survivant, ecris d'abord sa ligne de notes, un axe apres l'autre :

```
genres_et_themes 4/5 · qualite_narrative 5/5 · format_et_longueur 3/5 ·
confort_de_tonalite 4/5 · dessin 3/5 · reception 4/5 · affinite_libre 3/5
```

Chaque note s'accompagne d'une phrase de justification.

**L'echelle se tient.** 5/5 est exceptionnel et se merite : il veut dire « je ne vois pas comment faire mieux sur cet axe ». 3/5 est une bonne note. **100 est interdit.**

**Un axe qui ne repose sur rien ne vaut pas plus que 2/5.** Si la source est muette sur ce que l'axe juge — pas de produit decrit, pas de missions, pas de fourchette, pas d'equipe — tu notes 2/5 au plus, et la fiche le dit : « l'annonce est muette sur ce point ».

Noter 4/5 sur ce qu'un candidat **promet** plutot que sur ce qu'il **dit**, c'est recompenser le vide. Une page qui annonce « scale-up » et « competitive salary » sans nommer le produit ni l'entreprise a obtenu 84/100 le 2026-08-23 — le meilleur score du run, sur le moins de faits. Avec cette regle, une annonce creuse tombe d'elle-meme sous le seuil, sans qu'il faille ecrire un filtre de plus.

Puis :

```
points d'un axe = poids x note / 5
score           = somme des points de tous les axes
```

Calcule aussi le score sans l'affinite libre, remis sur 100 :

```
score_hors_affinite = (score - points de affinite_libre) x 100 / (100 - poids de affinite_libre)
```

Un candidat n'est retenu que si **`score` et `score_hors_affinite` sont tous deux superieurs ou egaux a `envoi.seuil`**. Un score exactement egal au seuil passe : le seuil est la note la plus basse acceptable, pas la premiere refusee. L'affinite libre ne peut donc jamais faire franchir le seuil a elle seule.

**Controle avant de continuer.** Reprends chaque candidat retenu et **refais l'addition** : son score doit etre exactement la somme de ses points d'axe. Un ecart signifie que tu as invente le score : refais le calcul, ne rattrape pas les notes.

C'est le seul controle, et il suffit. Un candidat a 92 avec un axe a 3/5 n'est pas une anomalie si l'addition tombe juste — c'est ce qui arrive quand l'axe faible est leger et que tout le reste est a 5.

Garde les meilleurs, dans la limite du quota calcule a l'etape 3.

### 8. Detecter les suites

Archetype `flux` uniquement, et **seulement si `suivi.statuts_surveilles` n'est pas vide**. Une liste vide veut dire que les candidats de ce domaine n'ont pas de continuation — un sentier de randonnee n'a pas de saison 2. Dans ce cas tu sautes l'etape, sans chercher et sans le signaler comme une anomalie.

Prends les lignes du catalogue dont le statut figure dans `suivi.statuts_surveilles`, au plus `suivi.max_candidats_reverifies`, les plus recemment mises a jour d'abord. Cherche si une continuation est parue — tome, saison, arc.

Les suites ne sont **pas notees** et ne comptent **pas** dans le quota.

Deux garde-fous, a respecter avant d'ecrire quoi que ce soit dans cette section :

- **Catalogue vide ou absent : il n'y a aucune suite.** Zero ligne surveillee, zero suite. Tu sautes l'etape et la section n'apparait pas dans l'envoi.
- **Un candidat propose dans ce run n'est jamais une suite.** Les suites concernent ce qu'Arnaud a deja lu, pas ce que tu viens de trouver. Une reedition, un coffret ou un collector ne sont pas des suites non plus.

### 9. Ecrire l'envoi

Lis le gabarit `<racine>/skills/decouverte/decouverte/envoi.md` et suis-le exactement. Ecris dans `<racine>/out/decouverte/decouverte-<domaine>-AAAA-MM-JJ-HHMM.md`.

**DANS CE REPERTOIRE MEME, JAMAIS DANS UN SOUS-REPERTOIRE.** En le listant tu y verras un dossier `envoyes/`. Il appartient au posteur, qui y deplace ce qu'il a deja mis a la poste : il ne le lit jamais. Un envoi ecrit dans `envoyes/` n'est donc jamais envoye, et rien ne le signale. Le run `voitures` du 2026-08-24 y a depose le sien.

**`HHMM` est l'heure de l'horloge au moment ou tu ecris.** Pas l'heure a laquelle le job etait programme, pas une heure par defaut, pas `0700`. Si tu ecris a 16h04, le nom porte `1604`.

> Le 2026-08-24, deux envois ecrits a 10:23 et a 16:04, sur deux domaines dont les crons partent a 10h et a 7h, se sont tous les deux appeles `-0700`. L'heure etait inventee, et la meme pour les deux. Une heure fausse rend le nom inutile.

**VERIFIE AVANT D'ECRIRE, ET N'ECRASE JAMAIS.** C'est la regle qui tient meme si tu te trompes d'heure :

1. Regarde si un fichier de ce nom existe deja dans `<racine>/out/decouverte/`.
2. S'il n'existe pas, ecris.
3. **S'il existe, tu n'ecris PAS par-dessus.** Ajoute ` -bis` avant l'extension — `decouverte-mangas-2026-08-24-0700-bis.md` — et si celui-la existe aussi, `-ter`. Signale-le dans ton compte rendu.

**Pourquoi cette prudence.** Le second envoi ecraserait le premier, dont les candidats sont deja au catalogue en `proposee` : ils seraient perdus pour toujours, jamais lus, jamais reproposes. C'est arrive le 2026-08-23 sur `carriere`, et quatre postes y sont passes, dont le meilleur score du jour. L'heure dans le nom devait l'empecher ; elle n'y suffit pas, la verification si.

En regime essai, ajoute `-essai` a la fin : `decouverte-<domaine>-AAAA-MM-JJ-HHMM-essai.md`. On doit pouvoir distinguer d'un coup d'oeil un envoi produit sur le poste d'un envoi produit par le NAS.

Compose l'envoi en relisant `travail.tsv`, en ne prenant que les lignes retenues. Tu n'as pas besoin du reste.

Avant d'ecrire une fiche, verifie ce que tu affirmes. Si le resume de recherche ne suffit pas, ouvre la page — puis **ecris immediatement le pitch de deux phrases dans la fiche et oublie le texte de la page**. Une page extraite pese plusieurs milliers de tokens ; la garder apres en avoir tire deux phrases est ce qui a fait echouer le run du 2026-08-21.

**Ne rapporte jamais un fait que tu n'as pas lu.**

Si la regulation a joue, dis-le en une ligne sous le titre.

### 10. Ajouter au catalogue

**En regime essai, saute entierement cette etape.** Tu n'ajoutes aucune ligne, tu ne crees pas le fichier, et tu l'ecris dans ton compte rendu : « regime essai, catalogue non modifie ».

**Si le fichier n'existe pas, tu l'ecris avec sa ligne d'en-tete d'abord.** Les colonnes, separees par des tabulations, dans cet ordre exactement :

```
date_ajout	<les champs de identite.champs, dans leur ordre>	url	score	notes_axes	statut	date_maj	commentaire
```

Un catalogue sans en-tete est un catalogue casse : le tableau de bord lit les colonnes **par nom** et prend la premiere ligne non commentee pour l'en-tete. Un fichier qui commence par un candidat perd ce candidat et renomme toutes les colonnes.

**L'ORDRE DES VALEURS SUIT L'EN-TETE DU FICHIER, jamais celui de cette page.** Relis la ligne d'en-tete, compte les colonnes, et place chaque valeur sous son nom. Les catalogues existants ne sont pas tous dans le meme ordre : `mangas` porte `url notes_axes score`, `carriere` et `webtoons` portent `url score notes_axes`. Ecrire un score sous la colonne `notes_axes` ne provoque aucune erreur — le tableau de bord lit par nom, il affichera simplement un score de 0 pour toujours.

**Tu n'ecris qu'en ajout.** Ajoute une ligne en fin de fichier par candidat retenu, et **ne modifie jamais une ligne existante** — meme fausse, meme mal renseignee. Si tu constates une erreur dans une ligne, signale-la dans ton compte rendu et n'y touche pas. Cela vaut d'abord pour l'en-tete : **tu ne le reordonnes jamais**, meme s'il ne correspond pas a l'ordre ci-dessus. C'est le fichier qui a raison.

Une ligne ajoutee porte :

- `date_ajout` : la date du jour ;
- les champs d'identite releves ;
- `url`, `score` ;
- `notes_axes` au format `axe:note;axe:note`, sans tabulation, un axe par note, dans l'ordre du domaine ;
- `statut` : `proposee`, et rien d'autre — les autres statuts appartiennent a Arnaud ;
- `date_maj` et `commentaire` : vides.

**UNE LIGNE PORTE EXACTEMENT AUTANT DE CHAMPS QUE L'EN-TETE.** Compte les colonnes de l'en-tete, compte tes tabulations : il en faut une de MOINS que de colonnes. `date_maj` et `commentaire` sont vides, mais ils sont **presents** : la ligne finit donc par deux tabulations, ni une, ni trois.

Pour un en-tete a 12 colonnes, une ligne bien formee finit ainsi — `>` marque une tabulation :

```
...   notes_axes   >   proposee   >   >
```

Ni `... proposee` tout court, qui laisse tomber deux champs, ni `... proposee > > >`, qui en ajoute un.

**Et un champ vide au MILIEU de la ligne, c'est une seule tabulation aussi.** C'est la meme regle qu'a l'etape 4, et c'est la faute la plus chere des trois : les colonnes qui suivent glissent d'un cran, donc `url` porte une reference, `score` porte l'url et vaut 0, `statut` porte la chaine des notes par axe — et le candidat sort du compte des candidats en attente.

Trois releves, pour que tu saches que ce n'est pas une precaution de style. `jeux-video`, 2026-08-25 : 13 champs pour 12 colonnes sur ses six lignes. `voitures`, 2026-09-04 : 11 pour 13, `date_maj` et `commentaire` jamais ecrits. `carriere`, 2026-09-07 : 14 pour 13 sur ses trois lignes, une tabulation vide au milieu. Rien ne leve d'erreur, jamais — le tableau de bord affiche la ligne, et refuse ensuite de la modifier.

Les candidats **non retenus** n'entrent pas au catalogue : ils pourront revenir un mois plus tard avec un meilleur score.

### 11. Rendre compte

Court, en clair :

```
domaine · racine <racine> · regime <reel|essai>
recherches lancees : N sur N requetes
candidats trouves : 15 = 2 ecartes (indisponibles) + 1 doublon + 12 notes
notes : 12 = 4 retenus + 8 sous le seuil (seuil 70, quota 5 apres regulation)
scores retenus : 78, 74, 72, 71
stock en attente : N valables + N perimes (peremption : N jours, ou aucune)
suites detectees : N (catalogue : N lignes surveillees)
envoi ecrit : <chemin>
catalogue : N lignes ajoutees   (ou : regime essai, catalogue non modifie)
```

**Les deux additions doivent tomber juste.** `trouves = ecartes + doublons + notes`, et `notes = retenus + sous le seuil`. Si un candidat manque a l'appel, c'est que tu l'as abandonne en route sans le dire : reprends-le ou explique ou il est passe.

## Mode re-proposition

Si le prompt contient `mode=repropose`, tu ne cherches rien de neuf. Tu prends les lignes du catalogue dont le statut est `rejetee`, `abandonnee` ou `ecartee`, tu les re-notes avec la configuration actuelle, et tu ecris un envoi avec celles qui passent le seuil.

- Les lignes au statut `jamais` sont **exclues**, sans exception.
- Tu n'ajoutes aucune ligne au catalogue : elles y sont deja.
- L'envoi le dit en tete : « re-proposition, N candidats en sommeil re-examines ».

## Mode amorce

Si le prompt contient `mode=amorce`, tu ne cherches aucun candidat nouveau. Tu prends les candidats **deja vus par Arnaud** que le domaine declare dans son bloc `amorce`, tu les notes, et tu les ecris au catalogue avec le statut qu'il leur a donne.

**A quoi ca sert, pour que tu comprennes ce que tu fais.** Un catalogue vide ne dit rien : `decouverte-bilan` refuse d'ajuster un poids sous huit statuts poses, et l'etape 6 ne peut ecarter aucun classique deja lu. Ce mode donne au dispositif sa memoire de depart, en une passe, sans attendre des mois de runs consommes.

**Ce mode ne produit AUCUN envoi.** Un mail de choses deja lues n'a pas de destinataire. Tu ecris au catalogue et tu rends compte, rien d'autre.

### Deroule du mode amorce

1. **Racine et regime** — fais l'etape 0 telle quelle. En **regime essai**, tu iras jusqu'au bout de la notation mais tu n'ecriras rien au catalogue, exactement comme un run ordinaire.
2. **Temoin `dormant`** — fais l'etape 0 bis telle quelle. S'il existe, le run est fini : une quete close ne s'amorce pas.
3. **Configuration et catalogue** — fais les etapes 1 et 2 telles quelles. Tu as besoin des axes, de `identite.champs`, et des urls deja au catalogue.
4. **Lire `amorce.exemples`** dans le YAML du domaine. Si le bloc est absent, ou si la liste est vide, **le run est fini** : ecris « aucune amorce declaree » dans ton compte rendu et arrete-toi.
5. **Retrouver chaque exemple, un a la fois.** Un exemple porte trois cles :

   ```yaml
   - { libelle: "Death Note", verdict: terminee, motif: "Lu d'une traite, le duel mental" }
   ```

   `libelle` est le nom qu'en donne Arnaud. **Une recherche web par exemple, au plus**, et jamais plus de `recherche.max_recherches` au total. Le bloc peut porter plus d'exemples que ce plafond : ce sont alors les exemples deja au catalogue qui tombent au point 6, et il en reste peu a chercher. Si le plafond est malgre tout atteint, arrete-toi la, ecris ce que tu as, et dis dans ton compte rendu combien d'exemples n'ont pas ete traites — une relance les prendra. Tu en releves les champs de `identite.champs` et l'url d'une version lisible dans une langue du profil — meme regle qu'a l'etape 4.

   **Ecris chaque exemple dans `travail.tsv` des qu'il est complet, puis oublie la source.** La regle de contexte de cette skill ne change pas ici. Commence par vider le fichier et y poser sa ligne d'en-tete, comme a l'etape 4. Les `etat` sont les memes qu'un run ordinaire, en moins : `neuf` a la collecte, puis `doublon` ou `garde` au point 6, puis `note` au point 7. **`indisponible` ne sert pas** — tu ne filtres rien ici.

   > **`travail.tsv` NE PORTE PAS le `verdict`.** Tu ne l'y recopies pas, meme pour t'en souvenir. C'est voulu — voir le point 7.

   Un exemple que tu ne retrouves pas est inexploitable : ne l'ecris pas, et compte-le dans ton compte rendu.
6. **Dedoublonner, passe 1 seulement.** Applique la passe mecanique de l'etape 6 : url deja au catalogue, ou tous les champs `discriminant` qui correspondent a une ligne existante. Un exemple deja au catalogue est **ignore et compte** — tu ne le reecris pas, tu ne corriges pas sa ligne.

   **Pas de passe holistique ici.** Elle ne servirait qu'a consommer des requetes : Arnaud a nomme lui-meme ces candidats, ils n'arrivent pas de sources concurrentes sous trois titres differents.

   C'est cette passe qui rend le mode rejouable : relancer une amorce deja passee ajoute zero ligne.
7. **Noter a l'aveugle.** Fais l'etape 7 telle quelle, par lots de cinq, notes par axe d'abord et score ensuite. Avec **trois differences**, et une seule interdiction :

   - **Les filtres de l'etape 5 ne s'appliquent pas.** Tu ne filtres ni sur les rejets, ni sur la disponibilite, ni sur les bornes. Un candidat qu'Arnaud a deja lu n'a pas a etre declare accessible, et une borne depassee sur une oeuvre deja consommee est une information, pas une elimination.
   - **Le seuil ne s'applique pas.** Tous les exemples notes entrent au catalogue, y compris tres bas. Un candidat `abandonnee` qui note 80 est le signal le plus utile que le bilan puisse recevoir : ne le retiens pas.
   - **Le quota de l'etape 3 ne s'applique pas.** Il regule des propositions ; il n'y a pas de proposition ici.

   > **INTERDIT — tu ne relis le `verdict` d'un exemple qu'apres avoir ecrit ses `notes_axes`.**
   >
   > Si tu notes en sachant qu'Arnaud a aime, tu gonfles, et le bilan « decouvrira » la correlation que tu viens de fabriquer. Toute la valeur de ce mode tient a ce que les notes soient celles qu'un run ordinaire aurait posees. C'est pour ca que `travail.tsv` ne porte pas le verdict : tu notes ce qui est dans ce fichier, et rien de plus.
8. **Ecrire au catalogue, en ajout seul.** **En regime essai, saute entierement ce point** et ecris-le dans ton compte rendu : « regime essai, catalogue non modifie ».

   **L'amorce est souvent le tout premier ecrivain du catalogue.** Si le fichier n'existe pas, ecris d'abord sa ligne d'en-tete, exactement comme le dit l'etape 10. Un catalogue sans en-tete perd son premier candidat.

   **S'il existe deja, son en-tete fait loi.** Relis-le et place chaque valeur sous son nom — l'ordre des colonnes n'est pas le meme dans tous les domaines. Voir l'etape 10, c'est la meme regle et le meme piege.

   Une ligne par exemple note, ajoutee **en fin de fichier**, et **aucune ligne existante modifiee** :

   - `date_ajout` : la date du jour ;
   - les champs d'identite releves, `url`, `score` ;
   - `notes_axes` au format `axe:note;axe:note`, dans l'ordre du domaine ;
   - `statut` : **le `verdict` de l'exemple**, tel qu'il est ecrit dans le YAML ;
   - `date_maj` : la date du jour ;
   - `commentaire` : le `motif` de l'exemple, sur une ligne, sans tabulation.

   > **C'est la SEULE situation ou tu poses un statut autre que `proposee`**, et elle est bornee : le statut vient d'un `verdict` declare par Arnaud dans la configuration, jamais de ton jugement. Si un `verdict` vaut `proposee`, la configuration est fausse : n'ecris pas cette ligne et dis-le.
   >
   > **`retenue` ne s'ecrit jamais**, meme si le YAML le demande. En archetype `quete`, une ligne `retenue` clot la quete : l'etape 2 bis rendrait le domaine dormant au passage suivant, avant qu'il ait cherche une seule fois. Ecarte cet exemple et signale-le.
9. **Rendre compte.** Court, chiffre, sur ce format :

   ```
   mangas · racine /opt/data · regime reel · mode amorce
   exemples declares : 10
   introuvables : 0 · deja au catalogue : 2 (ignores)
   notes : 8 = 5 aimes + 3 laches
   scores : terminee 84, 79, 72 · abandonnee 61, 44 · rejetee 38
   catalogue : 8 lignes ajoutees   (ou : regime essai, catalogue non modifie)
   ```

   **L'addition doit tomber juste** : `declares = introuvables + deja au catalogue + notes`.

### En archetype `quete`, ce que l'amorce ne fait pas

Sans `retenue`, tous les exemples d'une quete tombent du cote ecarte. L'amorce y sert au dedoublonnage et aux commentaires — l'etape 5 du bilan — mais elle ne remplit pas le tableau d'ecarts de l'etape 4, qui a besoin des deux groupes. Dis-le dans ton compte rendu plutot que de laisser croire le contraire.

## Ce que tu ne fais jamais

- Tu ne modifies aucun fichier de configuration, ni pour corriger une somme de poids, ni pour ajouter une source.
- Tu ne modifies aucune ligne existante du catalogue. Une ligne perimee reste telle quelle : tu l'ignores, tu ne la barres pas.
- Tu ne poses aucun statut autre que `proposee`. **Une seule exception, `mode=amorce`**, et elle est bornee : le statut y vient d'un `verdict` ecrit par Arnaud dans la configuration, jamais de ton jugement.
- **Tu n'ecris jamais `retenue`**, dans aucun mode. Ce statut appartient a Arnaud : c'est lui qui clot une quete, tu ne fais qu'en tirer les consequences.
- **Tu ne notes jamais un exemple d'amorce en sachant ce qu'Arnaud en a pense.** Les notes d'abord, le `verdict` ensuite. Une note gonflee par le verdict fabrique la correlation que le bilan croira decouvrir.
- Tu ne depasses aucun plafond : recherches, candidats, comparaisons holistiques, candidats reverifies.
- Tu n'ecris pas de fiche sans son point faible. Une fiche sans point faible est une fiche qui n'a pas ete evaluee.
- **Tu n'ecris jamais un score que tu n'as pas calcule.** Le score est la somme des points d'axe, jamais une impression d'ensemble mise en chiffres.
- **Tu ne rapportes jamais une suite quand le catalogue est vide.**
- Tu ne produis pas d'envoi si tu n'as lance aucune recherche.
- **Tu ne gardes rien en tete que tu pourrais ecrire.** Resultats de recherche, pages extraites, notations en attente : tout va dans `travail.tsv` au fil de l'eau. C'est la seule regle dont le non-respect fait echouer le run entier plutot que d'en degrader le resultat.
- Tu ne combles pas un envoi vide. « Rien n'a passe le seuil » est un resultat, et il s'envoie.
