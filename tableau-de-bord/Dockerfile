# Tableau de bord Decouverte.
#
# Tourne en 1000:100 : c'est l'uid du service Hermes. En root, les fichiers
# ecrits dans /opt/data appartiendraient a `admin` et deviendraient
# inaccessibles au service — 34 h de panne le 2026-08-15 pour cette raison.
#
# TZ=Europe/Paris n'est pas cosmetique : `date_maj` et le calcul de peremption
# se decalent d'un jour sans lui.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Europe/Paris \
    RACINE_DECOUVERTE=/opt/data

WORKDIR /application

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

# Un seul worker : l'application est sans etat et le NAS est un Celeron a
# quatre coeurs dont Hermes prend deja sa part.
CMD ["uvicorn", "app.principal:application", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
