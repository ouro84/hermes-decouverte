# La configuration est versionnée, l'état reste sur le NAS

Deux natures de données coexistent. La **configuration** — `profil.yaml`, `domaines/<domaine>.yaml` — est écrite rarement, par Arnaud, et constitue l'entrée du système : elle vit dans ce dépôt et part vers le NAS par `scp`. L'**état** — `catalogue.tsv`, fiches produites — est écrit à chaque run par l'agent et constitue la sortie : il reste dans `/opt/data` sur le NAS, hors git.

Le mécanisme de synchronisation existant ne laissait pas vraiment le choix : `hermes-sync` ne fait circuler que `SOUL.md` et les skills propres, jamais les données. Versionner l'état aurait demandé de construire un aller-retour bidirectionnel NAS↔dépôt qui n'existe pas et n'apporterait rien — un catalogue est reconstructible, un historique de ses versions n'a aucun lecteur.

## Conséquences

Le déploiement se fait en deux sauts, tous deux dans `deploiement/deployer.ps1` : les skills entrent d'abord dans le profil Hermès du poste Windows (c'est lui que `hermes-sync` publie vers le NAS), la configuration part ensuite par `scp`. Les deux gestes sont dans le même script, délibérément : un déploiement en deux commandes dont une manuelle est un déploiement fait à moitié un soir sur deux.

Si le NAS est perdu, le catalogue ne survit que par `hermes-backup.sh`. C'est accepté.
