CREATE VIEW projets_documentes AS
SELECT * FROM lancements WHERE niveau = 'lancement et phase de réalisation';

CREATE VIEW consultations_suivies AS
SELECT c.id consultation, c.secteur, c.acheteur, c.objet, c.date publication,
       r.id avis_resultat, r.date publication_resultat, r.resultat, r.pdf
FROM avis_annuels c LEFT JOIN avis_annuels r
ON c.groupe = r.groupe AND r.classement = 'retenu' AND r.stade = 'résultat'
WHERE c.classement = 'retenu' AND c.stade = 'consultation';

CREATE VIEW bilan_paires AS
SELECT a.paire, a.serie, a.fonction, a.objet objet_a, b.objet objet_b,
       a.cpv=b.cpv meme_cpv, a.offres offres_a, b.offres offres_b,
       abs(a.offres-b.offres) ecart
FROM fonctions a JOIN fonctions b ON a.paire=b.paire AND a.rowid<b.rowid;

-- Exemples à exécuter sur la base produite
-- SELECT secteur,count(DISTINCT consultation) FROM consultations_suivies GROUP BY secteur;
-- SELECT nouveau_jalon,count(*) FROM cohorte GROUP BY nouveau_jalon;
-- SELECT service,fiche,epreuve FROM projets_documentes WHERE dernier_jalon='transfere';
-- SELECT * FROM bilan_paires ORDER BY ecart DESC;

CREATE VIEW repertoire AS
SELECT p.id,p.service,m.operation,e.activite,e.condition,e.test,e.mesure,
       p.lancement,p.dernier_jalon,p.fiche,p.depot_declare,p.epreuve,p.disponibilite
FROM projets_documentes p JOIN metiers m USING(id) JOIN epreuves e USING(famille);
