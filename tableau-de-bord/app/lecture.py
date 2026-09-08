"""Lecture des sources du dispositif Decouverte.

Ce module ne fait que LIRE. Il ne cree aucun fichier, n'en modifie aucun, et
n'a aucun etat : tout est relu a chaque requete. Les catalogues font quelques
lignes, le cout est nul et il n'y a jamais de cache a invalider.

Trois invariants, chacun paye par une panne :

1. Les colonnes du catalogue se lisent PAR NOM, jamais par position. `mangas`
   porte `notes_axes` avant `score`, les autres l'inverse.
2. Une derniere ligne au mauvais nombre de champs est ignoree, pas une erreur :
   un run peut etre en train d'ajouter pendant la lecture.
3. Un YAML illisible ne fait pas tomber la page. Le domaine apparait en defaut,
   ce qui est precisement le service rendu.
"""

from __future__ import annotations

import html
import json
import os
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import markdown as md
import yaml

RACINE = Path(os.environ.get("RACINE_DECOUVERTE", "/opt/data"))

COLONNES_FIXES = ("date_ajout", "url", "score", "notes_axes",
                  "statut", "date_maj", "commentaire")

STATUTS = {
    "flux": ["proposee", "en-cours", "terminee", "abandonnee", "rejetee", "jamais"],
    "quete": ["proposee", "retenue", "ecartee", "jamais"],
}


def decouverte() -> Path:
    return RACINE / "decouverte"


# --------------------------------------------------------------------------
# Domaines
# --------------------------------------------------------------------------

@dataclass
class Domaine:
    nom: str
    erreur: str | None = None
    libelle: str = ""
    famille: str = ""
    famille_trouvee: bool = True
    archetype: str = "flux"
    libelle_candidat: str = "candidat"
    seuil: int = 0
    max_envoyes: int = 0
    regulation: str = "absorbe"
    stock_plafond: int = 0
    peremption_jours: int | None = None
    somme_poids: int = 0
    affichage: str = ""
    champs: list[str] = field(default_factory=list)
    libelle_frequence: str = ""
    crontab: str = ""
    modele: str | None = None
    # Nombre d'exemples declares dans `amorce.exemples`. Zero = pas de job
    # d'amorce cree pour ce domaine, donc pas de bouton a afficher.
    amorce_exemples: int = 0
    ajoute_le: float = 0.0

    @property
    def statuts(self) -> list[str]:
        return STATUTS.get(self.archetype, STATUTS["flux"])


def _entier(valeur, defaut: int = 0) -> int:
    try:
        return int(valeur)
    except (TypeError, ValueError):
        return defaut


def charger_domaines() -> list[Domaine]:
    """Liste les domaines deployes. Aucun registre : un YAML depose suffit."""
    dossier = decouverte() / "domaines"
    if not dossier.is_dir():
        return []

    domaines = []
    for fichier in sorted(dossier.glob("*.yaml")):
        domaines.append(_charger_domaine(fichier))
    return domaines


def _charger_domaine(fichier: Path) -> Domaine:
    nom = fichier.stem
    ajoute_le = fichier.stat().st_mtime

    try:
        brut = yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}
    except (yaml.YAMLError, OSError) as erreur:
        premiere_ligne = str(erreur).strip().splitlines()[0]
        return Domaine(nom=nom, libelle=nom, erreur=f"YAML illisible — {premiere_ligne}",
                       ajoute_le=ajoute_le)

    if not isinstance(brut, dict):
        return Domaine(nom=nom, libelle=nom, erreur="YAML illisible — racine inattendue",
                       ajoute_le=ajoute_le)

    axes = brut.get("axes")
    somme = 0
    if isinstance(axes, list):
        somme = sum(_entier(a.get("poids")) for a in axes if isinstance(a, dict))

    famille = str(brut.get("famille") or "")
    famille_trouvee = bool(famille) and (decouverte() / "familles" / f"{famille}.yaml").is_file()

    identite = brut.get("identite") or {}
    champs = [c.get("nom") for c in (identite.get("champs") or [])
              if isinstance(c, dict) and c.get("nom")]

    envoi = brut.get("envoi") or {}
    execution = brut.get("execution") or {}
    amorce = brut.get("amorce") or {}
    exemples = amorce.get("exemples") if isinstance(amorce, dict) else None

    peremption = brut.get("peremption_jours")
    peremption = None if peremption in (None, "", "null") else _entier(peremption, 0) or None

    return Domaine(
        nom=nom,
        libelle=str(brut.get("libelle") or nom),
        famille=famille,
        famille_trouvee=famille_trouvee,
        archetype=str(brut.get("archetype") or "flux"),
        libelle_candidat=str(brut.get("libelle_candidat") or "candidat"),
        seuil=_entier(envoi.get("seuil")),
        max_envoyes=_entier(envoi.get("max_candidats_envoyes")),
        regulation=str(envoi.get("regulation") or "absorbe"),
        stock_plafond=_entier(envoi.get("stock_plafond")),
        peremption_jours=peremption,
        somme_poids=somme,
        affichage=str(identite.get("affichage") or ""),
        champs=champs,
        libelle_frequence=str(execution.get("libelle_frequence") or ""),
        crontab=str(execution.get("crontab") or ""),
        amorce_exemples=len(exemples) if isinstance(exemples, list) else 0,
        modele=execution.get("modele"),
        ajoute_le=ajoute_le,
    )


# --------------------------------------------------------------------------
# Catalogues
# --------------------------------------------------------------------------

@dataclass
class Candidat:
    valeurs: dict[str, str]
    perime: bool = False

    def valeur(self, colonne: str) -> str:
        return self.valeurs.get(colonne, "")

    @property
    def url(self) -> str:
        return self.valeur("url")

    @property
    def statut(self) -> str:
        return self.valeur("statut") or "proposee"

    @property
    def commentaire(self) -> str:
        return self.valeur("commentaire")

    @property
    def date_ajout(self) -> str:
        return self.valeur("date_ajout")

    @property
    def score(self) -> int | None:
        try:
            return int(self.valeur("score"))
        except ValueError:
            return None

    @property
    def notes_axes(self) -> list[tuple[str, str]]:
        """`axe:note;axe:note` -> [(axe, note)]. Tolere les separateurs bavards."""
        brut = self.valeur("notes_axes")
        paires = []
        for morceau in brut.split(";"):
            morceau = morceau.strip()
            if not morceau or ":" not in morceau:
                continue
            axe, _, note = morceau.partition(":")
            paires.append((axe.strip(), note.strip()))
        return paires


@dataclass
class Catalogue:
    existe: bool = False
    colonnes: list[str] = field(default_factory=list)
    candidats: list[Candidat] = field(default_factory=list)
    lignes_ignorees: int = 0
    lignes_malformees: int = 0   # nombre de champs != nombre de colonnes

    def par_statut(self, statut: str) -> list[Candidat]:
        return [c for c in self.candidats if c.statut == statut]

    @property
    def en_attente(self) -> list[Candidat]:
        """Les `proposee` encore valables. Les perimes n'en font pas partie —
        c'est aussi ce que fait l'etape 3 du run pour calculer la regulation."""
        return [c for c in self.candidats if c.statut == "proposee" and not c.perime]

    @property
    def perimes(self) -> list[Candidat]:
        return [c for c in self.candidats if c.statut == "proposee" and c.perime]

    @property
    def meilleur_en_attente(self) -> int | None:
        scores = [c.score for c in self.en_attente if c.score is not None]
        return max(scores) if scores else None


def _est_perime(date_ajout: str, peremption_jours: int | None, aujourdhui: date) -> bool:
    if not peremption_jours or not date_ajout:
        return False
    try:
        pose = datetime.strptime(date_ajout.strip(), "%Y-%m-%d").date()
    except ValueError:
        return False
    return (aujourdhui - pose).days > peremption_jours


def lire_catalogue(domaine: Domaine, aujourdhui: date | None = None) -> Catalogue:
    fichier = decouverte() / domaine.nom / "catalogue.tsv"
    if not fichier.is_file():
        return Catalogue(existe=False)

    aujourdhui = aujourdhui or date.today()

    try:
        lignes_brutes = fichier.read_text(encoding="utf-8").splitlines()
    except OSError:
        return Catalogue(existe=False)

    utiles = [l for l in lignes_brutes if l.strip() and not l.startswith("#")]
    if not utiles:
        return Catalogue(existe=True)

    colonnes = utiles[0].split("\t")
    catalogue = Catalogue(existe=True, colonnes=colonnes)

    for ligne in utiles[1:]:
        champs = ligne.split("\t")
        if len(champs) != len(colonnes):
            # Compte a part des lignes ignorees : celles-ci sont bien lues,
            # mais elles ne sont pas MODIFIABLES tant que leur nombre de
            # champs n'a pas ete normalise. `sante.py` en alerte.
            catalogue.lignes_malformees += 1
            if len(champs) < 3:
                # Une ligne de moins de trois champs est une ligne a demi
                # ecrite : un run est peut-etre en train de l'ajouter, on
                # l'ignore plutot que d'afficher n'importe quoi.
                #
                # La DERNIERE ligne du fichier beneficiait du meme doute
                # jusqu'au 2026-09-08, au motif qu'un ajout pouvait etre en
                # cours. Le prix en etait trop lourd : la derniere ligne mal
                # comptee devenait invisible ici — donc irreparable, puisque
                # reparer passait par une modification de statut. Un candidat
                # par domaine disparaissait ainsi pour de bon, constate sur
                # `carriere` et `voitures`. La reparation est desormais le
                # travail de `scripts/normaliser-catalogues.py`, qui n'a pas
                # besoin qu'on voie la ligne pour la corriger : on affiche.
                catalogue.lignes_ignorees += 1
                continue
            champs = (champs + [""] * len(colonnes))[:len(colonnes)]

        valeurs = dict(zip(colonnes, champs))
        candidat = Candidat(valeurs=valeurs)
        candidat.perime = _est_perime(candidat.date_ajout, domaine.peremption_jours, aujourdhui)
        catalogue.candidats.append(candidat)

    return catalogue


def afficher(domaine: Domaine, candidat: Candidat) -> str:
    """Compose le nom du candidat selon `identite.affichage` du domaine.

    Deux formes, pas une troisieme : un nom de champ nu, ou un gabarit dont
    chaque `{champ}` est remplace par sa valeur.
    """
    modele = domaine.affichage
    if not modele:
        return candidat.url or "(sans nom)"

    if "{" in modele:
        rendu = re.sub(r"\{(\w+)\}", lambda m: candidat.valeur(m.group(1)), modele)
        rendu = re.sub(r"\s*—\s*(?=—|$)", "", rendu).strip(" —·-")
        return rendu or candidat.url or "(sans nom)"

    return candidat.valeur(modele) or candidat.url or "(sans nom)"


# --------------------------------------------------------------------------
# Jobs du cron natif
# --------------------------------------------------------------------------

def lire_jobs() -> dict[str, dict]:
    """`cron/jobs.json` indexe par nom de job. Vide si illisible : l'absence
    de job est justement ce que la page doit savoir signaler."""
    fichier = RACINE / "cron" / "jobs.json"
    try:
        brut = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}

    jobs = brut.get("jobs") if isinstance(brut, dict) else brut
    if not isinstance(jobs, list):
        return {}

    return {str(j.get("name")): j for j in jobs if isinstance(j, dict) and j.get("name")}


def job_du_domaine(jobs: dict[str, dict], domaine: Domaine) -> dict | None:
    return jobs.get(f"decouverte {domaine.nom}")


# --------------------------------------------------------------------------
# Temoin de quete close
# --------------------------------------------------------------------------

def temoin_dormant(domaine: Domaine) -> str | None:
    fichier = decouverte() / domaine.nom / "dormant"
    if not fichier.is_file():
        return None
    try:
        return fichier.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


# --------------------------------------------------------------------------
# Fiches, extraites des envois
# --------------------------------------------------------------------------

@dataclass
class Fiche:
    titre: str
    corps_html: str
    envoi: str
    date_envoi: str


_SOURCE = re.compile(r"\[source\]\((?P<url>[^)]+)\)")
_HREF_SUR = re.compile(r'href="(?!https?://)[^"]*"')

# Tout lien qui survit a `_HREF_SUR` est externe : il sort du tableau de bord.
# On l'ouvre donc dans un onglet neuf, pour ne pas perdre la page d'arbitrage
# en cours -- filtres, tri et fiches depliees compris, que rien ne restaure.
# `noopener` va avec `target` : sans lui, la page ouverte accede a
# `window.opener` et peut rediriger celle-ci. Le contenu vient de pages web
# relevees par l'agent, il n'a pas a etre traite comme de confiance.
_LIEN_EXTERNE = re.compile(r'<a (?=[^>]*href="https?://)')


def _en_html(markdown_brut: str) -> str:
    """Le contenu vient de pages web relevees par l'agent : on echappe d'abord,
    on rend ensuite, on ne laisse passer que des liens http(s), et on les fait
    tous s'ouvrir dans un onglet neuf."""
    echappe = html.escape(markdown_brut, quote=False)
    rendu = md.markdown(echappe, extensions=["nl2br"])
    sur = _HREF_SUR.sub('href="#"', rendu)
    return _LIEN_EXTERNE.sub('<a target="_blank" rel="noopener noreferrer" ', sur)


_HORODATAGE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:-(\d{2})(\d{2}))?")


def _date_envoi(suffixe: str) -> str:
    """`2026-08-23-1300-rattrapage` -> `23/08 13:00`. Les envois d'avant le
    nommage horodate n'ont que la date, et le reste peut etre n'importe quoi."""
    trouve = _HORODATAGE.match(suffixe)
    if not trouve:
        return suffixe
    _, mois, jour, heure, minute = trouve.groups()
    return f"{jour}/{mois}" + (f" {heure}:{minute}" if heure else "")


def _fichiers_envois() -> list[Path]:
    sortie = RACINE / "out" / "decouverte"
    fichiers = list(sortie.glob("*.md")) + list((sortie / "envoyes").glob("*.md"))
    return sorted(fichiers)


def fiches_du_domaine(domaine: Domaine) -> dict[str, Fiche]:
    """Indexe par url. Une fiche est une section `## …` d'un envoi, reperee par
    le `[source](url)` qu'elle porte."""
    prefixe = f"decouverte-{domaine.nom}-"
    index: dict[str, Fiche] = {}

    for fichier in _fichiers_envois():
        if not fichier.name.startswith(prefixe):
            continue
        try:
            texte = fichier.read_text(encoding="utf-8")
        except OSError:
            continue

        date_envoi = _date_envoi(fichier.stem[len(prefixe):])

        for bloc in texte.split("\n## ")[1:]:
            titre, _, corps = bloc.partition("\n")
            trouve = _SOURCE.search(bloc)
            if not trouve:
                continue
            url = trouve.group("url").strip()
            index[url] = Fiche(
                titre=titre.strip().strip("#").strip(),
                corps_html=_en_html(corps.strip()),
                envoi=fichier.name,
                date_envoi=date_envoi,
            )

    return index
