# Hermès Découverte

Contexte de la découverte d'œuvres : constituer un profil de goûts, chercher des œuvres nouvelles dans un domaine, les noter, et n'en présenter que les meilleures. Distinct de la veille d'actualité, qui traite un flux daté et non un catalogue.

## Language

**Domaine** :
Une catégorie d'œuvres traitée par un run propre, avec ses critères, ses sources et sa fréquence. Mangas, jeux vidéo, séries.
_Avoid_: sujet, thème, catégorie, vertical

**Œuvre** :
L'unité évaluée et recommandée : un manga, un jeu, une série. Une œuvre appartient à un seul domaine, même si elle existe ailleurs sous une autre forme.
_Avoid_: sujet, item, titre, contenu, produit

**Profil** :
Les invariants de goût d'Arnaud, vrais quel que soit le domaine — rythme de consommation, tolérance à la noirceur, appétence pour les récits longs, langues. Un seul fichier, jamais dupliqué par domaine.
_Avoid_: préférences, persona, profil du domaine

**Critères de domaine** :
Les axes, poids, sources et règles de disponibilité propres à un domaine. Complètent le profil, ne le répètent pas.
_Avoid_: profil du domaine, config, réglages

**Axe** :
Un critère noté de 0 à 5, porteur d'un poids. Les poids d'un domaine somment à 100.
_Avoid_: critère (seul), dimension, facteur

**Affinité libre** :
Un axe particulier, jugé de façon holistique à partir d'un paragraphe de profil en texte libre, plafonné à 25 points et incapable à lui seul de faire franchir le seuil.
_Avoid_: bonus, feeling, note subjective

**Score** :
La note de correspondance d'une œuvre au profil, sur 100.
_Avoid_: matching, note, rating, pertinence

**Seuil** :
La note en dessous de laquelle une œuvre n'est jamais envoyée.
_Avoid_: barre, minimum

**Filtre de disponibilité** :
L'élimination, avant tout scoring, des œuvres inaccessibles à Arnaud — langue, éditeur, plateforme. Un filtre, jamais un axe.
_Avoid_: critère de disponibilité, accessibilité

**Catalogue** :
La mémoire des œuvres déjà vues dans un domaine, une ligne par œuvre avec son statut. Toute œuvre au catalogue est écartée des runs suivants.
_Avoid_: historique, base, deja-vu, bibliothèque

**Statut** :
L'état d'une œuvre au catalogue : `proposee`, `en-cours`, `terminee`, `abandonnee`, `rejetee`, `jamais`. `rejetee` et `abandonnee` sont en sommeil et peuvent rouvrir ; `jamais` est définitif et résiste même à une re-proposition explicite.
_Avoid_: état, tag, étiquette

**Run** :
Une exécution de la skill `decouverte` pour un domaine, déclenchée par le cron.
_Avoid_: passe, cycle, job, exécution

**Fiche** :
La présentation d'une œuvre dans un envoi : pitch, points forts, point faible, auteur, disponibilité, score.
_Avoid_: résumé, carte, entrée

**Envoi** :
Le mail produit par un run, contenant au plus cinq fiches et, à part, les suites détectées.
_Avoid_: rapport, digest, notification, synthèse

**Suite** :
Une continuation d'une œuvre déjà suivie — nouvelle saison, nouvel arc, tome suivant. Signalée hors quota et sans scoring : la question n'est plus de savoir si ça plaira.
_Avoid_: nouveauté, mise à jour

**Bilan** :
La session d'ajustement des poids, lancée à la demande, qui propose un diff justifié et n'écrit qu'après accord.
_Avoid_: apprentissage, feedback loop, calibration

**Re-proposition** :
Le mode explicite qui rouvre les œuvres `rejetee` et `abandonnee` d'un domaine pour un run donné.
_Avoid_: relance, reprise

## Termes proscrits

**Veille** : réservé à la skill `research/veille-quotidienne` du profil Hermès, qui traite un flux d'actualité fenêtré. Rien dans ce projet ne s'appelle ainsi.

**Sujet** : ambigu entre domaine et œuvre. Toujours dire lequel des deux.

**Matching** : dire correspondance, ou score.
