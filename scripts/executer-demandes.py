#!/usr/bin/env python3
"""Execute les demandes deposees par le tableau de bord.

Le tableau de bord tourne dans un AUTRE conteneur : il n'a ni la commande
`hermes`, ni la socket Docker, et il n'aura ni l'une ni l'autre. Il depose donc
un fichier ; ce script, lui, tourne dans le conteneur d'Hermes et le ramasse.

    tableau de bord  ->  decouverte/demandes/<horodatage>-<domaine>-<action>.json
    ce script        ->  chaque minute, lit, agit, deplace dans demandes/faites/

IL NE LANCE AUCUN RUN LUI-MEME. `trigger_job` ne fait que poser `next_run_at`
a maintenant : c'est l'ordonnanceur qui declenche, a son tic suivant. Un run de
decouverte dure de dix a quarante minutes — un script d'une minute qui
l'attendrait bloquerait la file entiere.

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


def _agir(action: str, domaine: str) -> str:
    """Rend une chaine vide si tout va bien, le probleme sinon."""
    from cron.jobs import resolve_job_ref, resume_job, trigger_job

    # `repropose` et `amorce` ont chacun leur job, qui porte le mode dans son
    # prompt et le modele du domaine. `run` et `resume` visent le job ordinaire.
    if action in ("repropose", "amorce"):
        nom_job = f"decouverte {domaine} {action}"
    else:
        nom_job = f"decouverte {domaine}"

    if resolve_job_ref(nom_job) is None:
        return f"aucun job nomme « {nom_job} »"

    try:
        if action == "resume":
            issue = resume_job(nom_job)
        else:
            # ATTENTION : `trigger_job` reveille un job en pause au passage —
            # il pose enabled=True et efface paused_at. Une recherche demandee
            # sur un domaine en pause le remet donc en service. Le tableau de
            # bord le dit avant de l'envoyer.
            issue = trigger_job(nom_job)
    except Exception as erreur:
        return f"{type(erreur).__name__} : {erreur}"

    return "" if issue else "le job n'a pas repondu"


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
