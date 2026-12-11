<p align="center">
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/licence-PolyForm%20Noncommercial-blue" alt="Licence PolyForm Noncommercial 1.0.0"></a>
</p>

# Hermès Découverte

Hermès Découverte est une découverte assistée : à intervalle régulier, un agent cherche des candidats dans un domaine (des mangas, des voitures, des offres d'emploi), les note contre un profil de goûts et ne t'envoie par mail que les meilleurs. Tes retours servent ensuite à ajuster les poids de la notation.

La mécanique est la même pour tous les domaines. Seuls les fichiers de configuration changent : un nouveau domaine coûte une interview, pas du code. Le dépôt contient cette mécanique, écrite sous forme de skills pour l'agent Hermès, et la configuration réelle de son auteur.

## Ce que fait la découverte

- Un profil à trois niveaux. Le profil porte ce qui vaut quel que soit le domaine (langues, temps disponible). La famille porte ce qui vaut pour une classe de domaines (`fiction-narrative`, `voitures-familiales`...). Le domaine porte le reste : axes, sources, identité des candidats, fréquence. Un domaine appartient à une seule famille, et le niveau le plus spécifique l'emporte.
- Des candidats notés par axes pondérés. Chaque axe est noté de 0 à 5, les poids d'un domaine somment à 100, et le score final est sur 100. Un candidat sous le seuil n'est jamais envoyé. Une affinité libre, jugée sur un paragraphe de texte, peut compléter les axes dans une part plafonnée, et ne suffit jamais seule à franchir le seuil.
- Des contraintes éliminatoires, les bornes, qui écartent un candidat avant la notation (budget, distance, langue disponible...). Elles s'écrivent toutes sous la même forme : une mesure, un `min` ou un `max`, une unité ou une échelle.
- Un catalogue par domaine, une ligne par candidat déjà vu. Tout candidat au catalogue est écarté des runs suivants. L'agent n'y fait que des ajouts, et tu fais évoluer les statuts toi-même.
- Un envoi par mail : au plus quelques fiches par run (pitch, ce qui colle, ce qui coince, disponibilité, score).
- Un bilan, lancé à la demande : il lit tes statuts et les notes par axe, propose un diff de poids justifié, et n'écrit qu'après ton accord. Il refuse de proposer un ajustement sous huit statuts posés.

Deux archétypes de domaine existent :

- `flux` : une découverte perpétuelle, où l'on consomme (mangas, jeux vidéo). Les suites d'un candidat déjà suivi sont détectées à part.
- `quete` : une décision unique. Dès qu'un candidat est retenu, le domaine devient dormant : le job continue de partir, mais le run s'arrête après deux lectures de fichier (voiture, poste).

Hermès est l'agent qui exécute les skills de ce dépôt. Son cron natif déclenche un run par domaine, avec son propre modèle et son propre prompt (ADR 0009).

## Contenu du dépôt

```text
config/            profil, familles et domaines : la configuration de l'auteur
gabarits/          formes de référence d'un domaine, d'une famille, d'un catalogue
skills/decouverte/ les trois skills de Hermès et le gabarit du mail
scripts/           les scripts qui tournent sur le NAS, sans modèle
deploiement/       le déployeur et le créateur de jobs
tableau-de-bord/   l'application web (FastAPI) servie depuis le NAS
docs/adr/          les décisions d'architecture
```

- `config/` : `profil.yaml`, quatre familles et six domaines en service au dernier état documenté. Ce sont les fichiers de l'auteur : remplace-les par les tiens (voir plus bas).
- `skills/decouverte/` : `decouverte` (le run périodique, avec ses modes `repropose` et `amorce`), `decouverte-setup` (l'interview qui écrit la configuration à partir des gabarits) et `decouverte-bilan` (l'ajustement des poids).
- `scripts/` : `poster-decouverte.py` envoie les envois par mail, `executer-demandes.py` ramasse les demandes du tableau de bord, `normaliser-catalogues.py` remet au bon nombre de champs les lignes de catalogue mal écrites.
- `deploiement/` : `deployer.py` envoie les skills, la configuration, les scripts et le tableau de bord ; `creer-jobs.py` crée les jobs du cron natif, un par domaine.
- `tableau-de-bord/` : une page d'état de santé du dispositif et une vue par domaine, où tu changes les statuts et lances des actions (chercher maintenant, re-proposer les candidats en sommeil). L'interface s'appelle « Dashboard Découverte ».

## Prérequis

Le dépôt est conçu pour l'installation de son auteur, sans paquet ni installeur. Il suppose :

- un agent Hermès ([Hermes Agent](https://github.com/NousResearch/hermes-agent)) qui tourne dans un conteneur Docker sur un NAS QNAP, avec son cron natif (ADR 0004, 0009) ;
- un poste Windows pour déployer : les skills y entrent d'abord dans le profil Hermès local, que `hermes-sync` publie vers le NAS ;
- Python 3, `ssh` et `scp` sur ce poste, avec un accès SSH au NAS. `deployer.py` écrit en dur l'alias et la clé de connexion de l'auteur : adapte-les à ton installation ;
- Docker et Docker Compose sur le NAS pour le tableau de bord (port 50009) ;
- un compte d'envoi SMTP distinct du compte de lecture, dont les identifiants sont dans le `.env` d'Hermès : le script d'envoi refuse d'envoyer depuis le compte de lecture ;
- un modèle accessible à Hermès. L'auteur utilise OpenRouter en palier gratuit, avec une chaîne de repli, et un modèle non entraînant pour les domaines qui décrivent des données identifiantes (ADR 0002, 0011).

Sans ce montage, tu peux lire les skills, les gabarits et les ADR, ou t'en inspirer pour le tien.

## Démarrage

Aucune version n'est publiée : tu travailles depuis le dépôt cloné.

1. Remplace la configuration. Les fichiers de `config/` sont ceux de l'auteur, ne les déploie pas tels quels. Lance l'interview `decouverte-setup` depuis le dépôt : elle copie `gabarits/domaine.yaml` et `gabarits/famille.yaml`, pose ses questions, propose des axes pondérés à amender et n'écrit rien sans ton accord.
2. Essaie sans rien risquer. Après `python deploiement/deployer.py --skills-seulement`, une skill lancée depuis le poste tourne en régime d'essai : elle cherche, note et produit son envoi suffixé `-essai`, mais n'écrit pas au catalogue du NAS (ADR 0010).
3. Déploie, en commençant par une simulation :

```sh
python deploiement/deployer.py --simulation
python deploiement/deployer.py                    # skills, configuration, scripts et jobs
python deploiement/deployer.py --tableau          # le tableau de bord
python deploiement/deployer.py --rapatrier        # descend les catalogues, pour le bilan
```

Un job déjà présent n'est pas recréé. Pour changer l'horaire ou le modèle d'un domaine, supprime le job avec `hermes cron remove <id>`, puis relance le déploiement.

4. Si un domaine déclare des candidats déjà vus (bloc `amorce`), le mode `amorce` les note et les porte au catalogue avec ton verdict. C'est la mémoire de départ qui débloque le bilan (ADR 0013).

## Documentation

- [CONTEXT.md](./CONTEXT.md) : le glossaire du projet (profil, famille, candidat, axe, borne, catalogue...).
- [docs/adr/](./docs/adr/) : les treize décisions d'architecture et leurs raisons.
- [CHANGELOG.md](./CHANGELOG.md) : le journal des livraisons.
- [CLAUDE.md](./CLAUDE.md) et [AGENTS.md](./AGENTS.md) : les notes de travail du dépôt pour les agents de code. Elles décrivent les conventions, les pièges rencontrés et les contraintes des skills, avec des détails propres à l'installation de l'auteur.

## Avertissement

C'est un projet perso, publié tel qu'il tourne chez son auteur. Il n'a ni tests automatisés ni CI.

Le modèle global utilisé est gratuit, donc potentiellement entraînant : ce qui passe par l'agent peut nourrir un jeu d'entraînement tiers. L'auteur l'accepte pour des goûts de lecture (ADR 0002) et garde les données identifiantes hors du profil commun (ADR 0011).

Les skills sont écrites pour un modèle faible : phrases courtes, déroulé numéroté, aucune étape qui exige du code inline. Un run de cron n'a personne devant l'écran pour approuver une commande, donc aucune skill n'en lance (AGENTS.md).

## Licence

[PolyForm Noncommercial 1.0.0](LICENSE.md) : tu peux utiliser, modifier et partager le code à des fins non commerciales. Toute utilisation commerciale est interdite.
