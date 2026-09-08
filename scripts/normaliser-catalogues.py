#!/usr/bin/env python3
"""Ramene chaque ligne de catalogue au nombre de champs de son en-tete.

POURQUOI CE SCRIPT EXISTE. Le nombre de champs d'une ligne de catalogue est
ecrit par le modele, et il derape. Trois releves, trois formes :

  2026-08-25  `jeux-video`  13 champs pour 12 colonnes, une tabulation finale
                            de trop, sur ses six lignes ;
  2026-09-04  `voitures`    11 pour 13, `date_maj` et `commentaire` jamais
                            ecrits ;
  2026-09-07  `carriere`    14 pour 13 sur les trois lignes du run, une
                            tabulation vide EN PLUS AU MILIEU, apres
                            `remuneration` -- toutes les colonnes suivantes
                            decalees d'un cran.

Ce dernier cas est le plus couteux : `url` portait la reference de l'annonce,
`score` portait l'url donc valait 0, `statut` portait la chaine des notes par
axe. Trois candidats a 86, 81 et 79 sortis du compte « en attente » sans
qu'aucune erreur ne soit levee.

La parade des deux premiers releves etait une regle en prose dans la skill,
en gras, avec l'exemple et le compte exact. Elle a echoue les deux fois
suivantes, sur les deux formes qu'elle decrit. Compter des tabulations n'est
pas une tache qu'on confie a un modele gratuit : le comptage sort donc de ses
mains et devient du code, ici, hors du run.

CE QU'IL FAIT, ET CE QU'IL REFUSE DE FAIRE. Il ne devine pas. Pour chaque
ligne non conforme il enumere les reparations possibles -- retirer un champ
vide, completer la queue -- et n'en retient une que si elle est la SEULE a
rendre la ligne plausible : `date_ajout` en date ISO, `url` en http, `score`
entier de 0 a 100, `statut` dans le vocabulaire, `notes_axes` portant au
moins un `axe:note`. Zero candidat, ou deux candidats differents, et la ligne
reste telle quelle, signalee. Une ligne a demi ecrite echoue ces controles
par construction : c'est ce qui la protege.

ORDONNANCEMENT. Job du cron natif d'Hermes, en `--no-agent --script`, toutes
les heures a la minute 50 (ADR 0009). Cree par deploiement/creer-jobs.py.
Sortie vide quand il n'y a rien a faire -- le mode --no-agent la traite alors
comme un silence, sans rien notifier.

    hermes cron create "50 * * * *" --no-agent --script normaliser-catalogues.py

Essai sans ecriture :  python3 normaliser-catalogues.py --simulation
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import time
from pathlib import Path

RACINE = Path(os.environ.get("RACINE_DECOUVERTE", "/opt/data"))
DECOUVERTE = RACINE / "decouverte"

# Un run ajoute ses lignes une par une, sur une quarantaine de minutes. Un
# fichier touche il y a moins de ce delai est peut-etre en cours d'ecriture :
# on le laisse entier et on le reprend au passage suivant. Reecrire un fichier
# pendant qu'un run y ajoute une ligne perdrait cette ligne -- et l'agent, qui
# n'a que ses outils de fichier, ne respecte aucun verrou.
AGE_MINIMAL = 15 * 60          # secondes

# Meme protocole de verrou que `tableau-de-bord/app/ecriture.py`, et le meme
# fichier : les deux seuls ecrivains munis de code s'excluent ainsi l'un
# l'autre. Les valeurs sont volontairement identiques a celles de la-bas.
DELAI_VERROU = 3.0
VERROU_PERIME = 30.0

# Union des deux vocabulaires d'archetype (ADR 0007). Ce script ne juge pas la
# validite d'un statut pour un domaine -- ce n'est pas son travail, et le
# tableau de bord le fait deja. Il s'en sert comme controle de plausibilite,
# pour savoir si une colonne est tombee au bon endroit.
STATUTS = {
    "proposee", "en-cours", "terminee", "abandonnee", "rejetee", "jamais",
    "retenue", "ecartee",
}

DATE_ISO = re.compile(r"\d{4}-\d{2}-\d{2}")

# Les colonnes indispensables au controle de plausibilite. Sans elles on ne
# sait rien affirmer, et le fichier est laisse entier.
INDISPENSABLES = ("url", "statut")


class Occupe(Exception):
    """Le verrou n'a pas pu etre pris dans le delai."""


class Bouge(Exception):
    """Le fichier a change entre la lecture et l'ecriture."""


class Verrou:
    """Verrou par fichier, exclusif, avec peremption.

    Copie du protocole de `ecriture.py` : meme nom de fichier, meme delai,
    meme peremption. Un verrou d'une demi-minute est un verrou abandonne par
    un processus mort ; le laisser bloquerait le tableau de bord pour toujours.
    """

    def __init__(self, chemin: Path):
        self.chemin = chemin

    def __enter__(self):
        depart = time.monotonic()
        while True:
            try:
                descripteur = os.open(self.chemin, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(descripteur, str(os.getpid()).encode())
                os.close(descripteur)
                return self
            except FileExistsError:
                age = time.time() - self.chemin.stat().st_mtime if self.chemin.exists() else 0
                if age > VERROU_PERIME:
                    self.chemin.unlink(missing_ok=True)
                    continue
                if time.monotonic() - depart > DELAI_VERROU:
                    raise Occupe()
                time.sleep(0.05)

    def __exit__(self, *_):
        self.chemin.unlink(missing_ok=True)
        return False


def plausible(colonnes: list[str], champs: list[str]) -> bool:
    """Vrai si chaque colonne connue porte le bon genre de valeur.

    C'est tout ce qui distingue une reparation d'une devinette. Une ligne
    decalee d'un cran echoue ici : `score` y porte une url, `statut` y porte
    la chaine des notes par axe.
    """
    valeurs = dict(zip(colonnes, champs))

    def valeur(nom: str) -> str | None:
        return valeurs.get(nom) if nom in colonnes else None

    date_ajout = valeur("date_ajout")
    if date_ajout is not None and not DATE_ISO.fullmatch(date_ajout):
        return False

    url = valeur("url")
    if url is not None and not url.startswith(("http://", "https://")):
        return False

    score = valeur("score")
    if score is not None and not (score.isdigit() and 0 <= int(score) <= 100):
        return False

    statut = valeur("statut")
    if statut is not None and statut not in STATUTS:
        return False

    notes = valeur("notes_axes")
    if notes is not None and ":" not in notes:
        return False

    date_maj = valeur("date_maj")
    if date_maj and not DATE_ISO.fullmatch(date_maj):
        return False

    return True


def reparer(colonnes: list[str], champs: list[str]) -> tuple[list[str] | None, str]:
    """Rend (champs conformes, ce qui a ete fait) ou (None, raison du refus).

    Une seule reparation est acceptee : celle qui est la seule a rendre la
    ligne plausible. Deux formes differentes possibles, ou aucune, et on ne
    touche a rien -- un decalage de colonnes ne se devine pas.
    """
    attendus = len(colonnes)

    if len(champs) == attendus:
        if plausible(colonnes, champs):
            return champs, "conforme"
        return None, ("compte de champs juste, mais le contenu ne tombe pas sous "
                      "les bonnes colonnes")

    if len(champs) > attendus:
        formes: dict[tuple[str, ...], int] = {}
        for indice, contenu in enumerate(champs):
            if contenu.strip():
                continue          # un champ non vide n'est pas une tabulation parasite
            essai = champs[:indice] + champs[indice + 1:]
            if len(essai) == attendus and plausible(colonnes, essai):
                formes.setdefault(tuple(essai), indice)
        if not formes:
            return None, (f"{len(champs)} champs pour {attendus} colonnes, et aucun "
                          f"retrait de champ vide ne rend la ligne plausible")
        if len(formes) > 1:
            return None, (f"{len(champs)} champs pour {attendus} colonnes, et plusieurs "
                          f"reparations differentes sont possibles")
        essai, indice = next(iter(formes.items()))
        return list(essai), (f"champ vide en trop retire en position {indice + 1} "
                             f"(colonne `{colonnes[indice]}`)")

    essai = champs + [""] * (attendus - len(champs))
    if not plausible(colonnes, essai):
        return None, (f"{len(champs)} champs pour {attendus} colonnes, et completer la "
                      f"queue ne rend pas la ligne plausible")
    absents = ", ".join(colonnes[len(champs):])
    return essai, f"champs de queue absents ajoutes vides : {absents}"


def normaliser(fichier: Path, simulation: bool) -> list[str]:
    """Une passe sur un catalogue. Rend les lignes du compte rendu, vide si le
    fichier etait deja conforme."""
    brut = fichier.read_text(encoding="utf-8")
    lignes = brut.splitlines()
    finit_par_saut = brut.endswith("\n")

    colonnes: list[str] | None = None
    sortie: list[str] = []
    rapport: list[str] = []
    reparees = 0

    for numero, ligne in enumerate(lignes, start=1):
        if ligne.startswith("#") or not ligne.strip():
            sortie.append(ligne)
            continue
        if colonnes is None:
            colonnes = ligne.split("\t")
            sortie.append(ligne)
            absentes = [nom for nom in INDISPENSABLES if nom not in colonnes]
            if absentes:
                return [f"  ! en-tete sans {', '.join(absentes)} : fichier laisse entier"]
            continue

        champs = ligne.split("\t")
        if len(champs) == len(colonnes):
            sortie.append(ligne)
            continue

        repares, mot = reparer(colonnes, champs)
        if repares is None:
            sortie.append(ligne)
            rapport.append(f"  ! ligne {numero} laissee telle quelle : {mot}")
            continue

        sortie.append("\t".join(repares))
        reparees += 1
        rapport.append(f"  ligne {numero} : {len(champs)} -> {len(repares)} champs, {mot}")

    if not reparees:
        return rapport

    if simulation:
        rapport.append(f"  ({reparees} ligne(s) a reparer, simulation : rien ecrit)")
        return rapport

    contenu = "\n".join(sortie) + ("\n" if finit_par_saut else "")
    temporaire = fichier.with_suffix(".tmp")
    with open(temporaire, "w", encoding="utf-8", newline="\n") as flux:
        flux.write(contenu)
        flux.flush()
        os.fsync(flux.fileno())

    # Derniere verification, aussi tard que possible : si un run a ajoute une
    # ligne pendant qu'on travaillait, ecraser maintenant la perdrait.
    if fichier.read_text(encoding="utf-8") != brut:
        temporaire.unlink(missing_ok=True)
        raise Bouge()

    shutil.copy2(fichier, fichier.with_suffix(".bak"))
    os.replace(temporaire, fichier)      # atomique : jamais de fichier tronque
    rapport.append(f"  {reparees} ligne(s) reparee(s), etat precedent dans catalogue.bak")
    return rapport


def passer(fichier: Path, simulation: bool) -> list[str]:
    if time.time() - fichier.stat().st_mtime < AGE_MINIMAL:
        # Silencieux : ce n'est pas une anomalie, c'est un run qui travaille.
        return []
    try:
        with Verrou(fichier.with_suffix(".lock")):
            return normaliser(fichier, simulation)
    except Occupe:
        return ["  ! catalogue occupe, reporte au passage suivant"]
    except Bouge:
        return ["  ! catalogue modifie pendant la passe, reporte au passage suivant"]


def main() -> int:
    simulation = "--simulation" in sys.argv[1:]

    if not DECOUVERTE.is_dir():
        print(f"{DECOUVERTE} introuvable")
        return 1

    lignes: list[str] = []
    for dossier in sorted(DECOUVERTE.iterdir()):
        fichier = dossier / "catalogue.tsv"
        if not fichier.is_file():
            continue
        rapport = passer(fichier, simulation)
        if rapport:
            lignes.append(f"{dossier.name} :")
            lignes.extend(rapport)

    # Rien a dire, rien a ecrire : le silence est le cas normal.
    if lignes:
        print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
