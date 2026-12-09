# Gestion de rallyes sportifs

Projet du module « Systèmes de gestion de bases de données » (MOD 11.1, École Centrale de Lyon, 2026-27) : base PostgreSQL et application web Flask pour gérer des rallyes, leurs étapes, les équipes, les équipages et les résultats.

Binôme : Arthur Czernichow et Antonin Souchet.

## Prérequis

- PostgreSQL (testé avec la version 17)
- Python 3.10 ou plus récent

## Installation

Depuis la racine du projet :

```bash
./scripts/init_db.sh          # crée la base rallye à partir du dump
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Sous Windows (PowerShell), avec le compte `postgres` et le mot de passe choisi à l'installation de PostgreSQL :

```powershell
createdb -U postgres rallye
psql -U postgres -d rallye -f sql/dump_rallye.sql
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:DATABASE_URL = "postgresql://postgres:motdepasse@localhost/rallye"
python app/app.py
```

## Lancement

```bash
python app/app.py
```

L'application est sur http://127.0.0.1:8000. Deux comptes :

- `visiteur` / `visiteur` : consultation
- `organisateur` / `organisateur` : consultation et administration

## Utilisation

Consultation :

- Accueil : liste des rallyes.
- Page d'un rallye : organisateurs, sponsors, fournisseurs, étapes et équipages. Un clic sur une étape donne son classement.
- Concurrents : recherche par nom et fiche de chaque concurrent.
- Requêtes : les 7 requêtes du sujet, avec des paramètres modifiables et le SQL affiché.

Administration (organisateur) :

- Rallyes : création, modification, suppression. Depuis un rallye, on gère ses étapes et ses équipages.
- « Saisir les résultats » sur une étape : temps (h:mm:ss), heure d'arrivée pour une spéciale, abandon ou disqualification. Une arrivée après la fermeture de la tranche horaire disqualifie automatiquement l'équipage.
- Équipes, concurrents, sponsors, fournisseurs et marques : ajout, modification, suppression.

Les saisies incohérentes (même concurrent deux fois, véhicule d'une autre marque que l'équipe, numéro déjà pris...) sont refusées par la base et le message d'erreur s'affiche.

## Modèle de données

Les images des deux schémas sont dans `dbmain/` (`schema_conceptuel.png` et `schema_relationnel.png`), avec le projet DB-MAIN `rallye.lun`.

Schéma conceptuel (Entité-Association), réalisé avec DB-MAIN :

![Schéma conceptuel](dbmain/schema_conceptuel.png)

Schéma relationnel obtenu dans DB-MAIN avec Transform > Relational model :

![Schéma relationnel](dbmain/schema_relationnel.png)

## Contenu

- `sql/` : création de la base (`01` à `04`), requêtes du sujet (`05_requetes.sql`) et dump
- `alimentation/` : notebook qui génère les données (à lancer après `sql/01` à `04`)
- `app/` : application web
- `scripts/init_db.sh` : création de la base à partir du dump
- `dbmain/` : projet DB-MAIN (`rallye.lun`) et images des deux schémas
