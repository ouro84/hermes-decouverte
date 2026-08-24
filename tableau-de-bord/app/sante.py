"""Les controles de sante d'un domaine.

Un controle par regle, chacun testable seul. Le principe de la page : le
SILENCE est l'etat normal. Un domaine sain n'a pas de phrase de diagnostic,
seulement ses mesures — c'est ce qui rend une anomalie visible sans lire.

Trois niveaux :
  critique  le domaine ne produira rien
  alerte    il tourne, mais quelque chose se degrade
  repos     information, pas anomalie (dormant, jamais tourne)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .lecture import Candidat, Catalogue, Domaine


def _fuseau():
    """`python:3.12-slim` n'embarque pas la base des fuseaux — le paquet
    `tzdata` la fournit. S'il manque quand meme, on tombe sur le fuseau du
    systeme plutot que de refuser de demarrer : une heure affichee de travers
    vaut mieux qu'une page blanche."""
    try:
        return ZoneInfo("Europe/Paris")
    except (ZoneInfoNotFoundError, KeyError):
        return datetime.now().astimezone().tzinfo or timezone.utc


PARIS = _fuseau()

RANG = {"critique": 0, "alerte": 1, "repos": 2, "": 3}
CLASSE_TEMOIN = {"critique": "t-critique", "alerte": "t-alerte",
                 "repos": "t-repos", "": "t-calme"}


@dataclass
class Mesure:
    intitule: str
    valeur: str
    classe: str = ""


@dataclass
class Vue:
    domaine: Domaine
    catalogue: Catalogue
    niveau: str = ""
    temoin: str = "en service"
    diagnostic: str = ""
    mesures: list[Mesure] = field(default_factory=list)
    frequence: str = ""
    quota: int = 0
    dormant: str | None = None
    job: dict | None = None

    @property
    def classe_temoin(self) -> str:
        return CLASSE_TEMOIN[self.niveau]

    @property
    def rang(self) -> int:
        return RANG[self.niveau]


# --------------------------------------------------------------------------
# Utilitaires
# --------------------------------------------------------------------------

def instant(valeur) -> datetime | None:
    if not valeur:
        return None
    try:
        moment = datetime.fromisoformat(str(valeur))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=PARIS)


def _court(valeur) -> str:
    moment = instant(valeur)
    return moment.astimezone(PARIS).strftime("%d/%m %H:%M") if moment else "—"


def quota_du_prochain_run(domaine: Domaine, catalogue: Catalogue) -> int:
    """Le meme calcul que l'etape 3 du run, aux memes regles.
    Les perimes ne comptent pas dans le stock en attente."""
    attente = len(catalogue.en_attente)
    if domaine.regulation == "reduit":
        return max(domaine.max_envoyes - attente, 0)
    if domaine.regulation == "saute":
        if domaine.stock_plafond and attente >= domaine.stock_plafond:
            return 0
    return domaine.max_envoyes


# --------------------------------------------------------------------------
# Les controles, du plus grave au plus anodin
# --------------------------------------------------------------------------

def _critique(domaine: Domaine, job: dict | None) -> tuple[str, str] | None:
    if domaine.erreur:
        return "yaml illisible", (
            f"{domaine.erreur}. Le run s'arretera avant de chercher quoi que ce soit."
        )

    if domaine.somme_poids != 100:
        return f"poids {domaine.somme_poids}", (
            f"La somme des poids fait {domaine.somme_poids}, pas 100. Le run s'arretera "
            f"a l'etape 1 sans rien chercher."
        )

    if not domaine.famille:
        return "sans famille", (
            "Le YAML ne declare pas de `famille`. Le niveau 2 ne sera jamais charge : "
            "bornes, preferences et affinite libre disparaissent en silence."
        )

    if not domaine.famille_trouvee:
        return "famille absente", (
            f"La famille `{domaine.famille}` n'existe pas dans `familles/`. "
            f"Le niveau 2 ne sera jamais charge."
        )

    if job is None:
        return "sans job", (
            "Aucun job dans le cron. Le domaine est deploye mais rien ne le declenchera — "
            "son deploiement n'est pas alle au bout."
        )

    if job.get("paused_at") or job.get("enabled") is False:
        motif = job.get("paused_reason") or "motif non renseigne"
        return "en pause", f"Job en pause. Motif : {motif}. Aucun run ne partira tant qu'il n'est pas repris."

    if job.get("last_status") not in (None, "", "ok") or job.get("failure_streak"):
        detail = job.get("last_error") or job.get("last_status") or "cause inconnue"
        serie = job.get("failure_streak") or 1
        return "en echec", (
            f"Le dernier run a echoue ({serie} d'affilee) — {detail}."
        )

    return None


def _alerte(domaine: Domaine, catalogue: Catalogue, job: dict | None,
            quota: int, maintenant: datetime) -> tuple[str, str] | None:
    attente = len(catalogue.en_attente)
    perimes = len(catalogue.perimes)

    # En premier : c'est la seule alerte qui dise « tu ne peux pas arbitrer ».
    # Le nombre de champs d'une ligne est ecrit par le modele et il derape —
    # une tabulation finale de trop, ou `date_maj` et `commentaire` jamais
    # ecrits. La lecture le rattrape en silence, d'ou cette alerte : sans
    # elle, rien ne le disait avant un refus d'ecriture.
    if catalogue.lignes_malformees:
        detail = (
            f"{catalogue.lignes_malformees} ligne(s) n'ont pas le nombre de colonnes "
            f"de l'en-tete ({len(catalogue.colonnes)}). Elles s'affichent quand meme, "
            f"et changer leur statut les repare une par une."
        )
        if catalogue.lignes_ignorees == 1:
            detail += (
                " Et l'une d'elles n'est pas lue du tout : la derniere ligne malformee "
                "est tenue pour un ajout en cours, donc ce candidat est invisible ici — "
                "et il ne peut pas se reparer par une modification de statut."
            )
        elif catalogue.lignes_ignorees:
            detail += (
                f" Et {catalogue.lignes_ignorees} d'entre elles ne sont pas lues du tout : "
                f"ces candidats sont invisibles ici, et ne peuvent pas se reparer par une "
                f"modification de statut."
            )
        return "champs en trop ou en moins", detail

    if domaine.regulation in ("reduit", "saute") and quota == 0:
        return "quota 0", (
            f"Le prochain run n'enverra rien. Regulation `{domaine.regulation}` : "
            f"{attente} candidats attendent, le quota tombe a zero tant qu'ils ne sont "
            f"pas traites."
        )

    if perimes and perimes > attente:
        return "perimes", (
            f"{perimes} propositions sur {perimes + attente} sont perimees. "
            f"La liste d'arbitrage se remplit de candidats morts."
        )

    prochain = instant(job.get("next_run_at")) if job else None
    if prochain and prochain < maintenant:
        return "run en retard", (
            f"Le run etait attendu le {_court(job.get('next_run_at'))} et n'est pas parti. "
            f"Le planificateur ne l'a pas declenche."
        )

    if not catalogue.existe and job and job.get("last_run_at"):
        return "sans catalogue", (
            "Le job a deja tourne mais aucun catalogue n'existe. Le run n'a rien ecrit, "
            "ou il tournait en regime essai."
        )

    return None


def _repos(domaine: Domaine, catalogue: Catalogue, job: dict | None,
           dormant: str | None) -> tuple[str, str] | None:
    if dormant is not None:
        detail = dormant.replace("\t", " · ") if dormant else "temoin sans detail"
        return "dormant", (
            f"Quete close — {detail}. Le run se neutralise en deux lectures ; "
            f"le catalogue reste consultable."
        )

    # Une quete gagnee mais pas encore close : Arnaud a pose `retenue`, le run
    # n'est pas repasse. Sans cette ligne, la page dirait « en service » alors
    # que la decision est prise — le tableau de bord doit dire ou en est le
    # dispositif, pas seulement ce qu'il fera.
    retenus = catalogue.par_statut("retenue")
    if domaine.archetype == "quete" and retenus:
        return "quete gagnee", (
            f"Retenu le {retenus[0].valeur('date_maj') or retenus[0].date_ajout}. "
            f"Le prochain run deposera le temoin et le domaine cessera de chercher — "
            f"la cloture appartient au run, pas au tableau de bord."
        )

    if not catalogue.existe:
        return "jamais tourne", (
            "Deploye, job cree, aucun run encore. Le catalogue naitra au premier passage."
        )

    return None


# --------------------------------------------------------------------------
# Composition
# --------------------------------------------------------------------------

def _mesures(domaine: Domaine, catalogue: Catalogue, job: dict | None,
             quota: int, niveau: str, dormant: str | None) -> list[Mesure]:
    attente = len(catalogue.en_attente)
    perimes = len(catalogue.perimes)
    meilleur = catalogue.meilleur_en_attente

    if dormant is not None:
        retenus = catalogue.par_statut("retenue")
        return [
            Mesure("Retenu", retenus[0].date_ajout if retenus else "—"),
            Mesure("Examines", str(len(catalogue.candidats))),
            Mesure("Meilleur", str(meilleur) if meilleur is not None else "—",
                   "" if meilleur is not None else "vide"),
            Mesure("Prochain", "neutralise", "petit vide"),
        ]

    seconde = (Mesure("Perimes", str(perimes), "nul") if perimes
               else Mesure("Quota", f"{quota} / {domaine.max_envoyes}",
                           "nul" if quota == 0 else ""))

    if job and job.get("next_run_at") and niveau != "critique":
        derniere = Mesure("Prochain", _court(job.get("next_run_at")), "petit")
    elif job and job.get("last_run_at"):
        derniere = Mesure("Dernier run", _court(job.get("last_run_at")), "petit")
    else:
        derniere = Mesure("Prochain", "—", "petit vide")

    return [
        Mesure("En attente", str(attente) if catalogue.existe else "—",
               "" if catalogue.existe else "vide"),
        seconde,
        Mesure("Meilleur", str(meilleur) if meilleur is not None else "—",
               "" if meilleur is not None else "vide"),
        derniere,
    ]


def evaluer(domaine: Domaine, catalogue: Catalogue, job: dict | None,
            dormant: str | None, maintenant: datetime | None = None) -> Vue:
    maintenant = maintenant or datetime.now(PARIS)
    quota = quota_du_prochain_run(domaine, catalogue)

    niveau, temoin, diagnostic = "", "en service", ""

    trouve = _critique(domaine, job)
    if trouve:
        niveau, (temoin, diagnostic) = "critique", trouve
    else:
        trouve = _repos(domaine, catalogue, job, dormant)
        if trouve:
            niveau, (temoin, diagnostic) = "repos", trouve
        else:
            trouve = _alerte(domaine, catalogue, job, quota, maintenant)
            if trouve:
                niveau, (temoin, diagnostic) = "alerte", trouve

    frequence = domaine.libelle_frequence or domaine.crontab or "sans horaire"
    if niveau == "critique" and temoin == "sans job":
        frequence = f"{frequence} — job absent"

    return Vue(
        domaine=domaine,
        catalogue=catalogue,
        niveau=niveau,
        temoin=temoin,
        diagnostic=diagnostic,
        mesures=_mesures(domaine, catalogue, job, quota, niveau, dormant),
        frequence=frequence,
        quota=quota,
        dormant=dormant,
        job=job,
    )


def resume(vues: list[Vue]) -> dict:
    """La ligne du bandeau : ce qu'on veut savoir avant de lire les cartes."""
    prochains = [(v.job.get("next_run_at"), v.domaine.nom) for v in vues
                 if v.job and v.job.get("next_run_at") and v.niveau != "repos"]
    prochains = sorted((p for p in prochains if instant(p[0])), key=lambda p: instant(p[0]))

    return {
        "total": len(vues),
        "critiques": sum(1 for v in vues if v.niveau == "critique"),
        "alertes": sum(1 for v in vues if v.niveau == "alerte"),
        "dormants": sum(1 for v in vues if v.dormant is not None),
        "prochain_domaine": prochains[0][1] if prochains else None,
        "prochain_moment": _court(prochains[0][0]) if prochains else None,
    }
