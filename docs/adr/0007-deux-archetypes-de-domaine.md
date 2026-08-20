# Deux archétypes de domaine : flux et quête

Un manga et un téléphone ne diffèrent pas seulement par leurs critères. Un manga relève d'une **découverte perpétuelle** qu'on consomme : d'où les statuts `en-cours`, `terminee`, `abandonnee`, et la détection des suites. Un téléphone relève d'une **quête bornée** : on cherche, on compare, on décide, c'est fini — `en-cours` n'a aucun sens, une suite non plus, et un cron qui continue à chercher un téléphone déjà acheté est exactement le bruit qui fait ignorer les mails du système.

Chaque domaine déclare donc `archetype: flux | quete`.

| | `flux` | `quete` |
|---|---|---|
| Statuts | `proposee`, `en-cours`, `terminee`, `abandonnee`, `rejetee`, `jamais` | `proposee`, `retenue`, `ecartee`, `jamais` |
| Suites | détectées, hors quota | sans objet |
| Fin | jamais | automatique dès qu'un candidat passe `retenue` |

La clôture est **automatique**, pas déclarative : le domaine devient dormant et son cron s'éteint, mais son catalogue est conservé — la question peut se rouvrir deux ans plus tard.

## Ce que nous construisons maintenant

Seul `flux` est implémenté. `quete` n'existe au jalon 3 que sous forme d'une clé de YAML et de deux lignes de glossaire. Le coût de l'inscrire aujourd'hui est nul ; le coût de ne pas l'avoir prévu serait de réécrire un catalogue déjà rempli le jour de la première quête.

## Conséquence de vocabulaire

« Œuvre » ne peut plus être le terme du modèle : un téléphone n'en est pas une. Le terme générique devient **candidat**, et chaque domaine déclare son libellé d'affichage (`libelle_candidat: oeuvre`, `modele`, `poste`).
