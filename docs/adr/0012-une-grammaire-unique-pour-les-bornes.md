# Une grammaire unique pour toute contrainte éliminatoire

Le premier niveau 2 du projet était `fiction-narrative`, et il a donné son vocabulaire au modèle : `tonalite` pour les bornes, `narration` pour les préférences de forme. La skill de run nommait la clé — « Bornes de tonalité » — dans son étape de filtrage.

Trois familles plus tard, la clé disait quatre choses différentes :

```yaml
tonalite: { kilometrage_max: 5 }             # voitures-familiales
tonalite: { denivele_max: 1, duree_max: 2 }  # sorties-plein-air
tonalite: { reputation_entreprise_min: 3 }   # opportunites-professionnelles
bornes_tonalite: { complexite: [1, 4] }      # jeux-video, qui renomme la clé
```

Aucune n'est absurde prise seule ; aucune n'est applicable. `kilometrage_max: 5` doit-il écarter au-delà de 5 km, de 5 000 km, ou d'un jugement de 5 sur 5 ? Le vrai plafond, 120 000 km, vivait ailleurs, dans une clé que rien ne lisait. Le filtre éliminait donc sur du vide, silencieusement.

La cause n'est pas la maladresse d'une interview : c'est qu'une clé nommée d'après le premier cas d'usage devient un moule où l'on force les suivants.

## Ce qui est décidé

Toute contrainte éliminatoire s'écrit de la même façon, quel que soit le niveau et quelle que soit la famille :

```yaml
{ mesure: <quoi>, max: <valeur>, min: <valeur>, unite: <unite> | echelle: "0-5" }
```

`max`, `min`, ou les deux. `unite` pour une mesure réelle — mètres, euros, kilomètres, places. `echelle: "0-5"` pour un jugement porté sur le candidat — noirceur, réputation, complexité.

Deux emplacements, une seule lecture :

- `bornes` au niveau **famille**, pour ce qui vaut sur toute la classe de domaines ;
- `disponibilite.contraintes` au niveau **domaine**, pour ce qui est propre à celui-ci.

Un domaine ajoute une borne héritée par `bornes_ajoutees`, en retire une par `bornes_retirees`, qui cite la mesure par son nom.

`tonalite` disparaît. `narration` devient `preferences`, dont les valeurs restent closes : `recherche`, `accepte`, `evite`, `indifferent`. Une préférence n'élimine pas — elle alimente la notation.

## Ce que la règle de lecture devient

Une seule phrase, pour toutes les familles présentes et à venir :

> Estime la `mesure` du candidat dans l'unité déclarée, ou sur l'échelle déclarée. Écarte si l'estimation dépasse `max` ou reste sous `min`. Si la mesure n'est pas estimable, garde le candidat et signale l'incertitude — écarter sur une inconnue, c'est écarter au hasard.

## Conséquences

- L'ADR 0006 disait que la généricité vit dans la mécanique, jamais dans le contenu du profil. Le nommage est du contenu : `tonalite` était une fuite de la fiction dans la mécanique. C'est la même erreur, à un autre étage.
- Les gabarits `gabarits/famille.yaml` et `gabarits/domaine.yaml` deviennent la référence de forme, et `decouverte-setup` les copie au lieu de s'inspirer d'un domaine existant.
- Le budget, cité par le filtre de disponibilité depuis le jalon 2 sans qu'aucun domaine ne le porte, devient une contrainte comme une autre. `voitures` est le premier à l'exercer.
