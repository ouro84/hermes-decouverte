# Gabarit d'envoi

Le fichier produit par un run, ecrit dans `/opt/data/out/decouverte/decouverte-<domaine>-AAAA-MM-JJ.md`, puis envoye par mail.

Copie la structure ci-dessous telle quelle. Ce qui est entre chevrons se remplace ; le reste ne bouge pas.

---

```markdown
# Decouverte <domaine> — <date en toutes lettres>

<nombre> oeuvres retenues sur <nombre> candidats examines.

## <Titre> — <score>/100

**<titre original>** · <auteur> · <statut de publication, ex : 12 tomes, termine>

<Pitch en deux phrases, sans spoiler. Ce que raconte l'oeuvre, pas ce qu'elle
vaut.>

**Ce qui colle**
- <axe le mieux note> — <une ligne>
- <deuxieme axe> — <une ligne>
- <troisieme axe> — <une ligne>

**Ce qui coince**
- <axe le plus bas> — <une ligne, dite franchement>

**De la meme main** : <une ou deux autres oeuvres de l'auteur, une incise
chacune>

**Ou le trouver** : <editeur, plateforme, langue disponible>

[source](<url>)

---

## Suites d'oeuvres suivies

<Section presente seulement s'il y a quelque chose. Hors quota, sans score.>

- **<Titre>** — <ce qui est nouveau : tome, saison, arc> _(<date>)_. [source](<url>)
```

---

## Regles de redaction

- Le titre d'une fiche dit **ce qu'est l'oeuvre**, pas ce qu'elle promet. Aucun superlatif, aucun enthousiasme de facade.
- Toujours le lien de la source. Une affirmation sans lien n'a rien a faire la.
- **Ne jamais rapporter un fait non lu.** Si le resume de recherche ne suffit pas, ouvrir la page.
- **Ce qui coince** n'est pas facultatif. Une fiche sans point faible est une fiche qui n'a pas ete evaluee.
- Distinguer ce qui est **annonce** de ce qui est **disponible**.

## Quand il n'y a rien

Un envoi vide est un resultat valable, et il se dit. Il signale un domaine epuise ou un profil trop serre — l'information vaut d'etre envoyee.

```markdown
# Decouverte <domaine> — <date en toutes lettres>

Rien n'a passe le seuil ce mois-ci — <nombre> candidats examines, meilleur
score <score>/100 (<titre>).
```

Si des suites ont ete detectees, leur section est conservee malgre l'envoi vide.
