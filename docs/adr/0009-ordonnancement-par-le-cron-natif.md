# L'ordonnancement passe par le cron natif d'Hermès, pas par un script shell

Le projet *Hermes NAS* déclenche ses travaux périodiques par des scripts shell appelés depuis la crontab QTS, qui parlent au serveur d'API local. Son `PLAN.md` justifie ce choix : « par le serveur d'API local, **pas par le toolset `cronjob` non documenté** ». Nous prenons ici le chemin inverse.

## Ce que la vérification a montré

Le cron natif tourne déjà dans le conteneur du NAS, et il exécute des skills. Relevé le 2026-08-20 dans `/opt/data/cron/` : un job `Veille hebdo - Lundi 7h` avec `skill: veille-quotidienne`, un `ticker_heartbeat` de moins d'une minute, et des verrous de tir datés du jour. La raison invoquée par le `PLAN.md` a cessé d'être vraie — la veille elle-même a migré.

Un job porte bien plus qu'un horaire : `prompt`, `skill`, `model`, `provider`, `enabled_toolsets`, `workdir`, `deliver`, plus un suivi natif `failure_streak` / `last_error` / `next_run_at` et un `catch_up_occurrences`.

## Pourquoi c'est le bon choix ici

**Un modèle par domaine.** C'est l'argument décisif. Un domaine « offres d'emploi » et un domaine « mangas » n'appellent pas le même modèle ni les mêmes toolsets. Le job natif porte cette configuration ; un script shell ne saurait la porter qu'en se dupliquant par domaine.

**Un prompt maître par domaine**, versionné avec le reste et injecté à la création du job.

**La promesse de mise en place tient enfin.** `decouverte-setup` crée le job lui-même en fin d'interview. La ligne de crontab QTS à coller à la main — le dernier geste manuel du dispositif — disparaît. Un nouveau domaine ne coûte plus qu'une conversation.

## Ce que nous perdons, et ce qu'on met à la place

`hermes-veille.sh` enveloppait le déclenchement d'une reprise sur 429 — deux tentatives espacées de 180 s, motivées par une veille réellement perdue. Le cron natif n'offre pas cet équivalent visible.

Coût accepté : à une exécution mensuelle par domaine, un mois manqué se rattrape à la main, ce qui n'était pas le cas d'une veille quotidienne. Le `failure_streak` du job rend l'échec visible.

## L'envoi du mail

La skill écrit un fichier, elle n'envoie rien. Un **unique script shell générique** poste par mail tout fichier nouveau dans `out/decouverte/`, quel que soit le domaine — écrit une fois, jamais retouché, et il vit dans le projet *Hermes NAS* avec le reste de la machine.

Réserve : `deliver`, champ du job non exploré, sait peut-être livrer le résultat lui-même. Si c'est le cas, le script générique devient inutile et disparaît.
