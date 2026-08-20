# La découverte est séparée de la veille

Le profil Hermès possède déjà `research/veille-quotidienne`, qui cherche, dédoublonne et rédige une synthèse — mécanique très proche de ce que fait la découverte. Nous en faisons pourtant une famille de skills distincte, avec ses propres fichiers de données.

La veille traite un **flux daté** : une fenêtre de 24 ou 168 heures, et un élément hors fenêtre est mort. La découverte traite un **catalogue** : un manga de 2015 jamais lu reste une bonne réponse aujourd'hui, et un candidat écarté peut légitimement revenir plus tard avec un meilleur score. Les deux mémoires ne se dédoublonnent pas selon la même règle — `deja-vu.txt` oublie par ancienneté, le catalogue oublie par statut. Fusionner les deux skills aurait forcé un modèle de mémoire à porter deux sémantiques incompatibles.

## Conséquences

Le mot « veille » est réservé à la skill existante et n'est employé nulle part dans ce projet (voir `CONTEXT.md`). Une part de mécanique est dupliquée entre les deux familles — recherche web, écriture de synthèse — et c'est accepté : la duplication de mécanique coûte moins cher que la confusion de modèle.
