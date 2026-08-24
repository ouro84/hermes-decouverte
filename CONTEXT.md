# Hermès Découverte

Contexte de la découverte assistée : constituer un profil, chercher des candidats dans un domaine, les noter, n'en présenter que les meilleurs, et apprendre des retours. La mécanique est générique — elle vaut pour des mangas comme pour un téléphone ou un poste ; seul le contenu des fichiers de configuration change. Distinct de la veille d'actualité, qui traite un flux daté et non un catalogue.

## Language

### Les trois niveaux de goût

**Profil** :
Ce qui est vrai d'Arnaud quel que soit le domaine — langues, temps disponible, budget, manière de décider. Un seul fichier. Presque rien y tient : la plupart des goûts appartiennent à une famille.
_Avoid_: préférences, persona

**Famille** :
Ce qui est vrai d'Arnaud face à une classe de domaines : `fiction-narrative`, `voitures-familiales`, `opportunites-professionnelles`. Porte les bornes, les préférences de forme, l'affinité libre. Un domaine appartient à une seule famille — pas d'héritage multiple. Une famille qui ne regrouperait qu'un domaine ne factorise rien : c'est le signe qu'il fallait rejoindre une famille existante.
_Avoid_: catégorie, groupe, univers

**Critères de domaine** :
Ce qui est propre à un domaine : axes, sources, identité, disponibilité, fréquence. Complète les deux niveaux au-dessus, ne les répète jamais.
_Avoid_: profil du domaine, config, réglages

**Héritage** :
La composition du profil effectif d'un domaine : profil, puis famille, puis domaine. Pour une valeur simple, le plus spécifique l'emporte. Pour une liste, le niveau inférieur écrit `<liste>_ajoutes` et `<liste>_retires` — il ne redéclare jamais la liste entière.
_Avoid_: surcharge, override, cascade

### Ce qu'on évalue

**Domaine** :
Une catégorie traitée par un run propre, avec ses critères, ses sources et sa fréquence. Mangas, jeux vidéo, téléphones.
_Avoid_: sujet, thème, vertical

**Candidat** :
L'unité évaluée et recommandée, quel que soit le domaine. Chaque domaine déclare son libellé d'affichage : une œuvre, un modèle, un poste. « Œuvre » ne désigne donc qu'un candidat de la famille `fiction-narrative`.
_Avoid_: œuvre (comme terme générique), item, produit, résultat

**Archétype** :
La nature du domaine. **`flux`** : découverte perpétuelle, on consomme, il y a des suites. **`quete`** : décision unique et bornée, close dès qu'un candidat est retenu, sans suite ni consommation.
_Avoid_: type, mode, nature

**Identité** :
Les champs qui font qu'un candidat est le même candidat, déclarés par le domaine — titre et auteur pour un manga, marque et modèle pour un téléphone. Ceux marqués `discriminant` servent au rapprochement mécanique.
_Avoid_: clé, identifiant, empreinte

### La notation

**Axe** :
Un critère noté de 0 à 5, porteur d'un poids. Les poids d'un domaine somment à 100. Les axes appartiennent au domaine seul : une somme héritée puis surchargée ne tiendrait pas.
_Avoid_: critère (seul), dimension, facteur

**Affinité libre** :
L'axe jugé de façon holistique à partir d'un paragraphe en texte libre. Plafonné à 25 points et incapable à lui seul de faire franchir le seuil.
_Avoid_: bonus, feeling, note subjective

**Score** :
La note de correspondance d'un candidat au profil effectif, sur 100.
_Avoid_: matching, note, rating, pertinence

**Seuil** :
La note en dessous de laquelle un candidat n'est jamais envoyé.
_Avoid_: barre, minimum

**Borne** :
Une contrainte éliminatoire, portée par la famille. Ce qui la dépasse est écarté, pas mal noté ; la position *dans* la borne, elle, se note. Une borne s'écrit toujours `{ mesure, max ou min, unite ou echelle }` — jamais un plafond réel déguisé en note sur 5 (ADR 0012).
_Avoid_: tonalité, seuil, limite

**Filtre de disponibilité** :
L'élimination, avant tout scoring, des candidats inaccessibles — langue, support, licence, puis chaque `contrainte` chiffrée du domaine : budget, distance, ancienneté. Même grammaire que les bornes. Un filtre, jamais un axe. Une mesure non estimable ne fait jamais écarter.
_Avoid_: critère de disponibilité, accessibilité

**Péremption** :
La durée au-delà de laquelle une proposition ne veut plus rien dire — une annonce est retirée, un prix a bougé. Un candidat périmé sort du stock en attente et cesse d'être rappelé, sans que sa ligne au catalogue soit modifiée. `null` pour un domaine dont les candidats ne périssent pas.
_Avoid_: expiration, fraîcheur, TTL

**Régulation** :
Ce que fait un domaine quand les candidats proposés s'accumulent sans être consommés : `absorbe`, `reduit`, ou `saute`. Se déclare par domaine — un stock de mangas en vue des vacances n'est pas un stock de téléphones.
_Avoid_: throttle, quota, limitation

### La mémoire

**Catalogue** :
La mémoire des candidats déjà vus dans un domaine, une ligne par candidat. Tout candidat au catalogue est écarté des runs suivants. L'agent n'y écrit qu'en ajout ; les statuts appartiennent à Arnaud.
_Avoid_: historique, base, deja-vu, bibliothèque

**Statut** :
L'état d'un candidat au catalogue. En archétype `flux` : `proposee`, `en-cours`, `terminee`, `abandonnee`, `rejetee`, `jamais`. En archétype `quete` : `proposee`, `retenue`, `ecartee`, `jamais`. `rejetee`, `abandonnee` et `ecartee` sont en sommeil et rouvrent en re-proposition ; `jamais` est définitif et y résiste.
_Avoid_: état, tag, étiquette

**Témoin dormant** :
Le fichier `<racine>/decouverte/<domaine>/dormant`, déposé par le run qui constate qu'une quête est close. Tant qu'il existe, chaque run s'arrête après deux lectures : ni recherche, ni envoi, ni requête au modèle. Le supprimer rouvre la question (ADR 0007, révision).
_Avoid_: flag, verrou, marqueur

**Re-proposition** :
Le mode explicite qui rouvre les candidats en sommeil d'un domaine pour un run donné.
_Avoid_: relance, reprise

**Amorce** :
Les candidats déjà vus par Arnaud, déclarés dans la configuration d'un domaine avec le verdict qu'il leur donne et le motif de ce verdict. Le mode `amorce` du run les note avec les axes courants et les porte au catalogue : c'est la mémoire de départ d'un domaine, et la seule situation où un agent pose un statut autre que `proposee` (ADR 0013).
_Avoid_: seed, import, pré-remplissage, bootstrap

**Verdict** :
Ce qu'Arnaud a fait d'un candidat de l'amorce, écrit dans la configuration. Devient le `statut` de la ligne au catalogue. `retenue` n'en est jamais un.
_Avoid_: avis, note, jugement

### Ce qui sort

**Run** :
Une exécution de la skill `decouverte` pour un domaine, déclenchée par le cron.
_Avoid_: passe, cycle, job

**Fiche** :
La présentation d'un candidat dans un envoi : pitch, ce qui colle, ce qui coince, à-côtés, disponibilité, score.
_Avoid_: résumé, carte, entrée

**Envoi** :
Le mail produit par un run. Au plus `max_candidats_envoyes` fiches, plus les suites à part.
_Avoid_: rapport, digest, notification, synthèse

**Suite** :
Une continuation d'un candidat déjà suivi — nouvelle saison, nouvel arc, tome suivant. Archétype `flux` seulement, hors quota et sans scoring.
_Avoid_: nouveauté, mise à jour

**Tableau de bord** :
L'interface web servie depuis le NAS, une vue par domaine, qui montre le catalogue all-time et par laquelle Arnaud fait évoluer les statuts. Seul écrivain humain du catalogue. Le concept s'appelle « tableau de bord » partout dans le code, les skills et les échanges ; **l'interface, elle, s'intitule « Dashboard Découverte »** — c'est un nom de produit, choisi par Arnaud le 2026-08-23, pas un terme du domaine.
_Avoid_: dashboard (comme nom commun), IHM, back-office

**Bilan** :
La session d'ajustement des poids, lancée à la demande, qui lit les statuts et les notes par axe, propose un diff justifié, et n'écrit qu'après accord.
_Avoid_: apprentissage, feedback loop, calibration

## Termes proscrits

**Veille** : réservé à la skill `research/veille-quotidienne` du profil Hermès, qui traite un flux d'actualité fenêtré. Rien dans ce projet ne s'appelle ainsi.

**Sujet** : ambigu entre domaine et candidat. Toujours dire lequel des deux.

**Œuvre** : correct pour un manga, faux pour un téléphone. Dire candidat dans tout ce qui est générique.

**Matching** : dire correspondance, ou score.
