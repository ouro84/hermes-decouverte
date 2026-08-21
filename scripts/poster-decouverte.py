#!/usr/bin/env python3
"""Poste par mail les envois produits par la skill `decouverte`.

Generique : il ne connait aucun domaine. Tout fichier Markdown nouveau dans
/opt/data/out/decouverte/ part par mail, puis passe dans envoyes/. Ajouter un
domaine ne demande donc jamais d'y toucher.

N'APPELLE PAS L'AGENT. La skill a deja fait le travail de redaction ; poster
un fichier deja ecrit n'a pas besoin d'un modele, et le faire relire par un
modele gratuit le verserait dans un jeu d'entrainement tiers pour rien.

Ordonnancement : job du cron natif d'Hermes, en mode --no-agent --script
(ADR 0009). Cree par deploiement/creer-jobs.py.

    hermes cron create "0 8 * * *" --no-agent --script poster-decouverte.py

Sortie vide quand il n'y a rien a poster -- le mode --no-agent le traite
alors comme un silence, sans rien notifier.

Essai sans envoi :  python3 poster-decouverte.py --sans-envoi

Conventions SMTP reprises telles quelles de hermes-mail-recap.py : memes cles
de .env, meme compte secondaire d'envoi, meme garde-fou de cloisonnement.
"""

from __future__ import annotations

import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

ENV = Path("/opt/data/.env")
SOURCE = Path("/opt/data/out/decouverte")
ENVOYES = SOURCE / "envoyes"


def lire_env() -> dict[str, str]:
    if not ENV.is_file():
        sortir(1, f"{ENV} introuvable")
    valeurs: dict[str, str] = {}
    for ligne in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        ligne = ligne.strip()
        if ligne and not ligne.startswith("#") and "=" in ligne:
            cle, _, val = ligne.partition("=")
            valeurs[cle.strip()] = val.strip()
    return valeurs


def sortir(code: int, message: str) -> None:
    print(message)
    sys.exit(code)


def sujet_du_fichier(chemin: Path, corps: str) -> str:
    """Le titre de niveau 1 du Markdown, ou le nom du fichier a defaut."""
    for ligne in corps.splitlines():
        if ligne.startswith("# "):
            return ligne[2:].strip()
    return chemin.stem


def envoyer(env: dict[str, str], sujet: str, corps: str) -> None:
    expediteur = env.get("GMAIL_SMTP_USER", "")
    secret = env.get("GMAIL_SMTP_APP_PASSWORD", "").replace(" ", "")
    destinataire = env.get("GMAIL_IMAP_USER", "")
    if not expediteur or not secret:
        sortir(1, "GMAIL_SMTP_USER ou GMAIL_SMTP_APP_PASSWORD absent du .env")

    # Garde-fou de cloisonnement, repris de hermes-mail-recap.py : l'envoi ne
    # doit jamais emprunter le compte principal, dont le mot de passe
    # d'application sert uniquement a lire.
    if expediteur.lower() == destinataire.lower():
        sortir(1, "compte d'envoi identique au compte de lecture -- envoi refuse")

    msg = EmailMessage()
    msg["From"] = expediteur
    msg["To"] = destinataire
    msg["Subject"] = sujet
    msg.set_content(corps)

    try:
        S = smtplib.SMTP("smtp.gmail.com", 587, timeout=60)
        S.starttls(context=ssl.create_default_context())
        S.login(expediteur, secret)
        S.send_message(msg)
        S.quit()
    except OSError as e:
        sortir(2, f"envoi SMTP en echec : {e}")


def a_poster() -> list[Path]:
    if not SOURCE.is_dir():
        return []
    fichiers = []
    for chemin in sorted(SOURCE.glob("*.md")):
        # Les envois d'essai viennent du poste et ne se postent jamais : ils
        # sont produits sur des donnees de banc d'essai (ADR 0010).
        if "-essai" in chemin.stem:
            continue
        fichiers.append(chemin)
    return fichiers


def main() -> int:
    envoi = "--sans-envoi" not in sys.argv[1:]

    fichiers = a_poster()
    if not fichiers:
        # Silence delibere : rien a dire quand il n'y a rien a poster.
        return 0

    env = lire_env() if envoi else {}
    ENVOYES.mkdir(parents=True, exist_ok=True)

    for chemin in fichiers:
        corps = chemin.read_text(encoding="utf-8", errors="replace")
        sujet = sujet_du_fichier(chemin, corps)

        if not envoi:
            print(f"[sans-envoi] {chemin.name} -> \"{sujet}\"")
            continue

        envoyer(env, sujet, corps)

        # Deplacer APRES l'envoi, jamais avant : si l'envoi echoue, `envoyer`
        # sort en erreur et le fichier reste en place pour le prochain passage.
        # Un fichier deplace mais jamais parti serait perdu en silence.
        destination = ENVOYES / chemin.name
        if destination.exists():
            destination.unlink()
        chemin.rename(destination)
        print(f"poste : {chemin.name}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
