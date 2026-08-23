"""Tableau de bord Decouverte — routes.

Deux ecrans : l'accueil, qui est un etat de sante du dispositif, et la vue d'un
domaine, ou l'on arbitre.

Rien n'est mis en cache et rien n'est garde en memoire : les catalogues font
quelques lignes, tout est relu a chaque requete. C'est ce qui fait qu'un
domaine deploye apparait au chargement suivant, sans registre ni redemarrage.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import Body, FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException

from . import ecriture, lecture, sante

ICI = Path(__file__).parent

application = FastAPI(title="Panneau Decouverte", docs_url=None, redoc_url=None)
application.mount("/statique", StaticFiles(directory=ICI / "statique"), name="statique")

gabarits = Jinja2Templates(directory=str(ICI / "gabarits"))

ORDRES_ACCUEIL = {
    "alpha": "Alphabétique",
    "gravite": "Gravité",
    "dernier": "Dernier run",
    "ajout": "Ajout",
}

ORDRES_CANDIDATS = {
    "score": "Score ↓",
    "date": "Proposé le ↓",
    "nom": "Nom A→Z",
}


def _vues() -> list[sante.Vue]:
    jobs = lecture.lire_jobs()
    vues = []
    for domaine in lecture.charger_domaines():
        catalogue = lecture.lire_catalogue(domaine)
        vues.append(sante.evaluer(
            domaine=domaine,
            catalogue=catalogue,
            job=lecture.job_du_domaine(jobs, domaine),
            dormant=lecture.temoin_dormant(domaine),
        ))
    return vues


def _dernier_run(vue: sante.Vue) -> float:
    """Horodatage du dernier run, 0 si le domaine n'a jamais tourne."""
    moment = sante.instant((vue.job or {}).get("last_run_at"))
    return moment.timestamp() if moment else 0.0


def _trier_accueil(vues: list[sante.Vue], ordre: str) -> list[sante.Vue]:
    """L'ordre par defaut est alphabetique, deliberement : il ne doit pas
    changer d'un jour a l'autre. La gravite reste a un clic."""
    if ordre == "gravite":
        return sorted(vues, key=lambda v: (v.rang, v.domaine.nom))
    if ordre == "dernier":
        return sorted(vues, key=lambda v: (-_dernier_run(v), v.domaine.nom))
    if ordre == "ajout":
        return sorted(vues, key=lambda v: (-v.domaine.ajoute_le, v.domaine.nom))
    return sorted(vues, key=lambda v: v.domaine.nom)


@application.get("/", response_class=HTMLResponse)
def accueil(requete: Request, ordre: str = "alpha"):
    ordre = ordre if ordre in ORDRES_ACCUEIL else "alpha"
    vues = _vues()
    return gabarits.TemplateResponse(requete, "accueil.html", {
        "vues": _trier_accueil(vues, ordre),
        "resume": sante.resume(vues),
        "ordre": ordre,
        "ordres": ORDRES_ACCUEIL,
    })


def _trier_candidats(candidats: list[lecture.Candidat], ordre: str,
                     domaine: lecture.Domaine) -> list[lecture.Candidat]:
    """Les perimes passent toujours en fin de liste, quel que soit le tri :
    un poste mort a 84 ne doit pas remonter au-dessus d'un vivant a 79."""
    if ordre == "date":
        cle = lambda c: (c.perime, c.date_ajout == "", _inverse_date(c.date_ajout))
    elif ordre == "nom":
        cle = lambda c: (c.perime, lecture.afficher(domaine, c).lower())
    else:
        cle = lambda c: (c.perime, -(c.score if c.score is not None else -1))
    return sorted(candidats, key=cle)


def _inverse_date(valeur: str) -> str:
    """Tri decroissant sur une date ISO, sans conversion : on inverse l'ordre
    lexicographique en complementant chaque chiffre."""
    return "".join(str(9 - int(c)) if c.isdigit() else c for c in valeur)


@application.get("/d/{nom}", response_class=HTMLResponse)
def vue_domaine(requete: Request, nom: str, statut: str = "proposee",
                ordre: str = "score"):
    jobs = lecture.lire_jobs()
    domaine = next((d for d in lecture.charger_domaines() if d.nom == nom), None)
    if domaine is None:
        raise HTTPException(status_code=404, detail=f"Domaine inconnu : {nom}")

    catalogue = lecture.lire_catalogue(domaine)
    vue = sante.evaluer(
        domaine=domaine,
        catalogue=catalogue,
        job=lecture.job_du_domaine(jobs, domaine),
        dormant=lecture.temoin_dormant(domaine),
    )

    comptes = {s: len([c for c in catalogue.candidats
                       if c.statut == s and not (s == "proposee" and c.perime)])
               for s in domaine.statuts}
    comptes["perimes"] = len(catalogue.perimes)

    if statut == "perimes":
        candidats = catalogue.perimes
    elif statut in domaine.statuts:
        candidats = [c for c in catalogue.candidats
                     if c.statut == statut and not (statut == "proposee" and c.perime)]
    else:
        statut = "proposee"
        candidats = catalogue.en_attente

    ordre = ordre if ordre in ORDRES_CANDIDATS else "score"
    candidats = _trier_candidats(candidats, ordre, domaine)

    fiches = lecture.fiches_du_domaine(domaine)

    job = lecture.job_du_domaine(jobs, domaine)
    en_pause = bool(job and (job.get("paused_at") or job.get("enabled") is False))
    # Les statuts en sommeil sont ceux que `mode=repropose` rouvre (glossaire).
    en_sommeil = sum(1 for c in catalogue.candidats
                     if c.statut in ("rejetee", "abandonnee", "ecartee"))

    return gabarits.TemplateResponse(requete, "domaine.html", {
        "vue": vue,
        "domaine": domaine,
        "catalogue": catalogue,
        "candidats": candidats,
        "fiches": fiches,
        "comptes": comptes,
        "statut": statut,
        "ordre": ordre,
        "ordres": ORDRES_CANDIDATS,
        "afficher": lecture.afficher,
        "cle": ecriture.cle,
        "en_pause": en_pause,
        "en_sommeil": en_sommeil,
    })


@application.post("/d/{nom}/candidat")
def modifier_candidat(nom: str, corps: dict = Body(...)):
    """Le seul point d'ecriture de l'application. Trois champs, pas un de plus."""
    domaine = next((d for d in lecture.charger_domaines() if d.nom == nom), None)
    if domaine is None:
        raise HTTPException(status_code=404, detail=f"Domaine inconnu : {nom}")

    cle_visee = str(corps.get("cle") or "")
    if not cle_visee:
        return JSONResponse({"erreur": "Candidat non identifié."}, status_code=400)

    statut = corps.get("statut")
    commentaire = corps.get("commentaire")
    confirme = bool(corps.get("confirme"))

    try:
        resultat = ecriture.modifier(
            domaine=domaine,
            cle_visee=cle_visee,
            statut=str(statut) if statut is not None else None,
            commentaire=str(commentaire) if commentaire is not None else None,
            confirme=confirme,
        )
    except ecriture.Refus as refus:
        # 409 : la demande est comprise, mais elle demande une confirmation ou
        # elle est arrivee trop tard. Le message est affichable tel quel.
        return JSONResponse({"erreur": str(refus)}, status_code=409)

    return JSONResponse(resultat)


@application.post("/d/{nom}/action")
def action_domaine(nom: str, corps: dict = Body(...)):
    """Chercher maintenant, re-proposer, reprendre le job, reveiller une quete.

    Les trois premieres passent par la file de demandes : le tableau de bord
    n'a ni `hermes` ni la socket Docker. Le reveil, lui, ne touche que des
    fichiers de ce volume — il se fait ici, tout de suite.
    """
    domaine = next((d for d in lecture.charger_domaines() if d.nom == nom), None)
    if domaine is None:
        raise HTTPException(status_code=404, detail=f"Domaine inconnu : {nom}")

    action = str(corps.get("action") or "")

    try:
        if action == "reveiller":
            resultat = ecriture.reveiller(domaine)
        else:
            resultat = ecriture.deposer_demande(domaine, action)
    except ecriture.Refus as refus:
        return JSONResponse({"erreur": str(refus)}, status_code=409)

    return JSONResponse(resultat)


@application.exception_handler(HTTPException)
def erreur(requete: Request, exception: HTTPException):
    return gabarits.TemplateResponse(requete, "erreur.html", {
        "code": exception.status_code,
        "detail": exception.detail,
    }, status_code=exception.status_code)
