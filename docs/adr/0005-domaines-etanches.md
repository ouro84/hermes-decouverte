# Les domaines sont étanches : pas d'identité de candidat transverse

Chaque domaine possède son propre catalogue, et un candidat rejeté dans un domaine peut être proposé dans un autre. *Frieren* rejeté en manga peut revenir en anime ; *The Last of Us* écarté en jeu peut revenir en série.

L'alternative — une identité partagée entre domaines, pour qu'un rejet vaille partout — supposait de résoudre « est-ce la même chose ? » sur des sources qui ne partagent aucun identifiant commun, à partir de titres traduits, translittérés ou commercialement modifiés. Le coût de modélisation est hors de proportion avec le bénéfice.

Et le bénéfice lui-même est douteux : le rejet d'un manga porte souvent sur le **format** plutôt que sur l'histoire. Refuser douze tomes n'est pas refuser douze épisodes.

## Ce que la suite a confirmé

L'identité d'un candidat est **déclarée par son domaine** (`identite.champs`) : titre et auteur pour un manga, marque et modèle pour un téléphone. Deux domaines ne décrivent donc même pas leurs candidats avec les mêmes champs — une identité transverse n'aurait pas seulement été coûteuse, elle n'aurait eu aucun support commun sur lequel s'appuyer.

## Conséquences

Un même candidat peut apparaître dans deux envois de domaines différents. C'est un doublon apparent, pas une erreur — et c'est le comportement voulu.
