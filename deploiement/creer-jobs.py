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

import json
import subprocess
import sys
from pathlib import Path

import yaml

DOMAINES = Path("/opt/data/decouverte/domaines")
# Les jobs, y compris ceux en pause. `hermes cron list` ne montre que les
# actifs : voir `jobs_existants`.
JOBS_JSON = Path("/opt/data/cron/jobs.json")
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

# Le normalisateur des catalogues. Sans modele, et c'est tout son objet : le
# nombre de champs d'une ligne est ecrit par le modele et il derape, trois fois
# releve, et la parade en prose dans la skill a echoue deux fois de suite. Le
# comptage sort donc du run et devient du code.
#
# Minute 50 : les runs partent a l'heure ronde et durent une quarantaine de
# minutes, le normalisateur passe donc derriere eux. Il saute de lui-meme tout
# catalogue touche depuis moins d'un quart d'heure, pour ne jamais reecrire un
# fichier qu'un run est en train d'allonger.
NOM_NORMALISATION = "decouverte normalisation"
CRONTAB_NORMALISATION = "50 * * * *"
SCRIPT_NORMALISATION = "normaliser-catalogues.py"

# Deux jobs de plus par domaine : la re-proposition et l'amorce.
#
# Leur horaire est le 29 fevrier a 3 h : une date valide que croniter accepte,
# et qui ne revient qu'une annee sur quatre. Ces jobs n'existent donc en
# pratique que pour etre declenches a la main, tout en portant le modele du
# domaine — ce qui compte pour `carriere`, dont l'ADR 0011 exige un modele
# non entrainant. Les deux alternatives ont ete ecartees : `hermes -z` ignore
# `-m` et serait reparti sur le modele global gratuit, et un job en pause ne
# reste pas en pause puisque `trigger_job` le reveille au passage.
CRONTAB_MANUEL = "0 3 29 2 *"

# Les deux variantes du run, declenchables a la main. La cle est le suffixe
# du nom du job ET le `mode=` insere dans le prompt : les deux se lisent au
# meme endroit, ils ne peuvent pas diverger.
VARIANTES = {
    "repropose": "re-proposition",
    "amorce": "amorce du catalogue",
}


def jobs_existants() -> set[str]:
    """Les noms des jobs deja crees, PAUSES COMPRIS.

    La source est `cron/jobs.json`, pas la sortie de `hermes cron list` : cette
    derniere n'affiche que les jobs actifs. Constate le 2026-09-08, et ce n'est
    pas benin — `decouverte webtoons` etait en pause depuis la veille, donc
    invisible, donc juge absent, donc RECREE. Le domaine s'est retrouve avec
    deux jobs, un en pause et un actif, et il repartait le lundi suivant alors
    qu'Arnaud l'avait arrete. Un deploiement de routine defaisait une decision.

    Repli sur `hermes cron list` si le fichier est illisible, en le disant :
    mieux vaut un controle incomplet et annonce que pas de controle.
    """
    fichier = JOBS_JSON
    try:
        contenu = json.loads(fichier.read_text(encoding="utf-8"))
        jobs = contenu.get("jobs", contenu) if isinstance(contenu, dict) else contenu
        if isinstance(jobs, dict):
            jobs = list(jobs.values())
        return {job.get("name", "") for job in jobs if isinstance(job, dict)}
    except (OSError, ValueError, AttributeError) as erreur:
        print(f"  ! {fichier} illisible ({erreur}) : repli sur `hermes cron list`, "
              f"les jobs en pause n'y figurent pas")

    issue = subprocess.run(
        ["hermes", "cron", "list"], capture_output=True, text=True
    )
    if issue.returncode != 0:
        print(f"  ! `hermes cron list` a echoue : {issue.stderr.strip()}")
        return set()
    return {ligne.split("Name:", 1)[1].strip()
            for ligne in issue.stdout.splitlines() if "Name:" in ligne}


def job_present(deja: set[str], nom: str) -> bool:
    """Vrai si ce nom de job existe deja, au caractere pres.

    C'etait une recherche de sous-chaine jusqu'au 2026-09-08, avec la garde
    qu'elle imposait : « decouverte mangas » est une sous-chaine de
    « decouverte mangas repropose », et le job du domaine passait pour present
    des qu'une variante existait. Comparer des noms entiers retire le piege au
    lieu de le contourner.
    """
    return nom in deja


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


def creer_variante(domaine: str, execution: dict, mode: str) -> bool:
    """Cree un job declenchable a la main pour un `mode=` du run.

    Meme prompt que le run normal, plus le mode. La skill `decouverte` lit
    `mode=repropose` (rouvrir les candidats en sommeil) ou `mode=amorce` (noter
    les candidats deja vus declares par le domaine et les porter au catalogue).
    """
    prompt = (execution.get("prompt") or "").strip()
    if not prompt:
        return False

    prompt = prompt.replace(f"domaine={domaine}", f"domaine={domaine} mode={mode}", 1)

    argv = [
        "hermes", "cron", "create", CRONTAB_MANUEL, prompt,
        "--name", f"{PREFIXE_NOM} {domaine} {mode}",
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
        print(f"  ! {domaine} : {VARIANTES[mode]} non creee -- {issue.stderr.strip()}")
        return False

    print(f"  + {domaine} : {VARIANTES[mode]} creee, declenchable a la main")
    return True


def creer_ramasseur(deja: set[str]) -> bool:
    """Cree le job qui ramasse les demandes du tableau de bord."""
    if job_present(deja, NOM_DEMANDES):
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


def creer_normalisateur(deja: set[str]) -> bool:
    """Cree le job qui ramene les lignes de catalogue au bon nombre de champs."""
    if job_present(deja, NOM_NORMALISATION):
        print("  = normalisation : job deja present, inchange")
        return False

    argv = [
        "hermes", "cron", "create", CRONTAB_NORMALISATION,
        "--name", NOM_NORMALISATION,
        "--script", SCRIPT_NORMALISATION,
        "--no-agent",
        "--deliver", "local",
    ]
    issue = subprocess.run(argv, capture_output=True, text=True)
    if issue.returncode != 0:
        print(f"  ! normalisation : creation echouee -- {issue.stderr.strip()}")
        return False

    print(f"  + normalisation : job cree, horaire {CRONTAB_NORMALISATION}")
    return True


def creer_posteur(deja: set[str]) -> bool:
    """Cree le job unique qui poste les envois. Rend True s'il a ete cree."""
    if job_present(deja, NOM_POSTEUR):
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

        if job_present(deja, f"{PREFIXE_NOM} {domaine}"):
            print(f"  = {domaine} : job deja present, inchange")
        elif creer(domaine, execution):
            crees += 1

        # L'amorce n'a de job que si le domaine declare des exemples : un job
        # dont le run s'arrete aussitot ne vaut pas la place qu'il prend dans
        # la liste.
        exemples = ((config.get("amorce") or {}).get("exemples")) or []

        for mode in VARIANTES:
            if mode == "amorce" and not exemples:
                continue
            if job_present(deja, f"{PREFIXE_NOM} {domaine} {mode}"):
                print(f"  = {domaine} : {VARIANTES[mode]} deja presente, inchangee")
            elif creer_variante(domaine, execution, mode):
                crees += 1

    if creer_ramasseur(deja):
        crees += 1

    if creer_posteur(deja):
        crees += 1

    if creer_normalisateur(deja):
        crees += 1

    print(f"{crees} job(s) cree(s) sur {len(fichiers)} domaine(s), "
          f"posteur et normalisation compris.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
