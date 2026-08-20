# Le profil a trois niveaux : profil, famille, domaine

Le premier modèle en avait deux — un profil global, des critères par domaine. Il s'est effondré à la première question sérieuse : « et si je veux m'en servir pour changer de téléphone ? ». Le prétendu profil global contenait `noirceur_max`, `fins_ouvertes`, `rythme_lent` — des invariants d'Arnaud **face à de la fiction**, pas d'Arnaud. Pour un téléphone ou un poste, il n'en restait rien.

Nous intercalons donc une **famille** entre les deux : `fiction-narrative`, `achat-materiel`, `carriere`. Le profil ne garde que l'universel — langues, temps, budget, manière de décider. La famille porte ce qui vaut pour une classe de domaines. Le domaine porte le reste.

## La règle d'héritage

Pour une **valeur simple**, le plus spécifique l'emporte. Pour une **liste**, le niveau inférieur écrit `<liste>_ajoutes` et `<liste>_retires` ; il ne redéclare jamais la liste entière.

Le cas qui a imposé ce mécanisme : `horreur` est un rejet de la famille `fiction-narrative`, mais Arnaud aime les romans d'horreur — `livres` écrit `rejets_retires: [horreur]`. Une valeur sentinelle (`-horreur`) aurait été plus compacte, mais un modèle gratuit finit par écrire `horreur` en croyant retirer. Des clés nommées ne se confondent pas.

## Ce qui n'est pas hérité

Les **axes** appartiennent au domaine seul. Leurs poids doivent sommer à 100 ; une liste héritée puis surchargée exigerait une règle de renormalisation que personne ne saurait tenir de tête. `decouverte-setup` propose à l'interview les axes typiques de la famille, mais c'est le domaine qui les porte.

## Conséquences

Un domaine appartient à **une seule** famille — pas d'héritage multiple. Les jeux vidéo, qui tiennent à la fois de la fiction narrative et de l'achat matériel, devront être rattachés à l'une et compléter à la main ce que l'autre aurait donné.
