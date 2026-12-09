-- Requêtes du sujet


-- 1) Participants du Paris-Dakar 2000 en catégorie moto, par ordre alphabétique
SELECT nom, prenom, nationalite, num_equipage, num_course, marque
FROM v_participant
WHERE rallye = 'Paris-Dakar' AND annee = 2000 AND categorie = 'Moto'
ORDER BY nom, prenom;


-- 2) Nombre d'étapes se déroulant au Sénégal
SELECT COUNT(DISTINCT id_etape) AS nb_etapes
FROM v_etape_pays
WHERE pays = 'Sénégal';


-- 3) Étapes se déroulant au Sénégal
SELECT rallye, annee, numero, ville_depart, ville_arrivee
FROM v_etape_pays
WHERE pays = 'Sénégal'
ORDER BY rallye, annee, numero;


-- 4) Rallyes avec au moins autant de concurrents que le Paris-Dakar 2002
SELECT rallye, annee, COUNT(*) AS nb_concurrents
FROM v_participant
GROUP BY id_rallye, rallye, annee
HAVING COUNT(*) >= (
    SELECT COUNT(*) FROM v_participant
    WHERE rallye = 'Paris-Dakar' AND annee = 2002
)
ORDER BY nb_concurrents DESC, rallye, annee;


-- 5) Nombre de véhicules Toyota au Paris-Dakar sur les dix dernières années (par année)
SELECT r.annee, COUNT(*) AS nb_vehicules
FROM vehicule v
JOIN marque m   ON m.id_marque = v.id_marque
JOIN equipage e ON e.id_equipage = v.id_equipage
JOIN rallye r   ON r.id_rallye = e.id_rallye
WHERE m.nom = 'Toyota'
  AND r.nom = 'Paris-Dakar'
  AND r.annee > EXTRACT(YEAR FROM CURRENT_DATE) - 10
GROUP BY r.annee
ORDER BY r.annee;


-- 6) Classement des équipages par étape, Paris-Dakar 2002
-- false passe avant true : les disqualifiés sont à la fin, les abandons (temps NULL) juste avant
SELECT num_etape, num_equipage, equipe, temps, disqualifie
FROM v_resultat_etape
WHERE rallye = 'Paris-Dakar' AND annee = 2002
ORDER BY num_etape, disqualifie, temps;


-- 7) Nombre de participations au Paris-Dakar par concurrent
SELECT nom, prenom, nb_participations
FROM v_participations
WHERE rallye = 'Paris-Dakar'
ORDER BY nb_participations DESC, nom, prenom;
