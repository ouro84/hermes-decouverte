#!/usr/bin/env python3
"""Deploiement de Hermes Decouverte.

Remplace `deployer.ps1`, retire le 2026-08-22. Le script PowerShell etait
correct mais inlancable en pratique : aucun modele n'a su l'appeler seul, et
ses parametres a tirets ne survivent pas a un shell autre que PowerShell.
Python passe partout, et `python deploiement/deployer.py` s'appelle sans
ceremonie.

Trois sauts, volontairement dans le meme script : un deploiement en plusieurs
commandes dont une manuelle est un deploiement fait a moitie un soir sur deux
(ADR 0004).

  Saut 1  depot -> profil Hermes du poste   (%LOCALAPPDATA%\\hermes\\skills)
          C'est ce profil que hermes-sync publie vers le NAS, par un clone git
          que le NAS tire a son propre rythme. La tache planifiee s'en charge ;
          ce script ne l'appelle pas. Si un job part avant que le NAS ait tire,
          il tourne avec l'ancienne skill : voir --skills-nas.

  Saut 2  depot -> NAS par scp              (data/decouverte/)
          La configuration seulement. L'etat (catalogue, envois) reste sur le
          NAS et ne redescend jamais.

  Saut 3  scripts d'execution + jobs du cron natif          (ADR 0009)
          scripts/*.py -> data/scripts/, puis le bloc `execution` de chaque
          domaine devient un job. Idempotent : un job deja present n'est PAS
          recree, et donc pas mis a jour. Changer un horaire ou un modele
          demande de supprimer le job puis de relancer :
              hermes cron remove <id>

POSTE SEULEMENT — les sauts 1 et 1 bis ecrivent dans le profil Hermes de la
machine locale. Hors Windows ils sont sautes, avec un mot dans la sortie : la
source de verite est un depot git qui n'existe que sur le poste, et le NAS n'a
donc rien a deployer depuis chez lui. C'est une dette connue, pas un oubli.

L'utilisateur SSH `arnaud` est uid 1000 / gid 100, ce qui coincide avec l'uid
du conteneur : les fichiers deposes sont directement lisibles par Hermes, sans
chown.

Usage :
    python deploiement/deployer.py                  les trois sauts
    python deploiement/deployer.py --skills-seulement
    python deploiement/deployer.py --config-seulement
    python deploiement/deployer.py --skills-nas     porte les skills par scp,
                                                    sans attendre la synchro
    python deploiement/deployer.py --simulation     montre sans rien ecrire
    python deploiement/deployer.py --rapatrier      descend les catalogues
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

# --- Reperes -----------------------------------------------------------------
DEPOT = Path(__file__).resolve().parent.parent

NAS_ALIAS = "nas-hermes"
NAS_PORT = "222"
# L'alias ne declare PAS d'IdentityFile : sans -i, ssh essaie les cles par
# defaut, echoue, bascule sur le mot de passe et RESTE BLOQUE a attendre une
# saisie que personne ne fera. BatchMode=yes garantit qu'un probleme
# d'authentification echoue vite au lieu de suspendre le deploiement.
NAS_KEY = Path.home() / ".ssh" / "id_ed25519_qnap"
SSH_OPTS = ["-i", str(NAS_KEY), "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]

NAS_DATA = "/share/CACHEDEV1_DATA/Container/hermes/data"
NAS_DECOUV = f"{NAS_DATA}/decouverte"
NAS_SKILLS = f"{NAS_DATA}/skills/decouverte"
NAS_LOCAL_BIN = f"{NAS_DATA}/local/bin"   # user-owned, jamais distribue
NAS_SCRIPTS = f"{NAS_DATA}/scripts"       # la ou le cron natif resout --script

# Les scripts d'execution portes sur le NAS, NOMMES UN PAR UN.
#
# Un `scripts/*.py` envoyait tout ce qui trainait dans le repertoire. Le
# 2026-08-24, un `analyze_mangas.py` ecrit par une session de travail s'est
# retrouve sur le NAS, ou rien ne le reclamait : inoffensif faute de job qui
# l'appelle, mais personne ne l'aurait remarque. Un deploiement ne devine pas
# ce qu'il transporte.
SCRIPTS_RUNTIME = ("poster-decouverte.py", "executer-demandes.py",
                   "normaliser-catalogues.py")
NAS_TABLEAU = f"{NAS_DATA}/local/tableau-de-bord"

# Chemins vus DEPUIS LE CONTENEUR : /opt/data y est le montage de NAS_DATA.
# Les chemins hotes ci-dessus servent a scp ; celui-ci a docker exec. Confondre
# les deux donne un "No such file or directory" sur un fichier pourtant depose.
CONTENEUR_LOCAL_BIN = "/opt/data/local/bin"

# `docker` n'est pas dans le PATH du shell SSH de QTS.
NAS_DOCKER = "/share/CACHEDEV1_DATA/.qpkg/container-station/bin/docker"

SUR_WINDOWS = platform.system() == "Windows"
PROFIL_LOCAL = Path(os.environ.get("LOCALAPPDATA", "")) / "hermes" if SUR_WINDOWS else None


def etape(texte):
    print(f"\n== {texte}")


def info(texte):
    print(f"   {texte}")


def souci(texte):
    print(f"   {texte}")


class Echec(Exception):
    """Une etape a echoue. Le deploiement s'arrete et le dit."""


def lancer(argv, quoi, tolerant=False):
    """Execute une commande sans passer par un shell : aucun echappement.

    `encoding` explicite : sans lui, Python decode avec le codec de la console
    Windows (cp1252) et la sortie d'un `docker build` le fait tomber en
    UnicodeDecodeError avant meme qu'on ait pu lire le resultat.
    """
    issue = subprocess.run(argv, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if issue.returncode != 0 and not tolerant:
        detail = (issue.stderr or issue.stdout).strip()
        raise Echec(f"{quoi} : code {issue.returncode}\n   {detail}")
    return issue


def ssh(commande, quoi, tolerant=False):
    return lancer(["ssh", *SSH_OPTS, "-p", NAS_PORT, NAS_ALIAS, commande], quoi, tolerant)


def scp(sources, cible, quoi, tolerant=False, recursif=False):
    sources = [str(s) for s in sources]
    recursion = ["-r"] if recursif else []
    return lancer(["scp", *SSH_OPTS, *recursion, "-P", NAS_PORT, *sources,
                   f"{NAS_ALIAS}:{cible}"], quoi, tolerant)


def domaines():
    noms = sorted(p.stem for p in (DEPOT / "config" / "domaines").glob("*.yaml"))
    if not noms:
        raise Echec("Aucun domaine dans config/domaines/.")
    return noms


def copie_atomique(src: Path, dst: Path):
    """La destination existe A TOUT INSTANT, dans l'ancien etat ou le nouveau.

    Un rm suivi d'un cp laisserait une fenetre ou hermes-sync verrait les
    skills disparues, et publierait leur disparition.
    """
    tmp = dst.with_name(dst.name + ".tmp")
    old = dst.with_name(dst.name + ".old")
    for chemin in (tmp, old):
        shutil.rmtree(chemin, ignore_errors=True)
    shutil.copytree(src, tmp)
    if dst.exists():
        dst.rename(old)
    tmp.rename(dst)
    shutil.rmtree(old, ignore_errors=True)


# --- Saut 1 : depot -> profil Hermes du poste --------------------------------
def deployer_skills(simulation):
    etape("Saut 1 - skills vers le profil Hermes du poste")
    if not SUR_WINDOWS:
        souci("hors Windows : saute. Le profil Hermes du poste n'existe pas ici.")
        return

    src = DEPOT / "skills" / "decouverte"
    dst = PROFIL_LOCAL / "skills" / "decouverte"
    if not src.is_dir():
        raise Echec(f"Source introuvable : {src}")
    if not PROFIL_LOCAL.is_dir():
        raise Echec(f"Profil Hermes introuvable : {PROFIL_LOCAL}")

    for skill in sorted(p.name for p in src.iterdir() if p.is_dir()):
        info(f"skill : {skill}")

    if simulation:
        info(f"-> {dst} (simule)")
        return

    copie_atomique(src, dst)
    info(f"-> {dst}")
    souci("hermes-sync publiera ces skills a sa prochaine passe, et le NAS les")
    souci("tirera a la sienne. Pour un job imminent : --skills-nas.")


# --- Saut 1 bis : la meme configuration, cote poste ---------------------------
# La skill resout sa racine a l'execution (ADR 0010) : sur le poste elle
# travaille sous %LOCALAPPDATA%\hermes, en REGIME ESSAI - elle produit un envoi
# mais n'ecrit pas dans le catalogue. Sans cette copie, un appel depuis le poste
# ne trouverait aucune configuration et s'arreterait.
def deployer_config_locale(simulation):
    etape("Saut 1 bis - configuration vers le profil Hermes du poste")
    if not SUR_WINDOWS:
        souci("hors Windows : saute.")
        return

    config = DEPOT / "config"
    dst = PROFIL_LOCAL / "decouverte"
    noms = domaines()
    info("domaines : " + ", ".join(noms))

    if simulation:
        info(f"-> {dst} (simule)")
        return

    for repertoire in [dst / "familles", dst / "domaines",
                       PROFIL_LOCAL / "out" / "decouverte",
                       *(dst / n for n in noms)]:
        repertoire.mkdir(parents=True, exist_ok=True)

    shutil.copy2(config / "profil.yaml", dst / "profil.yaml")
    for niveau in ("familles", "domaines"):
        for fichier in (config / niveau).glob("*.yaml"):
            shutil.copy2(fichier, dst / niveau / fichier.name)

    info(f"-> {dst}")


# --- Saut 2 : depot -> NAS ----------------------------------------------------
def deployer_config(simulation):
    etape("Saut 2 - configuration vers le NAS")

    config = DEPOT / "config"
    if not config.is_dir():
        raise Echec(f"Configuration introuvable : {config}")

    noms = domaines()
    info("domaines : " + ", ".join(noms))

    # Un repertoire d'etat par domaine, plus le repertoire de sortie. Crees ici
    # parce que l'agent n'a pas a fabriquer d'arborescence : il ecrit dans des
    # chemins qui existent, sinon il echoue et le dit.
    a_creer = [f"{NAS_DECOUV}/familles", f"{NAS_DECOUV}/domaines",
               f"{NAS_DATA}/out/decouverte", *(f"{NAS_DECOUV}/{n}" for n in noms)]
    mkdir = "mkdir -p " + " ".join(f"'{c}'" for c in a_creer)

    if simulation:
        info(f"ssh : {mkdir}")
        info(f"scp : config/profil.yaml, familles/*, domaines/* -> {NAS_DECOUV}/")
        return

    ssh(mkdir, "Creation des repertoires")
    scp([config / "profil.yaml"], f"{NAS_DECOUV}/", "Envoi de profil.yaml")
    scp(sorted((config / "familles").glob("*.yaml")), f"{NAS_DECOUV}/familles/",
        "Envoi des familles")
    scp(sorted((config / "domaines").glob("*.yaml")), f"{NAS_DECOUV}/domaines/",
        "Envoi des domaines")
    info(f"-> {NAS_DECOUV}/")


# --- Saut 2 bis : les skills par scp, sans attendre la synchro ----------------
# hermes-sync publie dans un clone git ; le NAS le tire sur son propre cycle.
# Constate le 2026-08-22 : publication du poste a 23h32, clone du NAS encore a
# 22h30 une demi-heure plus tard. Un job qui part entre les deux tourne avec
# l'ancienne skill, sans que rien ne le signale. Cette copie porte exactement ce
# que la synchro delivrera : elle ne fait que l'anticiper.
def deployer_skills_nas(simulation):
    etape("Saut 2 bis - skills vers le NAS, sans attendre la synchro")

    src = DEPOT / "skills" / "decouverte"
    skills = sorted(p for p in src.iterdir() if p.is_dir())

    if simulation:
        for skill in skills:
            info(f"scp : {skill.name}/* -> {NAS_SKILLS}/{skill.name}/")
        return

    ssh("mkdir -p " + " ".join(f"'{NAS_SKILLS}/{s.name}'" for s in skills),
        "Creation des repertoires de skills")
    for skill in skills:
        fichiers = sorted(p for p in skill.iterdir() if p.is_file())
        scp(fichiers, f"{NAS_SKILLS}/{skill.name}/", f"Envoi de la skill {skill.name}")
        info(f"{skill.name} : {len(fichiers)} fichier(s)")
    info(f"-> {NAS_SKILLS}/")


# --- Saut 3 : materialiser les jobs du cron natif -----------------------------
# `decouverte-setup` ecrit le bloc `execution` du domaine ; c'est ici qu'il
# devient un job (ADR 0009). Le YAML reste la source de verite, le deployeur
# applique.
#
# Le travail est fait par un script Python execute DANS le conteneur, et non
# par une commande ssh : un prompt maitre contient des apostrophes et des
# accents, et le faire traverser ssh -> docker exec -> hermes en shell demande
# un echappement a trois etages qui casse au premier apostrophe.
def deployer_jobs(simulation):
    etape("Saut 3 - jobs du cron natif sur le NAS")

    script = DEPOT / "deploiement" / "creer-jobs.py"
    if not script.is_file():
        raise Echec(f"Script introuvable : {script}")

    runtime = [DEPOT / "scripts" / nom for nom in SCRIPTS_RUNTIME]
    manquants = [p.name for p in runtime if not p.is_file()]
    if manquants:
        raise Echec(f"Scripts declares mais introuvables : {', '.join(manquants)}")

    ignores = sorted(p.name for p in (DEPOT / "scripts").glob("*.py")
                     if p.name not in SCRIPTS_RUNTIME)
    if ignores:
        souci(f"scripts/ non declares, donc non envoyes : {', '.join(ignores)}")

    if simulation:
        info(f"scp : {', '.join(SCRIPTS_RUNTIME)} -> {NAS_SCRIPTS}/")
        info(f"scp : creer-jobs.py -> {NAS_LOCAL_BIN}/")
        info(f"docker exec : python3 {CONTENEUR_LOCAL_BIN}/creer-jobs.py")
        return

    ssh(f"mkdir -p '{NAS_LOCAL_BIN}' '{NAS_SCRIPTS}'", "Creation des repertoires")
    if runtime:
        scp(runtime, f"{NAS_SCRIPTS}/", "Envoi des scripts d'execution")
    scp([script], f"{NAS_LOCAL_BIN}/", "Envoi de creer-jobs.py")

    # -u 1000:100 est OBLIGATOIRE : en root, les fichiers ecrits dans /opt/data
    # appartiennent a admin et deviennent inaccessibles au service.
    issue = ssh(f"{NAS_DOCKER} exec -u 1000:100 hermes python3 "
                f"{CONTENEUR_LOCAL_BIN}/creer-jobs.py", "Creation des jobs")
    for ligne in issue.stdout.splitlines():
        info(ligne)


# --- Saut 4 : le tableau de bord ----------------------------------------------
# Volontairement HORS du deroule par defaut : reconstruire une image a chaque
# deploiement de configuration couterait des minutes sur un Celeron pour rien.
# Il se demande : `--tableau`.
#
# Le code va sous `local/`, user-owned, jamais emporte par la distribution de
# profil — meme regle que `creer-jobs.py`.
def deployer_tableau(simulation):
    etape("Saut 4 - tableau de bord sur le NAS")

    source = DEPOT / "tableau-de-bord"
    if not source.is_dir():
        raise Echec(f"Source introuvable : {source}")

    # HOME et DOCKER_CONFIG forces : le shell SSH de QTS pointe HOME sur un
    # repertoire que la CLI docker ne peut pas creer, et elle echoue avant meme
    # de parler au demon — « mkdir .../homes/arnaud: permission denied ».
    compose = (f"HOME=/tmp DOCKER_CONFIG=/tmp/.docker "
               f"{NAS_DOCKER} compose --project-directory '{NAS_TABLEAU}' "
               f"-f '{NAS_TABLEAU}/compose.yaml' up -d --build")

    if simulation:
        info(f"scp -r : tableau-de-bord/ -> {NAS_TABLEAU}/")
        info(f"ssh : {compose}")
        return

    # rm -rf avant copie : un fichier retire du depot doit disparaitre de
    # l'image, sinon un ancien gabarit continue de servir.
    ssh(f"rm -rf '{NAS_TABLEAU}' && mkdir -p '{NAS_TABLEAU}'", "Preparation du repertoire")

    a_porter = [source / "Dockerfile", source / "compose.yaml",
                source / "requirements.txt", source / "app"]
    scp(a_porter, f"{NAS_TABLEAU}/", "Envoi du tableau de bord", recursif=True)
    info(f"-> {NAS_TABLEAU}/")

    issue = ssh(compose, "Construction et demarrage du conteneur")
    for ligne in (issue.stdout + issue.stderr).splitlines()[-6:]:
        info(ligne)

    controle = ssh(f"{NAS_DOCKER} ps --filter name=decouverte-tableau-de-bord "
                   f"--format '{{{{.Status}}}} — {{{{.Ports}}}}'", "Controle du conteneur",
                   tolerant=True)
    for ligne in controle.stdout.splitlines():
        info(ligne)


# --- Rapatriement : NAS -> depot, en LECTURE SEULE ----------------------------
# `decouverte-bilan` doit lire les catalogues, qui vivent sur le NAS, alors
# qu'il ecrit la configuration, qui vit ici. Cette copie de travail comble
# l'ecart. Elle ne remonte JAMAIS : la seule vraie version est celle du NAS,
# editee par Arnaud (ADR 0004). etat-nas/ est hors depot.
def rapatrier_catalogues(simulation):
    etape("Rapatriement des catalogues du NAS (lecture seule)")

    dst = DEPOT / "etat-nas"
    noms = domaines()

    if simulation:
        info("scp : " + ", ".join(noms) + " -> etat-nas/ (simule)")
        return

    trouves = 0
    for nom in noms:
        cible = dst / nom
        cible.mkdir(parents=True, exist_ok=True)
        # Un domaine encore sans catalogue est normal : aucun run n'a tourne.
        issue = lancer(["scp", *SSH_OPTS, "-P", NAS_PORT,
                        f"{NAS_ALIAS}:{NAS_DECOUV}/{nom}/catalogue.tsv", str(cible)],
                       f"Rapatriement de {nom}", tolerant=True)
        if issue.returncode == 0:
            lignes = [l for l in (cible / "catalogue.tsv").read_text(encoding="utf-8").splitlines()
                      if l and not l.startswith("#")]
            info(f"{nom} : {max(len(lignes) - 1, 0)} ligne(s)")
            trouves += 1
        else:
            souci(f"{nom} : pas encore de catalogue sur le NAS")

    info(f"-> {dst}")
    if trouves == 0:
        souci("Rien a rapatrier : aucun run n'a encore ecrit.")


def controler(simulation):
    etape("Controle")
    if simulation:
        info("simule")
        return
    issue = ssh(f"ls -la '{NAS_DECOUV}' '{NAS_DECOUV}/domaines'", "Controle", tolerant=True)
    for ligne in issue.stdout.splitlines():
        info(ligne)


def main():
    analyseur = argparse.ArgumentParser(
        description="Deploiement de Hermes Decouverte.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--skills-seulement", action="store_true")
    analyseur.add_argument("--config-seulement", action="store_true")
    analyseur.add_argument("--skills-nas", action="store_true",
                           help="porte les skills sur le NAS par scp, sans attendre la synchro")
    analyseur.add_argument("--tableau", action="store_true",
                           help="porte le tableau de bord et reconstruit son conteneur")
    analyseur.add_argument("--simulation", action="store_true",
                           help="montre sans rien ecrire")
    analyseur.add_argument("--rapatrier", action="store_true",
                           help="descend les catalogues du NAS, pour le bilan")
    args = analyseur.parse_args()

    if args.simulation:
        souci("SIMULATION - rien ne sera ecrit.")

    try:
        if args.rapatrier:
            rapatrier_catalogues(args.simulation)
        elif args.tableau:
            deployer_tableau(args.simulation)
        elif args.skills_nas:
            deployer_skills(args.simulation)
            deployer_skills_nas(args.simulation)
        else:
            if not args.config_seulement:
                deployer_skills(args.simulation)
            if not args.skills_seulement:
                deployer_config_locale(args.simulation)
                deployer_config(args.simulation)
                deployer_jobs(args.simulation)
                controler(args.simulation)
    except Echec as erreur:
        print(f"\n!! {erreur}", file=sys.stderr)
        return 1

    etape("Termine")
    return 0


if __name__ == "__main__":
    sys.exit(main())
