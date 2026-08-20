# La correspondance se calcule par axes pondérés, pas par jugement global

Un candidat est noté sur 100 par cinq à huit **axes** déclarés dans `domaines/<domaine>.yaml`, chacun noté de 0 à 5 avec une phrase de justification, chacun porteur d'un poids. L'alternative écartée était le juge holistique : un profil en texte libre, un score global, un paragraphe d'explication.

Trois raisons. La notation par axes est **auditable** — on voit pourquoi un candidat a pris 82. Elle est **apprenable** — un retour d'expérience ajuste un poids chiffré, pas une prose. Et surtout elle est **stable sur un modèle faible** : un modèle gratuit note huit petits axes de façon reproductible d'un run à l'autre, là où son jugement global dérive.

## L'affinité libre, et sa borne

Certains domaines résistent à la décomposition en axes. Un axe optionnel `affinite_libre` conserve donc une part de jugement holistique, à partir d'un paragraphe de profil en texte libre. Il est plafonné à **25 points sur 100** et **ne peut pas à lui seul faire franchir le seuil** : un candidat sous 69 sans l'affinité libre reste sous le seuil avec.

Sans cette double borne, l'affinité libre deviendrait la porte de sortie du modèle chaque fois que les axes ne collent pas, et la notation pondérée redeviendrait décorative.
