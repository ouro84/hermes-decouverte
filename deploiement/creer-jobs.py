#!/usr/bin/env python3
"""Cree ou met a jour les jobs du cron natif d'Hermes, un par domaine.

S'execute DANS le conteneur, ou python3 et pyyaml sont disponibles et ou la
commande `hermes` existe. Appele par deploiement/deployer.py :

    docker exec -u 1000:100 hermes python3 /opt/data/local/bin/creer-jobs.py

Pourquoi un script plutot qu'une commande ssh : le prompt maitre d'un domaine
contient des apostrophes et des accents, et le faire traverser
ssh -> docker exec -> hermes en shell demande un echappement a trois etages
qui casse au premier apostrophe. Ici, subprocess recoit une liste d'arguments :
aucun shell, aucun echappement.

Il vit sous local/, user-owned, jamais emporte par la distribution de profil --
meme emplacement que hermes-mail-recap.py.

Idempotence : un job dont le nom existe deja n'est pas recree. Pour changer
l'horaire ou le modele d'un domaine, supprimer le job puis relancer :

    hermes cron remove <id>
"""

import subprocess
import sys
from pathlib import Path

import yaml

DOMAINES = Path("/opt/data/decouverte/domaines")
PREFIXE_NOM = "decouverte"

# Le posteur : un seul job pour tous les domaines. `--no-agent` fait tourner le
# script seul, sans modele -- il n'y a rien a rediger, la skill l'a deja fait.
# Sortie vide = silence, donc un passage sans envoi ne notifie rien.
NOM_POSTEUR = "decouverte mise a la poste"
CRONTAB_POSTEUR = "0 * * * *"
SCRIPT_POSTEUR = "poster-decouverte.py"

# Le ramasseur des demandes du tableau de bord. Chaque minute, sans modele :
# il ne fait que poser `next_run_at`, l'ordonnanceur declenche.
NOM_DEMANDES = "decouverte demandes"
CRONTAB_DEMANDES = "* * * * *"
SCRIPT_DEMANDES = "executer-demandes.py"

# Un second job par domaine, pour la re-proposition.
#
# Son horaire est le 29 fevrier a 3 h : une date valide que croniter accepte,
# et qui ne revient qu'une annee sur quatre. Le job n'existe donc en pratique
# que pour etre declenche a la main, tout en portant le modele du domaine —
# ce qui compte pour `carriere`, dont l'ADR 0011 exige un modele non
# entrainant. Les deux alternatives ont ete ecartees : `hermes -z` ignore
# `-m` et serait reparti sur le modele global gratuit, et un job en pause ne
# reste pas en pause puisque `trigger_job` le reveille au passage.
CRONTAB_REPROPOSE = "0 3 29 2 *"


def jobs_existants() -> str:
    """Sortie brute de `hermes cron list`, ou une chaine vide si l'appel echoue."""
    issue = subprocess.run(
        ["hermes", "cron", "list"], capture_output=True, text=True
    )
    if issue.returncode != 0:
        print(f"  ! `hermes cron list` a echoue : {issue.stderr.strip()}")
        return ""
    return issue.stdout


def creer(domaine: str, execution: dict) -> bool:
    """Cree le job d'un domaine. Rend True si un job a ete cree."""
    crontab = execution.get("crontab")
    prompt = (execution.get("prompt") or "").strip()

    if not crontab:
        print(f"  ! {domaine} : pas de `execution.crontab`, ignore")
        return False
    if not prompt:
        print(f"  ! {domaine} : pas de `execution.prompt`, ignore")
        return False

    argv = [
        "hermes", "cron", "create", crontab, prompt,
        "--name", f"{PREFIXE_NOM} {domaine}",
        "--skill", "decouverte",
        # local : le run ecrit son envoi dans out/decouverte/ et n'envoie rien
        # lui-meme. La mise a la poste est le travail d'un script separe.
        "--deliver", "local",
    ]

    modele = execution.get("modele")
    if modele:
        argv += ["--model", modele]
    fournisseur = execution.get("fournisseur")
    if fournisseur:
        argv += ["--provider", fournisseur]
    effort = execution.get("effort")
    if effort:
        argv += ["--reasoning-effort", effort]

    issue = subprocess.run(argv, capture_output=True, text=True)
    if issue.returncode != 0:
        print(f"  ! {domaine} : creation echouee -- {issue.stderr.strip()}")
        return False

    print(f"  + {domaine} : job cree, horaire {crontab}"
          + (f", modele {modele}" if modele else "")
          + (f", effort {effort}" if effort else ""))
    return True


def creer_repropose(domaine: str, execution: dict) -> bool:
    """Cree le job de re-proposition d'un domaine. Rend True s'il a ete cree."""
    prompt = (execution.get("prompt") or "").strip()
    if not prompt:
        return False

    # Meme prompt que le run normal, plus le mode. La skill lit `mode=repropose`
    # et rouvre les candidats en sommeil au lieu d'en chercher de nouveaux.
    prompt = prompt.replace(f"domaine={domaine}", f"domaine={domaine} mode=repropose", 1)

    argv = [
        "hermes", "cron", "create", CRONTAB_REPROPOSE, prompt,
        "--name", f"{PREFIXE_NOM} {domaine} repropose",
        "--skill", "decouverte",
        "--deliver", "local",
    ]

    modele = execution.get("modele")
    if modele:
        argv += ["--model", modele]
    fournisseur = execution.get("fournisseur")
    if fournisseur:
        argv += ["--provider", fournisseur]
    effort = execution.get("effort")
    if effort:
        argv += ["--reasoning-effort", effort]

    issue = subprocess.run(argv, capture_output=True, text=True)
    if issue.returncode != 0:
        print(f"  ! {domaine} : re-proposition non creee -- {issue.stderr.strip()}")
        return False

    print(f"  + {domaine} : job de re-proposition cree, declenchable a la main")
    return True


def creer_ramasseur(deja: str) -> bool:
    """Cree le job qui ramasse les demandes du tableau de bord."""
    if NOM_DEMANDES in deja:
        print("  = demandes : job deja present, inchange")
        return False

    argv = [
        "hermes", "cron", "create", CRONTAB_DEMANDES,
        "--name", NOM_DEMANDES,
        "--script", SCRIPT_DEMANDES,
        "--no-agent",
        "--deliver", "local",
    ]
    issue = subprocess.run(argv, capture_output=True, text=True)
    if issue.returncode != 0:
        print(f"  ! demandes : creation echouee -- {issue.stderr.strip()}")
        return False

    print(f"  + demandes : job cree, horaire {CRONTAB_DEMANDES}")
    return True


def creer_posteur(deja: str) -> bool:
    """Cree le job unique qui poste les envois. Rend True s'il a ete cree."""
    if NOM_POSTEUR in deja:
        print(f"  = posteur : job deja present, inchange")
        return False

    argv = [
        "hermes", "cron", "create", CRONTAB_POSTEUR,
        "--name", NOM_POSTEUR,
        "--script", SCRIPT_POSTEUR,
        "--no-agent",
        "--deliver", "local",
    ]
    issue = subprocess.run(argv, capture_output=True, text=True)
    if issue.returncode != 0:
        print(f"  ! posteur : creation echouee -- {issue.stderr.strip()}")
        return False

    print(f"  + posteur : job cree, horaire {CRONTAB_POSTEUR}")
    return True


def main() -> int:
    if not DOMAINES.is_dir():
        print(f"Repertoire introuvable : {DOMAINES}")
        return 1

    fichiers = sorted(DOMAINES.glob("*.yaml"))
    if not fichiers:
        print(f"Aucun domaine dans {DOMAINES}")
        return 1

    deja = jobs_existants()
    crees = 0

    for fichier in fichiers:
        domaine = fichier.stem
        try:
            config = yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as erreur:
            print(f"  ! {domaine} : YAML illisible -- {erreur}")
            continue

        execution = config.get("execution") or {}

        if f"{PREFIXE_NOM} {domaine}" in deja:
            print(f"  = {domaine} : job deja present, inchange")
        elif creer(domaine, execution):
            crees += 1

        if f"{PREFIXE_NOM} {domaine} repropose" in deja:
            print(f"  = {domaine} : re-proposition deja presente, inchangee")
        elif creer_repropose(domaine, execution):
            crees += 1

    if creer_ramasseur(deja):
        crees += 1

    if creer_posteur(deja):
        crees += 1

    print(f"{crees} job(s) cree(s) sur {len(fichiers)} domaine(s), posteur compris.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
