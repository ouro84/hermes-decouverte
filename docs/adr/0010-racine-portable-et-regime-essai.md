# Racine résolue à l'exécution, et régime d'essai sur le poste

Les skills du profil Hermès codent leurs chemins en dur — `veille-quotidienne` lit `/opt/data/veille/topics.yaml`. Ce chemin n'existe que dans le conteneur du NAS : la skill n'est donc appelable que là-bas. Nous divergeons de ce précédent, parce qu'Arnaud veut appeler ses skills depuis le poste aussi bien que depuis Telegram.

## La racine se cherche, elle ne se devine pas

La skill essaie de lire un fichier témoin sur une liste ordonnée de racines candidates, et garde la première qui répond : `/opt/data`, puis `~/AppData/Local/hermes`, puis `~/.hermes`. Si aucune ne répond, elle s'arrête et le dit — elle n'invente pas de valeurs.

Les deux alternatives ont été écartées. Une commande `echo $HERMES_HOME` fonctionne dans le conteneur, où la variable est bien posée, mais le backend terminal du poste est Windows et la syntaxe y diffère. Un fichier d'emplacement déposé par le déployeur se mord la queue : il faudrait déjà connaître un chemin pour le lire.

Deux lectures au pire, aucun shell, aucune variable d'environnement. Un modèle faible sait faire « essaie ceci, sinon cela ».

## Le régime d'essai, prix de la portabilité

Une skill appelable des deux côtés peut écrire des deux côtés — et l'ADR 0008 vient d'établir qu'il n'existe **qu'un seul** catalogue, celui du NAS, que le tableau de bord lit et édite. Un run lancé depuis le poste qui y ajouterait des lignes créerait une seconde vérité, invisible du tableau de bord.

D'où la règle : **la racine détermine le régime.** Sous `/opt/data`, régime réel. Ailleurs, régime d'essai — la skill cherche, note et produit son envoi, suffixé `-essai`, mais **n'écrit rien dans le catalogue**.

Le poste devient ainsi un banc d'essai utilisable à volonté, sans jamais polluer la mémoire de référence. Conséquence assumée : un run du poste ne se souvient de rien et pourra reproposer ce qu'il vient de proposer.
