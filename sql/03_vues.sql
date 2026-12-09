-- Vues

-- concurrents avec leur équipage, rallye, équipe et véhicule
CREATE OR REPLACE VIEW v_participant AS
SELECT p.id_personne, p.nom, p.prenom, c.nationalite,
       r.id_rallye, r.nom AS rallye, r.annee,
       e.id_equipage, e.numero AS num_equipage,
       eq.nom AS equipe, eq.type_equipe,
       v.num_course, v.categorie, m.nom AS marque
FROM compose co
JOIN concurrent c  ON c.id_personne = co.id_personne
JOIN personne p    ON p.id_personne = c.id_personne
JOIN equipage e    ON e.id_equipage = co.id_equipage
JOIN rallye r      ON r.id_rallye = e.id_rallye
JOIN equipe eq     ON eq.id_equipe = e.id_equipe
LEFT JOIN vehicule v ON v.id_equipage = e.id_equipage
LEFT JOIN marque m   ON m.id_marque = v.id_marque;


-- étapes avec les pays traversés
CREATE OR REPLACE VIEW v_etape_pays AS
SELECT r.id_rallye, r.nom AS rallye, r.annee,
       et.id_etape, et.numero, et.ville_depart, et.ville_arrivee, et.distance_km, et.type_etape,
       pa.code AS code_pays, pa.nom AS pays
FROM etape et
JOIN rallye r   ON r.id_rallye = et.id_rallye
JOIN traverse t ON t.id_etape = et.id_etape
JOIN pays pa    ON pa.code = t.code_pays;


-- résultats de chaque étape avec l'équipage et son équipe
-- (le classement se fait avec un ORDER BY sur le temps)
CREATE OR REPLACE VIEW v_resultat_etape AS
SELECT r.id_rallye, r.nom AS rallye, r.annee,
       et.id_etape, et.numero AS num_etape,
       e.id_equipage, e.numero AS num_equipage, eq.nom AS equipe,
       res.temps, res.heure_arrivee, res.disqualifie
FROM resultat res
JOIN etape et    ON et.id_etape = res.id_etape
JOIN rallye r    ON r.id_rallye = et.id_rallye
JOIN equipage e  ON e.id_equipage = res.id_equipage
JOIN equipe eq   ON eq.id_equipe = e.id_equipe;


-- nombre de participations par concurrent et par rallye
CREATE OR REPLACE VIEW v_participations AS
SELECT p.id_personne, p.nom, p.prenom, r.nom AS rallye, COUNT(*) AS nb_participations
FROM compose co
JOIN personne p  ON p.id_personne = co.id_personne
JOIN equipage e  ON e.id_equipage = co.id_equipage
JOIN rallye r    ON r.id_rallye = e.id_rallye
GROUP BY p.id_personne, p.nom, p.prenom, r.nom;


-- équipages qui n'ont pas exactement 2 concurrents (la base ne peut pas l'empêcher, doit être vide)
CREATE OR REPLACE VIEW v_equipage_incomplet AS
SELECT e.id_equipage, e.id_rallye, e.numero, COUNT(c.id_personne) AS nb_concurrents
FROM equipage e
LEFT JOIN compose c ON c.id_equipage = e.id_equipage
GROUP BY e.id_equipage, e.id_rallye, e.numero
HAVING COUNT(c.id_personne) <> 2;
