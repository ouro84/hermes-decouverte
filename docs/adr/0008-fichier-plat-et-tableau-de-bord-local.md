# Fichier plat sur le NAS, et un tableau de bord servi en local

La question d'une base de données hébergée (Supabase, Neon) s'est posée deux fois : pour le dédoublonnage, puis pour le tableau de bord. Réponse dans les deux cas : fichier plat, et une application servie depuis le NAS.

## Pourquoi pas de base hébergée

**Elle est techniquement inatteignable par un run de cron.** Sans `execute_code`, l'agent n'a que `web_extract` — un extracteur de page en GET, pas un client HTTP : ni POST, ni en-tête d'authentification. Aucune écriture distante n'est possible. Les seules portes seraient d'autoriser `curl` dans `command_allowlist` (piste jamais vérifiée) ou d'adopter le collecteur Python de la dette assumée.

**Elle ne résout pas le problème qui l'avait fait surgir.** Rapprocher « Vinland Saga » et « ヴィンランド・サガ » est un problème de rapprochement sémantique, pas de stockage. Postgres n'y aide pas plus qu'un fichier.

**Elle ajouterait une seconde source de vérité** le temps de la transition, un service à administrer, et des identifiants à faire circuler dans un contexte de modèle gratuit.

Le jour où le collecteur Python existera, la question se rouvrira — et la réponse sera alors **SQLite dans `/opt/data`**, pas un service hébergé : il n'y a qu'un écrivain automatique et un écrivain humain, sur un réseau local.

## Le tableau de bord

Une application web dans un conteneur sur le NAS, une vue par domaine, qui lit et écrit **le fichier que l'agent lit** — `/opt/data/decouverte/<domaine>/catalogue.tsv` est le même fichier que `Container/hermes/data/decouverte/<domaine>/catalogue.tsv` sur le volume. Une seule source de vérité, aucune synchronisation, aucun conflit possible grâce à l'invariant d'ajout seul (révision de l'ADR 0004).

Accès en LAN, et depuis l'extérieur par Tailscale, déjà en service sur ce NAS. Une application hébergée aurait imposé une base hébergée pour une consultation qui se fait, en pratique, au moment de choisir quoi lire — chez soi.

Le matériel suit : Celeron J4125 x86_64, quatre cœurs, environ 11 Go utilisables dont 4 pris par Hermès, Docker et Compose fournis par Container Station.

## Calendrier

Le tableau de bord est le **jalon 5**, après deux ou trois envois réels. Dessiner une interface sur un modèle de données qui n'a jamais tourné revient à dessiner des colonnes pour des lignes qu'on n'a pas vues.
