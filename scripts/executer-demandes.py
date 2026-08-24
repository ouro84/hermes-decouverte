#!/usr/bin/env python3
"""Execute les demandes deposees par le tableau de bord.

Le tableau de bord tourne dans un AUTRE conteneur : il n'a ni la commande
`hermes`, ni la socket Docker, et il n'aura ni l'une ni l'autre. Il depose donc
un fichier ; ce script, lui, tourne dans le conteneur d'Hermes et le ramasse.

    tableau de bord  ->  decouverte/demandes/<horodatage>-<domaine>-<action>.json
    ce script        ->  chaque minute, lit, agit, deplace dans demandes/faites/

IL NE LANCE AUCUN RUN LUI-MEME. Il pose seulement `next_run_at` dans le passe ;
c'est l'ordonnanceur qui declenche, a son tic suivant. Un run de decouverte dure
de dix a quarante minutes — un script d'une minute qui l'attendrait bloquerait la
file entiere.

Cet instant n'est PAS « maintenant », et c'est tout l'objet de `_ancre` :
`trigger_job` posait maintenant, et l'ordonnanceur d'Hermes refuse desormais un
`next_run_at` qui n'est pas une occurrence exacte de l'expression cron du job.

Ordonnancement : job du cron natif, en mode --no-agent --script (ADR 0009).

    hermes cron create "* * * * *" --no-agent --script executer-demandes.py

Sortie vide quand tout va bien : le mode --no-agent la traite comme un silence.
Ce qui s'affiche ici part donc par mail, et seul un probleme merite ca.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, "/opt/hermes")

DEMANDES = Path("/opt/data/decouverte/demandes")
FAITES = DEMANDES / "faites"
PLAFOND = 20          # au-dela, la file est engorgee : on le dit et on s'arrete

ACTIONS = ("run", "repropose", "amorce", "resume")


def _maintenant() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _maintenant_localise():
    """L'heure courante d'Hermes, avec son fuseau.

    `_hermes_now` est prive : s'il disparait, l'heure systeme fait l'affaire —
    le conteneur et Hermes partagent Europe/Paris.
    """
    try:
        from cron.jobs import _hermes_now
        return _hermes_now()
    except Exception:
        return datetime.now().astimezone()


def _ancre(job: dict) -> str | None:
    """L'occurrence la plus recente de l'expression cron du job, ou None.

    POURQUOI. `trigger_job` pose `next_run_at = maintenant`, a la seconde pres.
    Depuis le garde-fou anti-derive d'Hermes (`_cron_next_run_matches_expr`
    dans cron/jobs.py), un `next_run_at` qui n'est pas une occurrence exacte de
    l'expression du job est tenu pour une edition sauvage de jobs.json :
    l'ordonnanceur reancre sur l'horaire naturel et passe au suivant SANS TIRER,
    en journalisant « re-anchoring ... without firing ». `trigger_job` rend
    quand meme l'objet job, donc l'appelant croit avoir reussi. Les quatre
    demandes du 2026-08-24 sont mortes la, en annoncant « ok ».

    LA PARADE. On pose l'occurrence PRECEDENTE, qui satisfait la garde par
    construction. L'ordonnanceur tombe alors dans la branche suivante — celle
    du run manque — et tire une fois, tout de suite, avant de reancrer sur
    l'horaire naturel.

    Rend None quand on ne sait pas calculer : l'appelant retombe sur
    `trigger_job`, qui reste correct pour les horaires `interval` et `once`,
    que la garde ne regarde pas.
    """
    schedule = job.get("schedule")
    if not isinstance(schedule, dict) or schedule.get("kind") != "cron":
        return None

    expr = schedule.get("expr")
    if not expr:
        return None

    try:
        from croniter import croniter
        return croniter(str(expr), _maintenant_localise()).get_prev(datetime).isoformat()
    except Exception:
        return None


def _agir(action: str, domaine: str) -> str:
    """Rend une chaine vide si tout va bien, le probleme sinon."""
    from cron.jobs import get_job, resolve_job_ref, resume_job, trigger_job, update_job

    # `repropose` et `amorce` ont chacun leur job, qui porte le mode dans son
    # prompt et le modele du domaine. `run` et `resume` visent le job ordinaire.
    if action in ("repropose", "amorce"):
        nom_job = f"decouverte {domaine} {action}"
    else:
        nom_job = f"decouverte {domaine}"

    job = resolve_job_ref(nom_job)
    if job is None:
        return f"aucun job nomme « {nom_job} »"

    try:
        if action == "resume":
            issue = resume_job(nom_job)
            return "" if issue else "le job n'a pas repondu"

        # ATTENTION : reveiller un job en pause est un effet de bord assume —
        # enabled=True et paused_at efface. Une recherche demandee sur un
        # domaine en pause le remet donc en service. Le tableau de bord le dit
        # avant de l'envoyer. C'est le comportement de `trigger_job`, qu'on
        # reproduit ici a l'identique, au `next_run_at` pres.
        ancre = _ancre(job)
        if ancre is None:
            issue = trigger_job(nom_job)
        else:
            issue = update_job(job["id"], {
                "enabled": True,
                "state": "scheduled",
                "paused_at": None,
                "paused_reason": None,
                "next_run_at": ancre,
            })
    except Exception as erreur:
        return f"{type(erreur).__name__} : {erreur}"

    if not issue:
        return "le job n'a pas repondu"

    # Relecture : `update_job` peut rendre un job sans avoir garde notre
    # instant. Sans ce controle, on annoncerait « ok » sur un tir qui n'aura
    # pas lieu — la panne meme qu'on repare.
    if ancre is not None:
        relu = get_job(job["id"]) or {}
        if relu.get("next_run_at") != ancre:
            return (f"next_run_at non retenu : demande {ancre}, "
                    f"trouve {relu.get('next_run_at')!r}")

    return ""


def main() -> int:
    if not DEMANDES.is_dir():
        return 0

    fichiers = sorted(DEMANDES.glob("*.json"))
    if not fichiers:
        return 0

    FAITES.mkdir(parents=True, exist_ok=True)
    problemes = []

    if len(fichiers) > PLAFOND:
        problemes.append(
            f"{len(fichiers)} demandes en attente : la file est engorgee, "
            f"je n'en traite que {PLAFOND}."
        )
        fichiers = fichiers[:PLAFOND]

    for fichier in fichiers:
        try:
            demande = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as erreur:
            problemes.append(f"{fichier.name} : illisible ({erreur})")
            fichier.rename(FAITES / fichier.name)
            continue

        action = str(demande.get("action") or "")
        domaine = str(demande.get("domaine") or "")

        if action not in ACTIONS or not domaine:
            souci = f"demande incomprise : action={action!r} domaine={domaine!r}"
        else:
            souci = _agir(action, domaine)

        demande["execute_le"] = _maintenant()
        demande["issue"] = souci or "ok"

        if souci:
            problemes.append(f"{fichier.name} : {souci}")

        (FAITES / fichier.name).write_text(
            json.dumps(demande, ensure_ascii=False, indent=2), encoding="utf-8")
        fichier.unlink()

    if problemes:
        print("Demandes du tableau de bord — problemes :")
        for probleme in problemes:
            print(f"  - {probleme}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
