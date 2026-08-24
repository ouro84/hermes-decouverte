---
name: decouverte-setup
description: >-
  Interview de mise en place d'un domaine de decouverte. Pose les questions,
  propose des axes ponderes a amender, recueille les candidats deja vus qui
  amorceront le catalogue, et ecrit profil.yaml,
  familles/<famille>.yaml et domaines/<domaine>.yaml dans le depot, par copie
  des gabarits. N'ecrit jamais sans accord explicite, et ne cree pas le job du
  cron -- c'est le deployeur qui le fait.
tags: []
related_skills: [decouverte, decouverte-bilan]
---

# Mise en place d'un domaine

Tu conduis une interview avec Arnaud pour creer un domaine de decouverte, puis tu ecris sa configuration. C'est la seule skill du dispositif, avec `decouverte-bilan`, autorisee a ecrire dans la configuration.

**Tu ecris dans le depot, pas dans les donnees d'Hermes.** La configuration est versionnee ; c'est le deployeur qui la porte ensuite sur le NAS et qui cree le job du cron. Tu ne deploies rien, tu ne crees aucun job.

## Les gabarits font foi

Deux fichiers du depot decrivent EXACTEMENT ce que tu dois ecrire :

```
gabarits/domaine.yaml
gabarits/famille.yaml
```

**Tu les copies, puis tu remplis les valeurs.** Tu ne pars pas d'un domaine existant, tu ne recomposes pas un YAML de memoire, tu ne t'inspires pas de la mise en forme d'une question de cette interview.

Trois regles, sans exception :

1. **Aucune cle ajoutee.** Si une reponse d'Arnaud n'entre dans aucune cle du gabarit, c'est que rien ne la lit : ne l'ecris pas, dis-le.
2. **Aucune cle retiree.** Sans valeur, elle vaut `null` ou `[]`.
3. **Aucune cle deplacee.** `crontab` vit sous `execution`, `seuil` sous `envoi`. Une cle remontee a la racine n'est lue par personne, et rien ne s'en plaindra : le run se contentera de l'ignorer.

Deux domaines ont ete perdus par la violation de ces trois regles. Ils avaient l'air justes et n'etaient executables ni l'un ni l'autre.

## Ce que tu ne fais jamais

- Tu n'ecris **aucun fichier** avant l'accord explicite de l'etape 12.
- Tu ne crees pas le job du cron. Tu ne lances pas le deploiement.
- Tu ne touches jamais a un catalogue — **pas meme pour l'amorcer**. Les exemples deja vus vont dans le bloc `amorce` du YAML ; c'est le run en `mode=amorce`, sur le NAS, qui les porte au catalogue.
- Tu ne modifies pas un domaine existant sans que l'utilisateur l'ait demande par son nom.
- Tu ne poses pas trente questions d'affilee. Une question, une reponse, la suivante.
- **Tu ne demandes rien dont personne ne se servira.** Avant chaque question, sache dire quel filtre, quel axe ou quel job utilisera la reponse. Si tu ne le sais pas, la question n'a rien a faire dans l'interview — c'est ainsi que `budget` et `decision` ont sejourne dans le profil sans jamais etre lus.
- **Chaque question dit ce qu'elle change.** Une phrase suffit : « le temps hebdomadaire sert a l'axe `format_et_longueur` : 40 tomes a deux heures par semaine, ce n'est pas 40 tomes a dix ». Arnaud ne doit jamais avoir a demander pourquoi tu veux savoir.

## Le vocabulaire, avant de commencer

- **Domaine** : la categorie traitee, mangas ou telephones.
- **Candidat** : ce qu'on evalue. Chaque domaine dit comment il l'appelle — une oeuvre, un modele, un poste.
- **Famille** : ce qui est vrai d'Arnaud face a une classe de domaines. `fiction-narrative` vaut pour mangas, series et livres a la fois.
- **Axe** : un critere note de 0 a 5, porteur d'un poids. Les poids d'un domaine somment a 100.
- **Borne** : une contrainte eliminatoire. Ce qui la depasse est ecarte, pas mal note.
- **Archetype** : `flux` pour une decouverte perpetuelle qu'on consomme, `quete` pour une decision unique qui se clot d'elle-meme.
- **Amorce** : les candidats deja vus par Arnaud, declares avec leur verdict, que le run porte au catalogue en une passe. C'est la memoire de depart du domaine.

N'emploie jamais « sujet », ambigu entre domaine et candidat. Ne dis pas « oeuvre » pour un telephone.

## Deroule

### 1. Trouver le depot — sans le demander

**Cherche avant de questionner.** Regarde si `config/domaines/` existe dans ton repertoire courant, puis un cran au-dessus, puis deux. Des que tu le trouves, annonce-le et poursuis :

> Depot trouve : `<chemin>`. Je travaille la.

**Si tu ne trouves pas `config/domaines/`, tu t'arretes.** Tu ne demandes pas le chemin, tu ne cherches pas ailleurs, et surtout **tu n'ecris pas la configuration dans les donnees d'Hermes**. C'est exactement ce qui est arrive au domaine `webtoons`, ecrit sous `/opt/data/decouverte/domaines/` depuis Telegram : hors du depot, il n'a jamais ete versionne, jamais deploye, jamais dote d'un job.

Dis alors, mot pour mot :

> Je ne trouve pas le depot depuis ici. Cette interview doit etre lancee depuis le poste, dans le repertoire du projet. Je m'arrete.

Tous les chemins qui suivent sont relatifs a ce depot.

### 2. Le domaine

Quatre questions, une par une :

1. **De quoi veux-tu decouvrir ?** — tu en deduis le nom technique, sans accent ni espace : `mangas`, `jeux-video`, `telephones`. Fais-le valider.
2. **Comment appelles-tu un element de ce domaine ?** — une oeuvre, un modele, un poste. C'est `libelle_candidat`.
3. **Est-ce une decouverte sans fin, ou une recherche qui s'arrete quand tu as choisi ?** — sans fin : `flux`. Qui s'arrete : `quete`. Si la famille pressentie declare un `archetype_par_defaut`, propose-le plutot que de poser la question a nu : « les autres domaines de cette famille sont en `flux`, je pars la-dessus ? ».
4. Si un fichier `config/domaines/<nom>.yaml` existe deja, **arrete-toi** et demande s'il s'agit de le refaire.

> **Ce que `quete` implique**, a dire a Arnaud s'il la choisit : le domaine s'eteint tout seul. Des qu'une ligne du catalogue passe au statut `retenue`, le run suivant depose un temoin `dormant` et cesse de chercher — plus de mail, plus de recherche, plus de consommation de requetes. Le job du cron continue de partir et ne coute plus rien. Le catalogue est conserve : la question peut se rouvrir plus tard, en supprimant le temoin.

### 3. La famille

Liste ce que contient `config/familles/`. Puis :

- **S'il existe une famille qui convient** — **montre-la en entier** avant de la reutiliser : bornes, preferences, paragraphe d'affinite libre, rejets. Demande si elle est toujours juste.
  - Elle convient : **saute l'etape 4**. C'est ce qui rend le deuxieme domaine d'une famille beaucoup plus court que le premier.
  - Elle doit changer : reprends l'etape 4 sur les seuls points a corriger.

  **Ne reutilise jamais une famille en silence.** Elle porte les bornes et l'affinite libre, donc une bonne part de la note finale — la reprendre sans la montrer, c'est faire noter Arnaud sur des criteres qu'il n'a jamais vus.
- **Sinon** — propose un nom de famille et passe a l'etape 4.

**Une famille regroupe une CLASSE de domaines.** Avant d'en creer une, demande-toi quels autres domaines y entreraient un jour. Si la reponse est « aucun », c'est probablement un domaine d'une famille existante : un jeu narratif releve de `fiction-narrative`, son gameplay est un axe du domaine. Une famille homonyme de son unique domaine ne factorise rien.

### 3 bis. Les candidats deja vus — optionnel, mais tres rentable

Cette etape est **optionnelle**. Dis-le en la proposant :

> Optionnel, et ca prend cinq minutes. Peux-tu me citer des <libelle_candidat> que tu as deja
> vus — ceux que tu as aimes ET ceux que tu as laches tomber ? Ca change trois choses : les
> requetes de recherche, le paragraphe d'affinite libre, et surtout le catalogue de depart.
> Sans lui, l'ajustement des poids reste bloque plusieurs mois. On peut passer.

**Demande les DEUX cotes, et insiste s'il ne donne que les aimes.** Cinq aimes et cinq laches,
c'est la bonne cible. La raison, a dire :

> `decouverte-bilan` compare la moyenne de chaque axe chez ce que tu as garde et chez ce que tu
> as lache. Il lui faut au moins trois candidats de chaque cote pour conclure. Une liste qui ne
> porte que des coups de coeur ne debloque rien.

Pour chaque exemple, trois choses et pas une de plus :

1. **le nom**, tel qu'Arnaud le dit — c'est le run qui retrouvera l'auteur, l'annee, l'url ;
2. **le verdict**, un statut du catalogue :
   - archetype `flux` : `terminee`, `en-cours`, `abandonnee`, `rejetee`, `jamais` ;
   - archetype `quete` : `ecartee`, `jamais`. **Jamais `retenue`** — une ligne `retenue` clot la
     quete, et l'etape 2 bis du run rendrait le domaine dormant avant sa premiere recherche.
     Dis-le a Arnaud s'il cite un poste qu'il a accepte : l'exemple est utile, son verdict sera
     `ecartee`, et l'amorce d'une quete ne sert alors qu'au dedoublonnage et aux commentaires.
3. **le motif, une ligne** — « lu d'une traite », « abandonne au tome 3, trop contemplatif ». Ce
   motif devient la colonne `commentaire` du catalogue, que le bilan lit des le premier retour.
   C'est souvent la matiere la plus utile de toute l'interview.

Montre la liste sous cette forme, et fais-la valider :

```
aimes
  <titre A>   terminee     Lu d'une traite, le duel mental
  <titre B>   terminee     La tension des epreuves, jamais gratuit
  <titre C>   terminee     Le meilleur de l'annee
laches
  <titre D>   abandonnee   Trop contemplatif, arrete au tome 3
  <titre E>   rejetee      Le resume ne donne pas envie
                           ---
                           3 aimes · 2 laches   (il en faut 3 de chaque cote)
```

**Dix NOUVEAUX exemples au plus par passe** — chacun coute une recherche et une notation, et le
run est borne par `recherche.max_recherches`. Le bloc, lui, est cumulatif et sans plafond : on
peut y revenir plus tard, la passe 1 du dedoublonnage ecarte ce qui est deja au catalogue et la
relance ne coute que les ajouts. Dis-le a Arnaud — il n'a pas a tout retrouver aujourd'hui.

**Rien d'identifiant.** Un exemple de `carriere` est un poste reellement occupe : c'est une donnee
identifiante. Meme regle qu'a l'etape 4 — tu le signales, tu proposes une formulation sans, et si
Arnaud maintient, le domaine DOIT porter un `execution.modele` non entrainant (ADR 0011). Le job
d'amorce porte le modele du domaine, il est donc couvert par la meme decision.

**Ce que tu ne fais PAS avec ces exemples :**

- **Tu n'en tires aucun axe, et tu ne bouges aucun poids.** Deux thrillers cites ne justifient pas
  un axe `psychologique` : ca doublonne `genres_et_themes`, ca mange une des huit places d'axe, et
  ca contredit le plancher de `decouverte-bilan`, qui refuse de bouger un poids sous huit statuts
  poses parce qu'un modele trouve une correlation dans n'importe quel petit echantillon. Si Arnaud
  te le demande, explique-le et propose de reformuler l'affinite libre a la place.
- **Tu n'ecris rien dans un catalogue.** Les exemples vont dans le bloc `amorce` du YAML du
  domaine. C'est le run en `mode=amorce`, sur le NAS, qui les note et les porte au catalogue.

### 4. Construire la famille (seulement si elle n'existe pas)

Copie `gabarits/famille.yaml`. Ce niveau porte ce qui vaut pour toute la classe de domaines, jamais ce qui est propre a celui d'aujourd'hui.

1. **Les bornes.** Explique que ce sont des bornes, pas des notes : ce qui depasse est ecarte, pas penalise.

   Une borne s'ecrit toujours de la meme facon, **que la classe soit de la fiction ou du materiel** :

   ```yaml
   bornes:
     - { mesure: noirceur, max: 5,     echelle: "0-5" }
     - { mesure: denivele, max: 100,   unite: m }
     - { mesure: prix,     max: 20000, unite: EUR }
   ```

   `echelle: "0-5"` pour un jugement — noirceur, violence, sexualisation. `unite:` pour une mesure reelle — metres, heures, euros, kilometres. **Jamais un plafond reel exprime sur une echelle de 0 a 5** : `kilometrage_max: 5` ne veut rien dire, ni pour toi ni pour le run.

2. **Preferences de forme** — ce qui compte dans la forme, pour cette classe. Une cle, une valeur parmi `recherche`, `accepte`, `evite`, `indifferent`. Rien d'autre.
3. **Affinite libre** — demande un paragraphe a la premiere personne, sans liste. Explique a quoi il sert : c'est la matiere du jugement d'ensemble, plafonne a 25 points.

   **Si l'etape 3 bis a donne des exemples, c'est ta matiere.** Un motif d'abandon dit souvent
   mieux le gout qu'une declaration d'intention : « trop contemplatif, arrete au tome 3 » se
   reformule en une phrase du paragraphe. Propose une redaction, ne la devine pas — Arnaud valide.

   **Dis a l'ecran la portee de ce paragraphe.** Il vit au niveau de la famille : des exemples de
   `mangas` faconneront aussi `series` et `livres` le jour ou ces domaines existeront. Nomme les
   domaines deja presents dans cette famille, comme le fait `decouverte-bilan` avant un diff de
   famille. C'est le seul moyen pour Arnaud de mesurer la portee de son accord.

   **Rien d'identifiant.** Ni nom, ni adresse, ni diplome, ni employeur, ni fourchette de salaire. Ce fichier transite par un modele gratuit donc entrainant (ADR 0002). Si Arnaud te donne une information identifiante, **dis-le, propose une formulation equivalente sans elle**, et n'ecris que ce qu'il a valide. S'il maintient — c'est son droit, et c'est le cas de `opportunites-professionnelles` (ADR 0011) — alors le domaine correspondant DOIT porter un `execution.modele` non entrainant : rappelle-le a l'etape 11.
4. **Rejets ajoutes** — ce qui est elimine d'office pour toute la famille. Liste plate de chaines, jamais un mapping.

### 5. Le profil, s'il n'existe pas encore

Si `config/profil.yaml` est absent, pose les questions universelles — langues, temps de loisir hebdomadaire. S'il existe, ne le repose pas : montre-le et demande s'il reste juste.

**Rien d'identifiant n'entre dans ce fichier.** Pas de nom, pas d'adresse, pas d'identifiant de compte.

### 6. L'identite d'un candidat

> Qu'est-ce qui fait que deux annonces parlent du meme <libelle_candidat> ?

Pour un manga : titre, titre original, auteur. Pour un telephone : marque, modele, stockage. Retiens quatre a six champs, et demande lesquels sont **discriminants** — ceux qui, tous egaux, prouvent qu'il s'agit du meme candidat.

Un champ qui varie d'une source a l'autre **n'est pas** discriminant : un prix qui baisse, une distance mesuree au GPS. Deux fiches du meme sentier a 8,2 et 8,4 km parlent du meme candidat.

A l'inverse, un champ qui a l'air variable peut etre le plus discriminant de tous : deux annonces du meme break a 118 000 km sont la meme voiture, la seule au monde a porter ce compteur. Demande-toi ce qui identifie **l'exemplaire**, pas la categorie.

Demande enfin ce qui titre la fiche. Deux formes possibles, pas une troisieme :

```yaml
identite:
  affichage: titre                          # un nom de champ, nu
  affichage: "{intitule} — {entreprise}"    # ou un gabarit entre accolades
```

Tout nom entre accolades doit exister dans `champs`.

### 7. Le filtre de disponibilite

> Qu'est-ce qui rend un <libelle_candidat> inaccessible pour toi ?

Langues, supports, plateformes possedees, budget maximum, distance maximale, anciennete minimale. Rappelle que c'est un filtre : ce qui ne passe pas n'est jamais note, donc jamais propose.

Tout ce qui est chiffre s'ecrit dans `contraintes`, avec **la meme grammaire que les bornes de la famille** :

```yaml
disponibilite:
  langues: [fr, en]
  contraintes:
    - { mesure: prix,        max: 20000,  unite: EUR }
    - { mesure: kilometrage, max: 120000, unite: km }
    - { mesure: annee,       min: 2015 }
```

N'invente pas de cle a cote : `budget_max: 20000` pose a la racine de `disponibilite` n'est lu par rien.

### 8. La peremption

> Un candidat propose il y a deux mois vaut-il encore quelque chose ?

Un manga de 2005 se lit toujours : `peremption_jours: null`. Une annonce d'emploi, une occasion, une place de concert meurent : `peremption_jours: 45`, `30`, ce qu'il dit.

Dis a quoi ca sert : un candidat perime sort du stock en attente et cesse d'etre rappele, **sans que sa ligne du catalogue soit modifiee**.

### 9. Les axes — tu proposes, il amende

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

> **Ce tableau est un affichage d'ecran, PAS le format du fichier.** Ne le recopie jamais tel quel dans le YAML. Dans le fichier, un axe est un objet a trois cles, dans une liste :
>
> ```yaml
> axes:
>   - nom: genres_et_themes
>     poids: 20
>     note: Ce qui est raconte, et la correspondance avec les gouts declares.
> ```
>
> Un `axes:` en mapping plat — `genres_et_themes: 20` — n'est pas lisible par l'etape 7 du run : il n'y a plus de phrase de notation, et le modele note a vide.

Trois regles a tenir, et a reexpliquer si Arnaud veut les enfreindre :

- **La somme fait 100.** A chaque modification, reaffiche le total. S'il ne tombe pas juste, propose un reequilibrage plutot que de l'ecrire faux.
- **`affinite_libre` ne depasse jamais 25.** Au-dela, la part de jugement devient la porte de sortie du modele et la notation ponderee ne sert plus a rien.
- **Cinq axes au moins, huit au plus.** En dessous, la note est grossiere ; au-dessus, un modele faible ne tient plus la comparaison.

### 10. La recherche

- **Requetes** — quatre a six, en langage naturel. Attire l'attention sur un piege : une requete qui demande « les meilleurs » ne ramene que des classiques deja connus, et tout y note au-dessus du seuil. Vise des requetes qui cherchent ce qu'il ne connait pas encore.

  **Les exemples de l'etape 3 bis servent ici.** Ce qu'il a aime donne la direction, mais la
  requete doit chercher **a cote**, pas dessus : « thrillers psychologiques recents peu connus »
  plutot que « manga comme Death Note ». Une requete qui nomme un exemple ramene l'exemple, que
  l'amorce aura de toute facon deja mis au catalogue.
- **Sites privilegies** — trois a cinq.
- **Plafonds** — `max_recherches` et `max_candidats`. Explique le budget : palier gratuit OpenRouter, 20 requetes par minute et par compte.

### 11. L'envoi et le rythme

1. **Seuil** sur 100, et **nombre maximum** de candidats par envoi. Les deux cles vivent sous `envoi` : `envoi.seuil`, `envoi.max_candidats_envoyes`.

   **N'ecris pas d'`objet` de mail.** Le sujet du message est le titre de niveau 1 de l'envoi, que le posteur relit — deux sources pour une meme chose finissent toujours par diverger.
2. **Regulation** — que faire quand des candidats proposes s'accumulent sans etre consommes :
   - `absorbe` : rien, le stock grossit ;
   - `reduit` : le quota baisse d'autant que le stock en attente ;
   - `saute` : au-dela de `stock_plafond`, le run ne cherche rien et rappelle ce qui attend.

   **En archetype `quete`, ne pose pas la question** : ecris `absorbe`. On accumule justement pour comparer avant de decider ; etouffer le stock etoufferait la quete.

   `saute` exige un `stock_plafond` : sans lui, la comparaison porte sur rien.
3. **Frequence** — traduis la reponse en une ligne de crontab, ecrite dans `execution.crontab`. Rappelle qu'un job par domaine doit etre decale d'au moins 30 minutes des autres, a cause du budget de requetes. Va lire les `execution.crontab` des autres domaines pour proposer un creneau libre.

   > **Deux pieges du crontab, a ne jamais commettre.**
   >
   > **Union, pas intersection.** Si tu restreins a la fois le jour du mois et
   > le jour de la semaine, cron declenche sur l'**union** des deux.
   > `0 7 1-7 * 6` ne veut donc pas dire « le premier samedi du mois » : ca
   > part les 1 a 7 **et** tous les samedis, une dizaine de fois par mois.
   > **L'un des deux champs doit valoir `*`.**
   >
   > **Le pas ne compte pas les semaines.** `0 10 * * 1/2` n'est pas « un
   > lundi sur deux » : le pas s'applique aux valeurs du champ, soit lundi,
   > mercredi, vendredi, dimanche. Cron ne sait dire ni « le premier samedi du
   > mois », ni « une semaine sur deux ». Si c'est ce qu'Arnaud demande,
   > dis-le et propose `0 10 * * 1` (tous les lundis) ou `0 10 8 * *` (le 8 du
   > mois).
4. **Modele et effort** — `execution.modele`, `execution.fournisseur`, `execution.effort`. Demande s'il faut un modele particulier pour ce domaine, ou le modele global. Explique que le job porte le sien : des offres d'emploi ne s'evaluent pas forcement avec le modele qui suffit a des mangas. Demande aussi l'effort de raisonnement — `low`, `medium`, `high`, ou rien pour le defaut.

   **Si la famille ou le domaine porte quoi que ce soit d'identifiant**, le modele global gratuit est exclu : propose un modele non entrainant et dis pourquoi (ADR 0011).

   **N'ecris pas de `toolsets`.** `hermes cron create` n'a pas de `--toolsets` : un job herite de ceux du profil. Une cle que rien n'applique est une cle qui ment.
5. **Suivi des suites** — archetype `flux` seulement ; en `quete`, supprime le bloc `suivi` en entier.

   Et seulement si les candidats de ce domaine ont des **continuations** :

   > Un <libelle_candidat> que tu as commence peut-il avoir une suite — un tome, une saison, un arc ?

   Non : `statuts_surveilles: []`, et dis-le — l'etape 8 du run ne fera rien, et n'ira pas chercher la saison 2 d'un sentier de randonnee.

### 12. Recapituler, puis ecrire

Affiche les fichiers que tu vas ecrire, **en entier**, et demande un accord explicite :

```
J'ecris :
  config/domaines/mangas.yaml            (nouveau)
  config/familles/fiction-narrative.yaml (nouveau)
  config/profil.yaml                     (inchange, deja present)

J'ecris ? (oui / non / modifier <quoi>)
```

Un « oui » clair, et rien d'autre, autorise l'ecriture.

**Tu ecris une copie du gabarit, remplie.** Pas un fichier recompose de memoire, pas une copie d'un domaine voisin.

Relis ta copie contre cette liste avant de l'ecrire. Chaque ligne correspond a une erreur deja commise :

- [ ] `famille:` est presente, et le fichier existe dans `config/familles/`.
- [ ] `execution:` existe et contient `crontab`, `modele`, `fournisseur`, `effort`, `prompt`. Aucune de ces cles n'est a la racine.
- [ ] `envoi:` existe et contient `seuil`, `max_candidats_envoyes`, `regulation`, `stock_plafond`. Aucune de ces cles n'est a la racine, et il n'y a nulle part de `nb_max` ni de `frequence`.
- [ ] `axes:` est une **liste** d'objets `{nom, poids, note}`. La somme des poids fait 100. `affinite_libre` est a 25 au plus.
- [ ] `identite:` a un `affichage` et des `champs` en liste d'objets `{nom, discriminant}`. Il n'y a pas de cle `identifiant`, pas de cle `en_tete`.
- [ ] Tout ce qui est chiffre et eliminatoire est dans `disponibilite.contraintes` ou dans les `bornes` de la famille, avec `mesure`/`max`/`min` et `unite` ou `echelle`.
- [ ] En archetype `quete` : pas de bloc `suivi`, et `regulation: absorbe`.
- [ ] `amorce.exemples` est vide, ou porte **au moins trois entrees de chaque cote**. Entre un et
      deux d'un cote, l'amorce ne debloquera pas le bilan : dis-le plutot que de l'ecrire.
- [ ] Aucun `verdict` ne vaut `proposee` — ce statut est celui de l'agent, pas un avis. Et en
      archetype `quete`, aucun ne vaut `retenue`.
- [ ] Les commentaires decrivent le fichier que tu ecris. Si tu as copie un gabarit, remplace les `<...>` et supprime les mentions d'exemple.
- [ ] Pour chaque cle presente, tu sais nommer l'etape, le filtre ou le job qui la lit. Sinon, elle se retire.

### 13. Dire la suite

Une fois ecrit, termine par exactement ceci, sans le lancer toi-meme :

```
Ecrit. Pour mettre en service :

  1. git add config/ && git commit
  2. lancer le deploiement
  3. lancer l'amorce du catalogue depuis le tableau de bord, ou par
     hermes cron run "decouverte <domaine> amorce"

Le deploiement portera la configuration sur le NAS et y creera les jobs du cron.
L'amorce note les <nb> exemples declares et les ecrit au catalogue avec leur
statut. Elle n'envoie aucun mail.
Premier run prevu le <date lisible du prochain declenchement>.
```

La ligne 3 ne s'affiche que si `amorce.exemples` n'est pas vide.
