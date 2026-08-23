# Gabarit d'envoi

Le fichier produit par un run, ecrit dans `/opt/data/out/decouverte/decouverte-<domaine>-AAAA-MM-JJ.md`, puis envoye par mail.

Copie la structure ci-dessous telle quelle. Ce qui est entre chevrons se remplace ; le reste ne bouge pas. `<candidat>` prend le libelle declare par le domaine : une oeuvre, un modele, un poste.

`<Nom du candidat>` se compose selon `identite.affichage` du domaine — un nom de champ nu, ou un gabarit dont chaque `{champ}` est remplace par sa valeur.

---

```markdown
# Decouverte <domaine> — <date en toutes lettres>

<nombre> <candidats> retenus sur <nombre> examines.
<Une ligne SEULEMENT si la regulation a joue : "4 en attente de lecture, je
n'en propose qu'un.">

## <Nom du candidat> — <score>/100

**<champs d'identite secondaires>** · <statut de disponibilite, ex : 12 tomes,
termine>

`<axe> <note>/5 · <axe> <note>/5 · <axe> <note>/5 · ...` — le detail qui donne
le score, tous les axes du domaine, dans l'ordre du YAML.

<Pitch en deux phrases, sans spoiler. Ce dont il s'agit, pas ce que ca vaut.>

**Ce qui colle**
- <axe le mieux note> — <une ligne>
- <deuxieme axe> — <une ligne>
- <troisieme axe> — <une ligne>

**Ce qui coince**
- <axe le plus bas> — <une ligne, dite franchement>

**A cote** : <une ou deux choses du meme auteur, de la meme marque, du meme
studio — une incise chacune>

**Ou le trouver** : <editeur, plateforme, langue, prix le cas echeant>

[source](<url>)

---

## Suites de ce que tu suis

<Archetype `flux` uniquement. Cette section n'existe QUE si le catalogue
contient des lignes surveillees ET qu'une continuation a ete trouvee. Catalogue
vide : pas de section. Hors quota, sans score.>

- **<Nom>** — <ce qui est nouveau : tome, saison, arc> _(<date>)_. [source](<url>)
```

---

## Regles de redaction

- Le titre d'une fiche dit **ce qu'est le candidat**, pas ce qu'il promet. Aucun superlatif, aucun enthousiasme de facade.
- Toujours le lien de la source. Une affirmation sans lien n'a rien a faire la.
- **Le lien mene a une version lisible.** Une des langues du profil, jamais l'edition d'origine dans un alphabet qu'Arnaud ne lit pas. La version d'origine se cite dans « Ou le trouver », si elle apporte quelque chose.
- **Ne jamais rapporter un fait non lu.** Si le resume de recherche ne suffit pas, ouvrir la page.
- **Ce qui coince** n'est pas facultatif. Une fiche sans point faible est une fiche qui n'a pas ete evaluee.
- **La ligne de notes doit expliquer le score.** Le lecteur doit pouvoir refaire l'addition. Une fiche qui affiche 95 avec un axe a 3/5 est fausse — c'est le score qu'il faut corriger, pas la note.
- Distinguer ce qui est **annonce** de ce qui est **disponible**.

## Quand il n'y a rien

Un envoi vide est un resultat valable, et il se dit. Il signale un domaine epuise, un profil trop serre, ou une regulation qui a tout absorbe.

```markdown
# Decouverte <domaine> — <date en toutes lettres>

Rien n'a passe le seuil ce mois-ci — <nombre> candidats examines, meilleur
score <score>/100 (<nom>).
```

Si des suites ont ete detectees, leur section est conservee malgre l'envoi vide.

## Quand une quete se clot

Archetype `quete` uniquement. Le passage d'un candidat en `retenue` eteint le domaine.

```markdown
# <Domaine> — quete close

Tu as retenu **<nom>**. Je cesse de chercher ; le domaine devient dormant et
son catalogue reste disponible si tu rouvres la question.
```
