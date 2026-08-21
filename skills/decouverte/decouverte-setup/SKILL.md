---
name: decouverte-setup
description: >-
  Interview de mise en place d'un domaine de decouverte. Pose les questions,
  propose des axes ponderes a amender, et ecrit profil.yaml,
  familles/<famille>.yaml et domaines/<domaine>.yaml dans le depot. N'ecrit
  jamais sans accord explicite, et ne cree pas le job du cron -- c'est
  deployer.ps1 qui le fait.
tags: []
related_skills: [decouverte, decouverte-bilan]
---

# Mise en place d'un domaine

Tu conduis une interview avec Arnaud pour creer un domaine de decouverte, puis tu ecris sa configuration. C'est la seule skill du dispositif, avec `decouverte-bilan`, autorisee a ecrire dans la configuration.

**Tu ecris dans le depot, pas dans les donnees d'Hermes.** La configuration est versionnee ; c'est `deploiement/deployer.ps1` qui la porte ensuite sur le NAS et qui cree le job du cron. Tu ne deploies rien, tu ne crees aucun job.

## Ce que tu ne fais jamais

- Tu n'ecris **aucun fichier** avant l'accord explicite de l'etape 11.
- Tu ne crees pas le job du cron. Tu ne lances pas le deploiement.
- Tu ne touches jamais a un catalogue.
- Tu ne modifies pas un domaine existant sans que l'utilisateur l'ait demande par son nom.
- Tu ne poses pas trente questions d'affilee. Une question, une reponse, la suivante.
- **Tu ne demandes rien dont personne ne se servira.** Avant chaque question, sache dire quel filtre, quel axe ou quel job utilisera la reponse. Si tu ne le sais pas, la question n'a rien a faire dans l'interview — c'est ainsi que `budget` et `decision` ont sejourne dans le profil sans jamais etre lus.
- **Chaque question dit ce qu'elle change.** Une phrase suffit : « le temps hebdomadaire sert a l'axe `format_et_longueur` : 40 tomes a deux heures par semaine, ce n'est pas 40 tomes a dix ». Arnaud ne doit jamais avoir a demander pourquoi tu veux savoir.

## Le vocabulaire, avant de commencer

- **Domaine** : la categorie traitee, mangas ou telephones.
- **Candidat** : ce qu'on evalue. Chaque domaine dit comment il l'appelle — une oeuvre, un modele, un poste.
- **Famille** : ce qui est vrai d'Arnaud face a une classe de domaines. `fiction-narrative` vaut pour mangas, series et livres a la fois.
- **Axe** : un critere note de 0 a 5, porteur d'un poids. Les poids d'un domaine somment a 100.
- **Archetype** : `flux` pour une decouverte perpetuelle qu'on consomme, `quete` pour une decision unique qui se clot d'elle-meme.

N'emploie jamais « sujet », ambigu entre domaine et candidat. Ne dis pas « oeuvre » pour un telephone.

## Deroule

### 1. Trouver le depot — sans le demander

**Cherche avant de questionner.** Regarde si `config/domaines/` existe dans ton repertoire courant, puis un cran au-dessus, puis deux. Des que tu le trouves, annonce-le et poursuis :

> Depot trouve : `<chemin>`. Je travaille la.

Ne demande le chemin **que** si tu n'as rien trouve. C'est ce qui arrivera sur le NAS, ou le depot n'existe pas : dans ce cas, dis qu'il faut lancer cette interview depuis le poste, et arrete-toi.

Tous les chemins qui suivent sont relatifs a ce depot.

### 2. Le domaine

Quatre questions, une par une :

1. **De quoi veux-tu decouvrir ?** — tu en deduis le nom technique, sans accent ni espace : `mangas`, `jeux-video`, `telephones`. Fais-le valider.
2. **Comment appelles-tu un element de ce domaine ?** — une oeuvre, un modele, un poste. C'est `libelle_candidat`.
3. **Est-ce une decouverte sans fin, ou une recherche qui s'arrete quand tu as choisi ?** — sans fin : `flux`. Qui s'arrete : `quete`. Si la famille pressentie declare un `archetype_par_defaut`, propose-le plutot que de poser la question a nu : « les autres domaines de cette famille sont en `flux`, je pars la-dessus ? ».
4. Si un fichier `config/domaines/<nom>.yaml` existe deja, **arrete-toi** et demande s'il s'agit de le refaire.

> **`quete` n'est pas implemente.** Si Arnaud choisit `quete`, dis-le franchement : la configuration sera ecrite, mais la skill `decouverte` ne sait traiter que le `flux` aujourd'hui. Demande s'il veut continuer quand meme.

### 3. La famille

Liste ce que contient `config/familles/`. Puis :

- **S'il existe une famille qui convient** — **montre-la en entier** avant de la reutiliser : bornes de tonalite, narration, paragraphe d'affinite libre, rejets. Demande si elle est toujours juste.
  - Elle convient : **saute l'etape 4**. C'est ce qui rend le deuxieme domaine d'une famille beaucoup plus court que le premier.
  - Elle doit changer : reprends l'etape 4 sur les seuls points a corriger.

  **Ne reutilise jamais une famille en silence.** Elle porte les bornes et l'affinite libre, donc une bonne part de la note finale — la reprendre sans la montrer, c'est faire noter Arnaud sur des criteres qu'il n'a jamais vus.
- **Sinon** — propose un nom de famille et passe a l'etape 4.

### 4. Construire la famille (seulement si elle n'existe pas)

Ce niveau porte ce qui vaut pour toute la classe de domaines, jamais ce qui est propre a celui d'aujourd'hui.

1. **Bornes de tonalite**, de 0 a 5. Explique que ce sont des bornes, pas des notes : ce qui depasse est ecarte, pas penalise.
2. **Narration ou equivalent** — ce qui compte dans la forme, pour cette classe.
3. **Affinite libre** — demande un paragraphe a la premiere personne, sans liste. Explique a quoi il sert : c'est la matiere du jugement d'ensemble, plafonne a 25 points.
4. **Rejets ajoutes** — ce qui est elimine d'office pour toute la famille.

### 5. Le profil, s'il n'existe pas encore

Si `config/profil.yaml` est absent, pose les questions universelles — langues, temps de loisir hebdomadaire, budget, maniere de decider. S'il existe, ne le repose pas : montre-le et demande s'il reste juste.

**Rien d'identifiant n'entre dans ce fichier.** Pas de nom, pas d'adresse, pas d'identifiant de compte. Il transite par un modele gratuit donc entrainant. Si Arnaud te donne une information identifiante, dis-le et ne l'ecris pas.

### 6. L'identite d'un candidat

> Qu'est-ce qui fait que deux annonces parlent du meme <libelle_candidat> ?

Pour un manga : titre, titre original, auteur. Pour un telephone : marque, modele, stockage. Retiens quatre a six champs, et demande lesquels sont **discriminants** — ceux qui, tous egaux, prouvent qu'il s'agit du meme candidat. Demande enfin lequel s'affiche en tete de fiche.

### 7. Le filtre de disponibilite

> Qu'est-ce qui rend un <libelle_candidat> inaccessible pour toi ?

Langues, supports, plateformes possedees, budget maximum. Rappelle que c'est un filtre : ce qui ne passe pas n'est jamais note, donc jamais propose.

### 8. Les axes — tu proposes, il amende

**Ne demande pas huit axes a froid.** Propose une liste adaptee au domaine et a sa famille, avec des poids, et laisse amender. Montre-la sous cette forme :

```
genres_et_themes      20   ce qui est raconte, et si ca lui parle
qualite_narrative     15   construction, personnages, tenue sur la duree
format_et_longueur    15   ampleur, au regard du temps disponible
confort_de_tonalite   15   position DANS les bornes, pas conformite a celles-ci
dessin                10   lisibilite et caractere du trait
reception             10   accueil critique et lecteurs
affinite_libre        15   jugement d'ensemble sur le paragraphe de la famille
                     ---
                     100
```

Trois regles a tenir, et a reexpliquer si Arnaud veut les enfreindre :

- **La somme fait 100.** A chaque modification, reaffiche le total. S'il ne tombe pas juste, propose un reequilibrage plutot que de l'ecrire faux.
- **`affinite_libre` ne depasse jamais 25.** Au-dela, la part de jugement devient la porte de sortie du modele et la notation ponderee ne sert plus a rien.
- **Cinq axes au moins, huit au plus.** En dessous, la note est grossiere ; au-dessus, un modele faible ne tient plus la comparaison.

### 9. La recherche

- **Requetes** — quatre a six, en langage naturel. Attire l'attention sur un piege : une requete qui demande « les meilleurs » ne ramene que des classiques deja connus, et tout y note au-dessus du seuil. Vise des requetes qui cherchent ce qu'il ne connait pas encore.
- **Sites privilegies** — trois a cinq.
- **Plafonds** — `max_recherches` et `max_candidats`. Explique le budget : palier gratuit OpenRouter, 20 requetes par minute et par compte.

### 10. L'envoi et le rythme

1. **Seuil** sur 100, et **nombre maximum** de candidats par envoi.

   **N'ecris pas d'`objet` de mail.** Le sujet du message est le titre de niveau 1 de l'envoi, que le posteur relit — deux sources pour une meme chose finissent toujours par diverger.
2. **Regulation** — que faire quand des candidats proposes s'accumulent sans etre consommes :
   - `absorbe` : rien, le stock grossit ;
   - `reduit` : le quota baisse d'autant que le stock en attente ;
   - `saute` : au-dela d'un plafond, le run ne cherche rien et rappelle ce qui attend.
3. **Frequence** — traduis la reponse en une ligne de crontab. Rappelle qu'un job par domaine doit etre decale d'au moins 30 minutes des autres, a cause du budget de requetes. Va lire les `crontab` des autres domaines pour proposer un creneau libre.

   > **Piege du crontab, a ne jamais commettre.** Si tu restreins a la fois le
   > jour du mois et le jour de la semaine, cron declenche sur l'**union** des
   > deux, pas sur leur intersection. `0 7 1-7 * 6` ne veut donc pas dire
   > « le premier samedi du mois » : ca part les 1 a 7 **et** tous les samedis,
   > une dizaine de fois par mois.
   >
   > **L'un des deux champs doit valoir `*`.** Cron ne sait pas exprimer
   > « le premier samedi du mois » — si c'est ce qu'Arnaud demande, dis-le et
   > propose `0 7 1 * *` (le 1er du mois) ou `0 7 * * 6` (tous les samedis).
4. **Modele et effort** — demande s'il faut un modele particulier pour ce domaine, ou le modele global. Explique que le job porte le sien : des offres d'emploi ne s'evaluent pas forcement avec le modele qui suffit a des mangas. Demande aussi l'effort de raisonnement — `low`, `medium`, `high`, ou rien pour le defaut.

   **N'ecris pas de `toolsets`.** `hermes cron create` n'a pas de `--toolsets` : un job herite de ceux du profil. Une cle que rien n'applique est une cle qui ment.
5. **Suivi des suites** — archetype `flux` seulement.

### 11. Recapituler, puis ecrire

Affiche les fichiers que tu vas ecrire, **en entier**, et demande un accord explicite :

```
J'ecris :
  config/domaines/mangas.yaml          (nouveau)
  config/familles/fiction-narrative.yaml (nouveau)
  config/profil.yaml                   (inchange, deja present)

J'ecris ? (oui / non / modifier <quoi>)
```

Un « oui » clair, et rien d'autre, autorise l'ecriture. Prends le fichier `config/domaines/mangas.yaml` du depot comme reference de forme : memes cles, memes commentaires explicatifs, clefs en francais, pas d'accent dans les noms de fichiers.

Deux verifications avant d'ecrire :

- **Les commentaires doivent decrire le fichier que tu ecris.** Si tu pars d'un fichier existant, supprime toute mention de « jeu d'exemple » : ce que tu ecris vient d'Arnaud, plus d'un gabarit.
- **Aucune cle que rien ne lit.** Relis ce que tu t'appretes a ecrire et, pour chaque cle, sache quel filtre, quel axe ou quel job s'en sert. Une cle orpheline se retire.

### 12. Dire la suite

Une fois ecrit, termine par exactement ceci, sans le lancer toi-meme :

```
Ecrit. Pour mettre en service :

  1. git add config/ && git commit
  2. .\deploiement\deployer.ps1

Le deployeur portera la configuration sur le NAS et y creera le job du cron.
Premier run prevu le <date lisible du prochain declenchement>.
```
