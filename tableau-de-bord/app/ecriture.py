"""La seule partie du tableau de bord qui ecrit.

Elle ne touche qu'a TROIS champs d'une ligne existante : `statut`, `date_maj`
et `commentaire`. Elle n'ajoute jamais de ligne, n'en supprime jamais une, et
ne touche a rien d'autre — ni configuration, ni cron, ni envoi.

Le partage du catalogue avec l'agent repose sur une asymetrie : l'agent AJOUTE
en fin de fichier, le tableau de bord MODIFIE une ligne existante. Le verrou
pose ici protege le tableau de bord contre lui-meme ; l'agent, lui, ne le
respecte pas — il n'a que ses outils de fichier.

Deux garde-fous contre cette fenetre, mesuree et reelle : une relecture juste
avant l'ecriture, qui recommence si le fichier a bouge, et une copie `.bak`
qui rend une ligne perdue rattrapable.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from .lecture import Candidat, Domaine, afficher, decouverte

DELAI_VERROU = 3.0        # secondes d'attente avant d'abandonner
VERROU_PERIME = 30.0      # au-dela, le verrou est repute abandonne
TENTATIVES = 5            # relectures avant de renoncer
CHAMPS_MODIFIABLES = ("statut", "date_maj", "commentaire")


class Refus(Exception):
    """L'ecriture est refusee, et la raison est affichable telle quelle."""


class Bouge(Exception):
    """Le fichier a change entre la lecture et l'ecriture : on recommence."""


@dataclass
class Verrou:
    chemin: Path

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
                    # Un verrou d'une demi-minute est un verrou abandonne par un
                    # processus mort : le laisser bloquerait le tableau de bord
                    # pour toujours.
                    self.chemin.unlink(missing_ok=True)
                    continue
                if time.monotonic() - depart > DELAI_VERROU:
                    raise Refus("Le catalogue est occupe. Reessaie dans un instant.")
                time.sleep(0.05)

    def __exit__(self, *_):
        self.chemin.unlink(missing_ok=True)
        return False


def cle(domaine: Domaine, candidat: Candidat) -> str:
    """Ce qui identifie une ligne. L'url d'abord — elle est ecrite par l'agent
    a chaque ajout. A defaut, la date et le nom affiche."""
    return candidat.url or f"{candidat.date_ajout}|{afficher(domaine, candidat)}"


def _cle_de_ligne(colonnes: list[str], champs: list[str], domaine: Domaine) -> str:
    return cle(domaine, Candidat(valeurs=dict(zip(colonnes, champs))))


def _normaliser(champs: list[str], attendus: int) -> list[str] | None:
    """Ramene une ligne au nombre de colonnes de l'en-tete, ou rend None.

    POURQUOI. Le nombre de champs d'une ligne est ecrit par le modele, et il
    n'est pas fiable : releve du 2026-08-25, `jeux-video` porte 13 champs pour
    12 colonnes sur ses six lignes — une tabulation finale de trop — et deux
    lignes de `carriere` en portent 11 pour 13, `date_maj` et `commentaire`
    n'ayant pas ete ecrits. `lecture.py` tolere l'ecart depuis toujours, en
    completant ou tronquant ; cette fonction donne le meme contrat a
    l'ecriture. Sans elle, la garde `len(champs) == len(colonnes)` refusait
    toute modification de ces lignes en annonçant « cette ligne n'est plus au
    catalogue » — un message qui accuse la page alors que le fichier est en
    cause.

    Ecrire la ligne normalisee la repare, definitivement et une par une.

    Rend None quand normaliser perdrait une valeur : des champs en trop qui ne
    sont pas vides ne sont pas une tabulation parasite, c'est un decalage, et
    on ne devine pas ou. L'appelant traite ce cas comme une ligne inconnue.
    """
    if len(champs) == attendus:
        return champs
    if len(champs) < attendus:
        return champs + [""] * (attendus - len(champs))
    if any(surplus.strip() for surplus in champs[attendus:]):
        return None
    return champs[:attendus]


def _verifier(domaine: Domaine, statut: str | None, commentaire: str | None,
              confirme: bool) -> str | None:
    if statut is None and commentaire is None:
        raise Refus("Rien a modifier.")

    if statut is not None and statut not in domaine.statuts:
        raise Refus(
            f"`{statut}` n'est pas un statut de l'archetype {domaine.archetype}. "
            f"Attendus : {', '.join(domaine.statuts)}."
        )

    if statut == "retenue" and not confirme:
        raise Refus(
            "Retenir ce candidat clot la quete : au prochain passage, le run deposera "
            "le temoin `dormant` et le domaine cessera de chercher. Confirme pour "
            "l'appliquer."
        )

    if commentaire is None:
        return None
    if "\t" in commentaire or "\n" in commentaire or "\r" in commentaire:
        raise Refus("Un commentaire tient sur une ligne, sans tabulation.")
    return commentaire.strip()


def _une_passe(fichier: Path, domaine: Domaine, cle_visee: str,
               statut: str | None, commentaire: str | None) -> dict:
    """Lecture, modification, ecriture atomique. Leve `Bouge` si le fichier a
    change entre la lecture et l'instant d'ecrire."""
    brut = fichier.read_text(encoding="utf-8")
    lignes = brut.splitlines()
    finit_par_saut = brut.endswith("\n")

    utiles = [i for i, l in enumerate(lignes) if l.strip() and not l.startswith("#")]
    if not utiles:
        raise Refus("Le catalogue est vide.")

    colonnes = lignes[utiles[0]].split("\t")
    manquants = [c for c in CHAMPS_MODIFIABLES if c not in colonnes]
    if manquants:
        raise Refus(f"Le catalogue n'a pas de colonne {', '.join(manquants)}.")

    cible = None
    champs_cible: list[str] = []
    decalees = 0
    for indice in utiles[1:]:
        champs = _normaliser(lignes[indice].split("\t"), len(colonnes))
        if champs is None:
            decalees += 1
            continue
        if _cle_de_ligne(colonnes, champs, domaine) == cle_visee:
            cible = indice
            champs_cible = champs
            break

    if cible is None:
        if decalees:
            raise Refus(
                f"Ligne introuvable, et {decalees} ligne(s) du catalogue portent "
                f"des champs en trop non vides — un decalage de colonnes, qu'on "
                f"ne devine pas. Corrige-les a la main avant d'arbitrer ce domaine."
            )
        raise Refus("Cette ligne n'est plus au catalogue — la page est peut-etre perimee.")

    position = {nom: i for i, nom in enumerate(colonnes)}
    # La ligne normalisee, pas la brute : l'ecrire repare son nombre de champs.
    champs = champs_cible
    if statut is not None:
        champs[position["statut"]] = statut
    if commentaire is not None:
        champs[position["commentaire"]] = commentaire
    champs[position["date_maj"]] = date.today().isoformat()
    lignes[cible] = "\t".join(champs)

    temporaire = fichier.with_suffix(".tmp")
    contenu = "\n".join(lignes) + ("\n" if finit_par_saut else "")
    with open(temporaire, "w", encoding="utf-8", newline="\n") as sortie:
        sortie.write(contenu)
        sortie.flush()
        os.fsync(sortie.fileno())

    # Derniere verification, aussi tard que possible : si l'agent a ajoute une
    # ligne pendant qu'on travaillait, ecraser maintenant la perdrait.
    if fichier.read_text(encoding="utf-8") != brut:
        temporaire.unlink(missing_ok=True)
        raise Bouge()

    shutil.copy2(fichier, fichier.with_suffix(".bak"))
    os.replace(temporaire, fichier)   # atomique : jamais de fichier tronque

    return {
        "cle": cle_visee,
        "statut": champs[position["statut"]],
        "commentaire": champs[position["commentaire"]],
        "date_maj": champs[position["date_maj"]],
    }


ACTIONS = {
    "run": "recherche demandée",
    "repropose": "re-proposition demandée",
    "amorce": "amorce du catalogue demandée",
    "resume": "reprise du job demandée",
}


def deposer_demande(domaine: Domaine, action: str) -> dict:
    """Depose une demande que `executer-demandes.py` ramassera dans la minute.

    Le tableau de bord n'a ni `hermes` ni la socket Docker, et n'en aura pas :
    un fichier suffit, et il laisse une trace lisible de ce qui a ete demande.
    """
    if action not in ACTIONS:
        raise Refus(f"Action inconnue : {action}.")

    dossier = decouverte() / "demandes"
    try:
        dossier.mkdir(parents=True, exist_ok=True)
    except OSError as erreur:
        raise Refus(f"Impossible de deposer la demande : {erreur}")

    en_attente = list(dossier.glob("*.json"))
    if len(en_attente) >= 20:
        raise Refus(
            "Vingt demandes attendent deja d'etre traitees. Le ramasseur est "
            "peut-etre arrete — regarde le job « decouverte demandes »."
        )

    horodatage = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    fichier = dossier / f"{horodatage}-{domaine.nom}-{action}.json"
    fichier.write_text(json.dumps({
        "action": action,
        "domaine": domaine.nom,
        "demande_le": datetime.now().astimezone().isoformat(timespec="seconds"),
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"action": action, "message": ACTIONS[action] + ", elle part dans la minute."}


def reveiller(domaine: Domaine) -> dict:
    """Rouvre une quete close : le temoin s'en va ET le `retenue` repasse en
    `proposee`. L'un sans l'autre ne sert a rien — le run suivant reconstaterait
    le statut et redeposerait le temoin aussitot."""
    if domaine.archetype != "quete":
        raise Refus("Seule une quete peut etre reveillee.")

    from .lecture import lire_catalogue

    catalogue = lire_catalogue(domaine)
    retenus = catalogue.par_statut("retenue")

    rendus = 0
    for candidat in retenus:
        modifier(domaine, cle(domaine, candidat), statut="proposee")
        rendus += 1

    temoin = decouverte() / domaine.nom / "dormant"
    temoin.unlink(missing_ok=True)

    return {
        "action": "reveiller",
        "message": (f"Quete rouverte — temoin retire"
                    + (f", {rendus} candidat(s) repasse(s) en proposee." if rendus
                       else ", aucun statut a defaire.")),
    }


def modifier(domaine: Domaine, cle_visee: str, statut: str | None = None,
             commentaire: str | None = None, confirme: bool = False) -> dict:
    """Modifie une ligne du catalogue. Rend ce qui a ete ecrit."""
    commentaire = _verifier(domaine, statut, commentaire, confirme)

    fichier = decouverte() / domaine.nom / "catalogue.tsv"
    if not fichier.is_file():
        raise Refus("Ce domaine n'a pas encore de catalogue.")

    with Verrou(fichier.with_suffix(".lock")):
        for _ in range(TENTATIVES):
            try:
                return _une_passe(fichier, domaine, cle_visee, statut, commentaire)
            except Bouge:
                time.sleep(0.02)
        raise Refus("Le catalogue change trop vite pour etre modifie. Reessaie.")
