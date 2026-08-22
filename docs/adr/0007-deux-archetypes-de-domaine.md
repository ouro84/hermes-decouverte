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

---

## Révision du 2026-08-22 — la clôture n'éteint pas le cron, elle neutralise le run

Ce document promettait une extinction automatique du job. Elle n'est pas réalisable : éteindre un job demande `hermes cron delete`, donc un appel de commande, et une skill de cron n'a le droit à aucun `execute_code` (AGENTS.md). La promesse aurait été tenue par personne.

Le mécanisme retenu déplace la clôture du cron vers l'état :

1. Arnaud passe une ligne du catalogue au statut `retenue`, depuis le tableau de bord.
2. Le run suivant le constate à l'étape 2 bis, écrit un **témoin** `<racine>/decouverte/<domaine>/dormant`, produit l'envoi de clôture, et s'arrête.
3. Tous les runs ultérieurs lisent le témoin à l'étape 0 bis et s'arrêtent après deux lectures de fichier — sans recherche, sans envoi, sans requête au modèle.

Le job continue donc de partir et ne coûte plus rien. Rouvrir la question, deux ans plus tard, se fait en supprimant le témoin : le catalogue est intact et le job est encore là.

Ce que la révision change dans le tableau ci-dessus : la ligne « Fin » se lit désormais « automatique dès qu'un candidat passe `retenue` — le domaine devient dormant et son run se neutralise ».

`quete` **est implémenté** depuis le 2026-08-22 : témoin, étape 2 bis, gabarit de clôture, régulation forcée à `absorbe`, absence de bloc `suivi`.
