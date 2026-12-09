# Les 7 requêtes du sujet, en SQL brut et paramétrées
# (même SQL que sql/05_requetes.sql, avec des paramètres à la place des valeurs)

from sqlalchemy import text
from models import db

# numéro -> (titre, paramètres par défaut, requête)
REQUETES = {
    1: ("Participants d'un rallye pour une catégorie, par ordre alphabétique",
        {'rallye': 'Paris-Dakar', 'annee': 2000, 'categorie': 'Moto'},
        """SELECT nom, prenom, nationalite, num_equipage, num_course, marque
FROM v_participant
WHERE rallye = :rallye AND annee = :annee AND categorie = :categorie
ORDER BY nom, prenom"""),

    2: ("Nombre d'étapes se déroulant dans un pays",
        {'pays': 'Sénégal'},
        """SELECT COUNT(DISTINCT id_etape) AS nb_etapes
FROM v_etape_pays
WHERE pays = :pays"""),

    3: ("Étapes se déroulant dans un pays",
        {'pays': 'Sénégal'},
        """SELECT rallye, annee, numero, ville_depart, ville_arrivee
FROM v_etape_pays
WHERE pays = :pays
ORDER BY rallye, annee, numero"""),

    4: ("Rallyes ayant au moins autant de concurrents qu'un rallye donné",
        {'rallye': 'Paris-Dakar', 'annee': 2002},
        """SELECT rallye, annee, COUNT(*) AS nb_concurrents
FROM v_participant
GROUP BY id_rallye, rallye, annee
HAVING COUNT(*) >= (
    SELECT COUNT(*) FROM v_participant
    WHERE rallye = :rallye AND annee = :annee
)
ORDER BY nb_concurrents DESC, rallye, annee"""),

    5: ("Nombre de véhicules d'une marque sur un rallye pendant les dernières années",
        {'marque': 'Toyota', 'rallye': 'Paris-Dakar', 'nb_annees': 10},
        """SELECT r.annee, COUNT(*) AS nb_vehicules
FROM vehicule v
JOIN marque m   ON m.id_marque = v.id_marque
JOIN equipage e ON e.id_equipage = v.id_equipage
JOIN rallye r   ON r.id_rallye = e.id_rallye
WHERE m.nom = :marque
  AND r.nom = :rallye
  AND r.annee > EXTRACT(YEAR FROM CURRENT_DATE) - :nb_annees
GROUP BY r.annee
ORDER BY r.annee"""),

    6: ("Classement des équipages par étape",
        {'rallye': 'Paris-Dakar', 'annee': 2002},
        """SELECT num_etape, num_equipage, equipe, temps, disqualifie
FROM v_resultat_etape
WHERE rallye = :rallye AND annee = :annee
ORDER BY num_etape, disqualifie, temps"""),

    7: ("Nombre de participations à un rallye par concurrent",
        {'rallye': 'Paris-Dakar'},
        """SELECT nom, prenom, nb_participations
FROM v_participations
WHERE rallye = :rallye
ORDER BY nb_participations DESC, nom, prenom"""),
}

LIBELLES = {'rallye': 'Rallye', 'annee': 'Année', 'categorie': 'Catégorie', 'pays': 'Pays',
            'marque': 'Marque', 'nb_annees': "Nombre d'années"}


def executer(num, params):
    resultat = db.session.execute(text(REQUETES[num][2]), params)
    return list(resultat.keys()), resultat.fetchall()


def choix_parametres():
    # valeurs proposées dans les listes déroulantes du formulaire
    return {
        'rallye': db.session.execute(text("SELECT DISTINCT nom FROM rallye ORDER BY nom")).scalars().all(),
        'pays': db.session.execute(text("SELECT nom FROM pays ORDER BY nom")).scalars().all(),
        'marque': db.session.execute(text("SELECT nom FROM marque ORDER BY nom")).scalars().all(),
        'categorie': ['Auto', 'Camion', 'Moto'],
    }
