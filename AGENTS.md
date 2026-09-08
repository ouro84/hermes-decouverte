## Contraintes d'exécution des skills de ce dépôt

Ces règles s'appliquent à toute skill écrite ici, et à tout agent qui en modifie une. Elles ne sont pas des préférences de style : chacune vient d'une panne constatée.

### Une skill de cron n'a personne devant l'écran

`decouverte` est lancée par le cron du NAS via le serveur API loopback. Aucune demande d'approbation ne peut être satisfaite : le run reste cinq minutes en `waiting_for_approval` puis échoue.

- **Jamais `execute_code`**, ni `python -c`, ni `sh -c`, ni script inline.
- Les fichiers se lisent et s'écrivent avec les outils de fichier, point. Les formats sont choisis pour s'en contenter — si une étape semble exiger du code, c'est l'approche qui est fausse.
- Une skill conversationnelle (`decouverte-setup`, `decouverte-bilan`) n'a pas cette contrainte, mais gagne à la respecter : elle pourra être automatisée plus tard sans réécriture.

### Le budget de requêtes est étroit

Palier gratuit OpenRouter : 20 requêtes par minute, **par compte**, appels auxiliaires compris. Toute skill doit borner explicitement son nombre de recherches — par domaine, par candidat, par run. Un plafond non écrit est un plafond qui saute.

### Les YAML font foi

Une skill ne fabrique pas de critère, de poids, de source ou de seuil. Elle compose le profil effectif en lisant `profil.yaml`, puis `familles/<famille>.yaml`, puis `domaines/<domaine>.yaml` — le plus spécifique l'emporte, les listes se complètent par `_ajoutes` et `_retires`. Elle n'écrit jamais dans ces fichiers de sa propre initiative : seules `decouverte-setup` et `decouverte-bilan` (après accord explicite) en ont le droit.

### Le catalogue s'écrit en ajout seul

Une skill ajoute des lignes en fin de catalogue et ne modifie **jamais** une ligne existante. Elle ne pose qu'un statut, `proposee`. Tous les autres appartiennent à Arnaud, qui les édite depuis le tableau de bord. C'est ce qui permet à deux écrivains de partager le fichier sans verrou ni fusion — ne pas contourner cette règle pour « corriger » une ligne, même manifestement fausse : ajouter une ligne et le signaler dans le compte rendu.

Cette règle vaut pour les skills. Un réparateur en code vit hors du run depuis le 2026-09-08 — `scripts/normaliser-catalogues.py` ramène les lignes au bon nombre de champs, toutes les heures, sans modèle. **Ce n'est pas une licence pour une skill** : une skill qui constate une ligne fausse la signale dans son compte rendu et n'y touche pas, comme avant. Le comptage lui a été retiré parce qu'elle s'y trompait, pas confié autrement.

**Une seule exception, `decouverte` en `mode=amorce`** (ADR 0013), et elle est bornée : le statut posé vient d'un `verdict` écrit par Arnaud dans `amorce.exemples`, jamais du jugement du modèle. L'écriture reste en ajout seul, et `retenue` ne s'écrit jamais — en archétype `quete`, elle rendrait le domaine dormant avant sa première recherche. Toute autre pose de statut par un agent est un défaut.

### Écrire pour un modèle faible

Le modèle par défaut est un modèle gratuit. Une skill doit donc :
- numéroter son déroulé plutôt que le raconter ;
- montrer les formats attendus en exemple plutôt que les décrire ;
- énoncer les interdits en clair, dans une section à part ;
- éviter toute étape qui demande de tenir plusieurs états en tête simultanément.

### Rien d'identifiant dans les données

`profil.yaml` décrit des goûts, pas une personne. Pas de nom, pas d'adresse, pas d'identifiant de compte. Le modèle est gratuit donc entraînant (ADR 0002) : ce qui n'y entre pas ne peut pas en sortir.

### Chemins et encodage

Chemins NAS sans accent. Fichiers en LF. Une skill qui écrit un chemin en dur écrit un chemin conteneur (`/opt/data/...`), jamais un chemin hôte.
