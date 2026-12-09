#!/bin/bash
# Crée la base rallye à partir du dump (tables, triggers, vues, index et données)
# À lancer depuis la racine du projet : ./scripts/init_db.sh
# Attention : supprime la base rallye si elle existe déjà

dropdb --if-exists rallye
createdb rallye
psql -q -d rallye -f sql/dump_rallye.sql > /dev/null
echo "Base rallye créée"
