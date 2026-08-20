# Le profil de goûts passe par le modèle gratuit

Le modèle global d'Hermès sur le NAS est un modèle OpenRouter en palier gratuit, donc entraînant : ce qui y transite peut nourrir un jeu d'entraînement tiers. Le précédent maison est explicite en sens inverse — `hermes-mail.sh` refuse délibérément de faire passer la correspondance par l'agent et parle directement à IMAP puis à un modèle payant en rétention nulle. Nous prenons ici la décision opposée : le profil et les scores passent par le modèle gratuit.

La raison est un rapport coût/sensibilité, pas un oubli. Des goûts de lecture ne valent pas la construction et l'entretien d'une seconde voie payante, avec sa clé, son quota et son script hors agent. Des mails privés, oui.

## Conséquences

`profil.yaml` ne contient **aucune donnée identifiante** : pas de nom, pas d'adresse, pas d'identifiant de compte, seulement des goûts. C'est ce qui rend l'arbitrage tenable, et c'est une contrainte de forme sur le fichier, pas une recommandation.

Si un domaine futur touchait à des données réellement sensibles, la décision serait à rouvrir pour ce domaine — le collecteur Python de l'ADR 0005 offre déjà le chemin technique.
