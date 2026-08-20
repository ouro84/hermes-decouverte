# La configuration est versionnée, l'état reste sur le NAS

Deux natures de données coexistent. La **configuration** — `profil.yaml`, `domaines/<domaine>.yaml` — est écrite rarement, par Arnaud, et constitue l'entrée du système : elle vit dans ce dépôt et part vers le NAS par `scp`. L'**état** — `catalogue.tsv`, fiches produites — est écrit à chaque run par l'agent et constitue la sortie : il reste dans `/opt/data` sur le NAS, hors git.

Le mécanisme de synchronisation existant ne laissait pas vraiment le choix : `hermes-sync` ne fait circuler que `SOUL.md` et les skills propres, jamais les données. Versionner l'état aurait demandé de construire un aller-retour bidirectionnel NAS↔dépôt qui n'existe pas et n'apporterait rien — un catalogue est reconstructible, un historique de ses versions n'a aucun lecteur.

## Conséquences

Le déploiement se fait en deux sauts, tous deux dans `deploiement/deployer.ps1` : les skills entrent d'abord dans le profil Hermès du poste Windows (c'est lui que `hermes-sync` publie vers le NAS), la configuration part ensuite par `scp`. Les deux gestes sont dans le même script, délibérément : un déploiement en deux commandes dont une manuelle est un déploiement fait à moitié un soir sur deux.

Si le NAS est perdu, le catalogue ne survit que par `hermes-backup.sh`. C'est accepté.

## Révision du 2026-08-20 — l'état devient co-édité

La décision initiale reposait sur un raisonnement qui n'est plus vrai : « l'état est écrit par l'agent, une fois par mois, donc il n'a qu'un seul écrivain ». Le tableau de bord (ADR 0008) en fait un fichier à **deux écrivains** — l'agent qui propose, Arnaud qui fait évoluer les statuts.

Plutôt que d'introduire un verrou ou une fusion, nous posons un invariant qui rend le conflit impossible :

> **L'agent n'écrit qu'en ajout.** Il ajoute des lignes en fin de catalogue et ne modifie jamais une ligne existante. Il ne pose qu'un seul statut, `proposee`, à la création. Tous les autres statuts appartiennent à Arnaud.

L'édition humaine ne peut donc jamais être écrasée, et la « réécriture intégrale » prévue au jalon 2 disparaît au profit d'un simple ajout — plus simple encore à exécuter pour un modèle faible.

Conséquence acceptée : le catalogue n'est jamais purgé et grossit indéfiniment. C'est précisément ce qu'on attend d'une vue all-time.
