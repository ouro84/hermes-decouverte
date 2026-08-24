#!/usr/bin/env python3
"""Execute les demandes deposees par le tableau de bord.

Le tableau de bord tourne dans un AUTRE conteneur : il n'a ni la commande
`hermes`, ni la socket Docker, et il n'aura ni l'une ni l'autre. Il depose donc
un fichier ; ce script, lui, tourne dans le conteneur d'Hermes et le ramasse.

    tableau de bord  ->  decouverte/demandes/<horodatage>-<domaine>-<action>.json
    ce script, temps 1  ->  lit, pose le declenchement, deplace dans en-cours/
    ce script, temps 2  ->  verifie que le tir a eu lieu, deplace dans faites/

Le temps 2 existe parce que poser un declenchement et le voir aboutir sont deux
choses : la panne du 2026-08-24 tenait entierement dans cet ecart, et le script
annonçait « ok » sur quatre tirs qui n'ont jamais eu lieu.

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
EN_COURS = DEMANDES / "en-cours"   # declenchement pose, tir pas encore constate
FAITES = DEMANDES / "faites"
PLAFOND = 20          # au-dela, la file est engorgee : on le dit et on s'arrete
PATIENCE = 10         # passages a attendre que l'ordonnanceur regarde le job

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


def _derniere_execution(job_id: str) -> str | None:
    """L'identifiant du dernier essai d'execution du job, ou None.

    Une ligne y est ecrite pour tout job juge du, AVANT meme le claim et donc
    avant que le run ne commence (`cron/scheduler.py`, `_process_job`). C'est
    ce qui en fait le bon temoin : elle prouve que l'ordonnanceur a retenu le
    job, sans rien supposer de la duree du run — un run de decouverte dure
    quarante minutes, et `last_run_at` n'est ecrit qu'a la fin.
    """
    try:
        from cron.executions import latest_execution
        derniere = latest_execution(job_id)
    except Exception:
        return None
    return (derniere or {}).get("id")


def _nom_du_job(action: str, domaine: str) -> str:
    """`repropose` et `amorce` ont chacun leur job, qui porte le mode dans son
    prompt et le modele du domaine. `run` et `resume` visent le job ordinaire."""
    if action in ("repropose", "amorce"):
        return f"decouverte {domaine} {action}"
    return f"decouverte {domaine}"


def _agir(action: str, domaine: str) -> tuple[str, dict | None]:
    """Pose le declenchement.

    Rend `(souci, suivi)`. Un `souci` vide vaut « pose sans erreur », PAS « le
    run a eu lieu » : c'est `_verifier_les_tirs` qui le constate, au passage
    suivant, a partir de `suivi`. `suivi` vaut None quand il n'y a rien a
    verifier — un `resume` ne declenche aucun run, une erreur non plus.
    """
    from cron.jobs import get_job, resolve_job_ref, resume_job, trigger_job, update_job

    nom_job = _nom_du_job(action, domaine)
    job = resolve_job_ref(nom_job)
    if job is None:
        return f"aucun job nomme « {nom_job} »", None

    try:
        if action == "resume":
            issue = resume_job(nom_job)
            return ("" if issue else "le job n'a pas repondu"), None

        execution_avant = _derniere_execution(job["id"])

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
        return f"{type(erreur).__name__} : {erreur}", None

    if not issue:
        return "le job n'a pas repondu", None

    # Relecture : `update_job` peut rendre un job sans avoir garde notre
    # instant. Sans ce controle, on annoncerait « ok » sur un tir qui n'aura
    # pas lieu — la panne meme qu'on repare.
    if ancre is not None:
        relu = get_job(job["id"]) or {}
        if relu.get("next_run_at") != ancre:
            return (f"next_run_at non retenu : demande {ancre}, "
                    f"trouve {relu.get('next_run_at')!r}"), None

    return "", {
        "job_id": job["id"],
        "job_nom": nom_job,
        "ancre": ancre,
        "execution_avant": execution_avant,
        "passages": 0,
    }


def _etat_du_tir(suivi: dict) -> tuple[str, str]:
    """Rend `(etat, detail)`, ou etat vaut `tire`, `attente` ou `perdu`.

    Trois cas, et c'est l'ancre posee au temps 1 qui les separe :

    - une execution nouvelle est apparue      -> `tire`
    - l'ancre est encore la                   -> `attente`, l'ordonnanceur n'a
                                                 pas encore regarde ce job
    - l'ancre a bouge sans nouvelle execution -> `perdu`, il l'a regarde et ne
                                                 l'a pas retenu

    Le troisieme cas est exactement la panne du 2026-08-24 : l'ordonnanceur
    reancre sur l'horaire naturel et passe au suivant, en silence pour qui ne
    lit pas les logs.
    """
    from cron.jobs import get_job

    job = get_job(suivi["job_id"])
    if job is None:
        return "perdu", "le job a disparu"

    if _derniere_execution(suivi["job_id"]) != suivi.get("execution_avant"):
        return "tire", ""

    # Sans ancre — repli sur `trigger_job`, pour un horaire `interval` ou
    # `once` que la garde ne regarde pas — il n'y a pas de temoin a comparer :
    # on ne peut qu'attendre, et c'est PATIENCE qui borne cette attente.
    ancre = suivi.get("ancre")
    if ancre is None or job.get("next_run_at") == ancre:
        return "attente", ""

    return "perdu", (f"next_run_at est passe a {job.get('next_run_at')!r} "
                     f"sans qu'aucune execution ne soit enregistree")


def _classer(fichier: Path, demande: dict) -> None:
    """Ecrit le dossier dans faites/ et retire l'original."""
    FAITES.mkdir(parents=True, exist_ok=True)
    (FAITES / fichier.name).write_text(
        json.dumps(demande, ensure_ascii=False, indent=2), encoding="utf-8")
    fichier.unlink()


def _verifier_les_tirs() -> list[str]:
    """Temps 2 : constate, ou non, le tir des declenchements en attente."""
    if not EN_COURS.is_dir():
        return []

    problemes = []
    for fichier in sorted(EN_COURS.glob("*.json")):
        try:
            demande = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as erreur:
            problemes.append(f"{fichier.name} : suivi illisible ({erreur})")
            _classer(fichier, {"issue": f"suivi illisible ({erreur})"})
            continue

        suivi = demande.get("suivi") or {}
        if not suivi.get("job_id"):
            problemes.append(f"{fichier.name} : suivi sans job_id")
            demande["issue"] = "suivi sans job_id"
            _classer(fichier, demande)
            continue

        try:
            etat, detail = _etat_du_tir(suivi)
        except Exception as erreur:
            # On laisse le dossier en place : le passage suivant reessaiera.
            problemes.append(f"{fichier.name} : verification impossible "
                             f"({type(erreur).__name__} : {erreur})")
            continue

        if etat == "attente":
            suivi["passages"] = int(suivi.get("passages") or 0) + 1
            if suivi["passages"] < PATIENCE:
                demande["suivi"] = suivi
                fichier.write_text(
                    json.dumps(demande, ensure_ascii=False, indent=2),
                    encoding="utf-8")
                continue
            # Rien n'a bouge depuis PATIENCE passages : ce n'est plus de
            # l'attente, l'ordonnanceur ne tourne pas.
            souci = (f"« {suivi['job_nom']} » : aucune execution apres "
                     f"{suivi['passages']} passages — l'ordonnanceur n'a pas "
                     f"retenu le job, le ticker est peut-etre arrete")
        elif etat == "perdu":
            souci = f"« {suivi['job_nom']} » : declenchement perdu — {detail}"
        else:
            souci = ""

        demande["verifie_le"] = _maintenant()
        demande["issue"] = souci or "tire"
        demande["suivi"] = suivi
        if souci:
            problemes.append(f"{fichier.name} : {souci}")
        _classer(fichier, demande)

    return problemes


def _traiter_les_demandes(fichiers: list[Path]) -> list[str]:
    """Temps 1 : pose le declenchement de chaque demande nouvelle."""
    problemes = []
    for fichier in fichiers:
        try:
            demande = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as erreur:
            problemes.append(f"{fichier.name} : illisible ({erreur})")
            _classer(fichier, {"issue": f"illisible ({erreur})"})
            continue

        action = str(demande.get("action") or "")
        domaine = str(demande.get("domaine") or "")

        if action not in ACTIONS or not domaine:
            souci = f"demande incomprise : action={action!r} domaine={domaine!r}"
            suivi = None
        else:
            souci, suivi = _agir(action, domaine)

        demande["execute_le"] = _maintenant()

        if souci:
            problemes.append(f"{fichier.name} : {souci}")
            demande["issue"] = souci
            _classer(fichier, demande)
            continue

        if suivi is None:
            # Rien a verifier : un `resume` ne declenche aucun run.
            demande["issue"] = "ok"
            _classer(fichier, demande)
            continue

        demande["issue"] = "declenchement pose, tir a verifier"
        demande["suivi"] = suivi
        EN_COURS.mkdir(parents=True, exist_ok=True)
        (EN_COURS / fichier.name).write_text(
            json.dumps(demande, ensure_ascii=False, indent=2), encoding="utf-8")
        fichier.unlink()

    return problemes


def main() -> int:
    if not DEMANDES.is_dir():
        return 0

    problemes = _verifier_les_tirs()

    fichiers = sorted(DEMANDES.glob("*.json"))
    if len(fichiers) > PLAFOND:
        problemes.append(
            f"{len(fichiers)} demandes en attente : la file est engorgee, "
            f"je n'en traite que {PLAFOND}."
        )
        fichiers = fichiers[:PLAFOND]
    if fichiers:
        problemes += _traiter_les_demandes(fichiers)

    if problemes:
        print("Demandes du tableau de bord — problemes :")
        for probleme in problemes:
            print(f"  - {probleme}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
