# Des données identifiantes sont admises, contre un modèle non entraînant

L'ADR 0002 assume que le profil de goûts transite par un modèle gratuit, donc entraînant, parce qu'un goût de lecture ne compromet personne. La règle qui en découle — « rien d'identifiant dans les données » — a tenu tant que les domaines parlaient de mangas.

La famille `opportunites-professionnelles` la casse. Noter une offre d'emploi contre un profil suppose de connaître le parcours : formation, ancienneté, métier, secteurs, fourchette de rémunération visée. Dépersonnaliser ce paragraphe — « dix ans d'expérience en gestion de produit » au lieu du parcours réel — dégrade la notation exactement là où elle décide : l'axe `adequation_role_et_seniorite` pèse 25 points et se juge sur ce que le paragraphe dit.

Les deux issues étaient : renoncer au domaine, ou renoncer à la règle.

## Ce qui est décidé

Une famille peut porter des données identifiantes, **si et seulement si** tout domaine qui en hérite déclare un `execution.modele` non entraînant. La contrepartie est mécanique, pas déclarative : sans modèle propre, le job hérite du modèle global gratuit et la donnée part dans un jeu d'entraînement tiers.

`decouverte-setup` applique la règle dans les deux sens : à l'étape 4, il signale toute information identifiante et propose une formulation qui s'en passe ; si Arnaud maintient, il exige à l'étape 11 un modèle non entraînant et dit pourquoi.

`profil.yaml` reste hors de cette exception. C'est le seul fichier lu par tous les domaines : ce qui y entre part partout, y compris dans les runs qui tournent sur le modèle gratuit.

## Le premier cas

`carriere` tourne sur `deepseek/deepseek-v4-flash-0731`, chez OpenRouter, non entraînant. Le domaine avait d'abord hérité de l'interview un `openrouter/nvidia/glm-5.2` dont rien ne disait qu'il n'entraînait pas : son job a été mis en pause le soir même de sa création, avant son premier déclenchement, puis recréé avec le bon modèle.

## Conséquences

- Une famille identifiante contamine tous ses domaines : le coût du modèle payant se paie par domaine, pas une fois.
- Le tableau de bord du jalon 5 servira des données de carrière. Il est déjà en LAN et Tailscale, sans exposition publique — c'est suffisant, mais ce n'est plus une commodité, c'est une exigence.
- Si un jour la famille change de main — un autre utilisateur, un partage — le paragraphe d'affinité libre est la première chose à relire.
