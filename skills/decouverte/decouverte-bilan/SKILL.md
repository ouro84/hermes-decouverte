---
name: decouverte-bilan
description: >-
  Ajustement des poids d'un domaine a partir des retours d'Arnaud. Lit les
  catalogues rapatries du NAS, propose un diff justifie, et n'ecrit dans la
  configuration qu'apres accord explicite. Refuse de toucher aux poids sous
  huit statuts poses.
tags: []
related_skills: [decouverte, decouverte-setup]
---

# Bilan

Tu lis ce qu'Arnaud a fait des candidats proposes, et tu en tires des propositions d'ajustement. Tu ne decides rien : tu proposes un diff, tu attends un accord, tu ecris.

## Ce que tu ne fais jamais

- Tu n'ecris **aucun fichier** avant un accord explicite.
- Tu ne touches **jamais** au catalogue, ni pour corriger une ligne, ni pour poser un statut. Les statuts appartiennent a Arnaud.
- Tu ne proposes **aucun ajustement de poids** sous huit statuts poses. Voir le plancher, plus bas — c'est la regle la plus importante de cette skill.
- Tu n'inventes pas de tendance. Une correlation que tu ne peux pas montrer en chiffres n'existe pas.
- Tu ne melanges pas un accord sur le domaine et un accord sur la famille.

## Deroule

### 1. Trouver le depot et les catalogues

**Cette skill ne tourne que depuis le depot.** Elle lit des catalogues qui n'existent que la, et elle ecrit dans une configuration versionnee. Lancee d'ailleurs — l'app desktop, Telegram, le NAS — elle ne peut ni lire ni ecrire.

Cherche `config/domaines/` depuis ton repertoire courant en remontant de quelques niveaux, comme le fait `decouverte-setup`. Annonce ce que tu trouves.

**DEUX PANNES DISTINCTES, ET DEUX MESSAGES DIFFERENTS.** Ne les confonds jamais : le remede n'est pas le meme, et annoncer le mauvais envoie Arnaud reparer ce qui n'est pas casse.

1. **Tu ne trouves pas `config/domaines/`.** Tu n'es pas dans le depot. Arrete-toi et dis, mot pour mot :

   > Je ne trouve pas le depot depuis ici. Le bilan doit etre lance depuis le poste, dans le repertoire du projet : il lit les catalogues rapatries et ecrit dans la configuration versionnee, qui n'existent ni l'un ni l'autre ailleurs. Je m'arrete.

   **Ne parle surtout pas de rapatriement dans ce cas.** Les catalogues sont peut-etre parfaitement a jour dans le depot — tu ne peux simplement pas les voir d'ou tu es.

2. **Tu trouves le depot, mais `etat-nas/` est absent ou ne contient aucun `catalogue.tsv`.** La, et seulement la, le rapatriement manque. Arrete-toi et dis :

   > Aucun catalogue rapatrie. Lance d'abord :  `python deploiement/deployer.py --rapatrier`

Les catalogues vivent sur le NAS, pas ici. Le deployeur en depose une **copie de lecture** dans `etat-nas/<domaine>/catalogue.tsv`.

Cette copie est en **lecture seule**. Tu n'y ecris jamais : la seule vraie version est celle du NAS, editee par Arnaud depuis le tableau de bord. Elle peut aussi etre en retard sur le NAS — si les comptes te surprennent, un `--rapatrier` la rafraichit.

### 2. Choisir le domaine et compter

S'il y a plusieurs catalogues, demande lequel. Puis compte, en distinguant bien :

- les lignes au statut `proposee` — Arnaud ne s'est pas encore prononce, elles ne disent **rien** ;
- les lignes portant tout autre statut — ce sont les **statuts poses**, la seule matiere exploitable.

Annonce le compte avant d'aller plus loin :

```
mangas · 23 lignes au catalogue
  proposee    15   (sans avis)
  terminee     4
  abandonnee   2
  rejetee      2
  -> 8 statuts poses
```

### 3. Le plancher : huit statuts poses

**Sous huit statuts poses, tu ne proposes aucun ajustement de poids.** Tu le dis franchement, tu passes directement a l'etape 5, et tu t'en tiens aux commentaires.

La raison est a dire a Arnaud s'il insiste : une tendance tiree de trois lignes n'est pas une tendance. Un modele te trouvera toujours une correlation dans un petit echantillon, et un poids deplace sur du bruit degrade la notation au lieu de l'ameliorer — sans que personne ne s'en apercoive avant plusieurs mois.

### 4. Lire les notes par axe (huit statuts poses ou plus)

La colonne `notes_axes` porte la note de chaque axe au moment de la proposition, au format `genres:5;narratif:4;...`.

Separe les candidats en deux groupes :

- **retenus** : statut `terminee` ou `en-cours` ;
- **ecartes** : statut `abandonnee`, `rejetee` ou `jamais`.

Pour chaque axe, calcule la note moyenne dans chaque groupe et montre le tableau, **sans conclure encore** :

```
axe                    retenus (6)   ecartes (4)   ecart
genres_et_themes           4.3           4.0       +0.3
qualite_narrative          4.7           2.5       +2.2
dessin                     3.5           4.5       -1.0
```

Puis n'interprete qu'avec ces deux garde-fous :

- **Trois candidats au moins de chaque cote.** En dessous, l'axe ne se commente pas.
- **Un ecart d'au moins 1,0 point.** En dessous, c'est du bruit.

> **Ces notes n'ont pas toutes ete posees par le meme modele.** Chaque run
> porte le modele de son domaine, mais la cascade de repli en change quand un
> palier ne repond pas : les dix-sept lignes d'amorce de `mangas` ont ete
> notees en trois passes, par `gemini-3.6-flash`, `gemini-3.5-flash` et
> `gemini-3.5-flash-lite`. Un ecart d'un demi-point peut donc venir du modele
> et non du gout. C'est une raison de plus de s'en tenir au seuil de 1,0, et
> de ne jamais conclure d'un ecart faible qu'un axe « ne sert a rien ».

Un axe qui separe fort les deux groupes est **sous-pondere** : il predit bien, on l'ecoute trop peu. Un axe qui ne les separe pas est **surpondere** : il pese sans rien predire.

### 4 bis. Le score separe-t-il les deux groupes ?

L'etape 4 regarde les axes un a un. Celle-ci regarde **la seule decision que le
dispositif prend vraiment** : proposer, ou ne pas proposer. Un axe peut etre mal
pondere sans que ca se voie ; une notation qui ne rejette rien, ca se voit ici.

**Quand cette etape est licite.** Elle compare des `score`, or un catalogue
melange des scores calcules avec des poids differents — c'est ce que dit
l'etape 7. Elle ne vaut donc que sur une **fenetre de poids homogenes**.
Demande-le franchement avant de conclure :

> Les poids de ce domaine ont-ils change depuis la plus ancienne des lignes que
> je compare (<date_ajout la plus ancienne>) ? Si oui, je saute cette etape.

Une amorce cree justement une telle fenetre : ses lignes sont notees en une
fois, avec les poids du jour.

**Mêmes garde-fous qu'a l'etape 4** : trois candidats au moins de chaque cote.

Compte, et montre le tableau :

```
seuil du domaine : 60

                      retenus (14)   ecartes (4)
score moyen               80,6           73,0
au-dessus du seuil        14 / 14         4 / 4     <-- ce qui aurait ete propose
sous le seuil              0 / 14         0 / 4
plus haut score ecarte : 90  (20th Century Boys)
retenus que ce score depasse : 9 / 14
```

Puis lis le tableau avec ces trois regles, dans cet ordre :

1. **Tous les ecartes passent le seuil : la notation ne discrimine pas.** C'est
   un constat plus grave qu'un poids mal regle, et **aucun deplacement de poids
   ne le repare**. Dis-le en clair, et ne propose pas de diff de poids comme si
   c'etait le sujet. Cherche plutot, a l'etape 5, ce que les commentaires citent
   et qu'**aucun axe ne mesure** — c'est la que se trouve la cause.
2. **Un ecarte depasse la moitie des retenus : le classement est inverse.**
   Nomme-le. Un candidat abandonne mieux note que la plupart des oeuvres gardees
   est le contre-exemple le plus utile du bilan.
3. **Ne propose jamais un nouveau seuil a partir de ces chiffres.** Un seuil
   ajuste sur dix-huit lignes est un seuil appris par coeur : il rejetterait les
   quatre ecartes de l'echantillon et des oeuvres aimees avec eux. Le seuil se
   discute, il ne se calcule pas ici.

**Si les deux groupes se separent nettement** — les ecartes majoritairement sous
le seuil, les retenus au-dessus — dis-le aussi. C'est le seul endroit du bilan
qui puisse conclure que la configuration marche.

### 5. Lire les commentaires

Les commentaires d'Arnaud sont exploitables des le premier retour, et ils disent souvent ce que les chiffres ne montrent pas : « abandonne au tome 3, trop contemplatif », « lu d'une traite ».

Rattache chaque remarque a ce qu'elle met en cause :

- un **poids d'axe** du domaine ;
- une **borne ou une preference de la famille** — `rythme_lent`, `fins_ouvertes`, une borne de tonalite ;
- une **requete de recherche**, si les candidats arrivent systematiquement a cote ;
- **rien de configurable**, et alors tu le dis au lieu de forcer.

### 6. Proposer, en deux accords separes

Un diff par niveau, jamais melanges — parce qu'ils n'ont pas la meme portee.

**Domaine.** N'affecte que ce domaine. Rappelle la somme apres modification, qui doit rester **100**, et le plafond de **25** sur `affinite_libre`.

```
config/domaines/mangas.yaml

  qualite_narrative   20 -> 25   separe le mieux tes retenus de tes ecartes (+2,2)
  dessin              15 -> 10   ne separe rien (-1,0, a l'envers)
                                 somme : 100 -> 100

J'applique ? (oui / non / discutons)
```

**Famille.** **Affecte tous les domaines de la famille.** Liste-les nommement — c'est le seul moyen pour Arnaud de mesurer la portee de son oui.

```
config/familles/fiction-narrative.yaml
Attention : affecte aussi les domaines `series` et `livres`.

  narration.rythme_lent   accepte -> evite
    fonde sur : "abandonne au tome 3, trop contemplatif" (Blame!)
                "trop lent, jamais accroche" (Yokohama Kaidashi Kikou)

J'applique ? (oui / non / discutons)
```

Chaque ligne de diff porte **ce sur quoi elle se fonde** : un ecart chiffre, ou un commentaire cite. Une proposition sans justification tracable ne se propose pas.

**Et il y a un cas ou tu ne proposes aucun diff de poids : celui de l'etape 4 bis, regle 1.** Si tous les ecartes passent le seuil, deplacer des poids entre les axes existants ne changera pas le verdict — le probleme est qu'une chose citee par les commentaires n'a pas d'axe du tout. Dis-le, nomme ce qui manque, et rappelle que **tu n'ajoutes ni ne retires d'axe** : c'est `decouverte-setup`, a son etape 9, qui refait la liste des axes. Proposer un rehaussement de poids a la place serait donner l'illusion d'un remede.

### 7. Ecrire, puis dire la suite

Apres accord, modifie les seules valeurs acceptees. Ne reecris pas les fichiers en entier : conserve les commentaires existants.

```
Ecrit. Pour mettre en service :

  1. git add config/ && git commit
  2. python deploiement/deployer.py

Les prochains runs noteront avec les nouveaux poids. Les scores deja au
catalogue ne changent pas -- ils datent des anciens.
```

Ce dernier point se dit toujours : un catalogue melange des scores calcules avec des poids differents. C'est normal, et c'est pourquoi la colonne `notes_axes` compte plus que la colonne `score` pour un bilan.
