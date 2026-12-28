# Frontière · Ce que les avis permettent de décider au 28 décembre 2026

## Un service de recharge absent du relevé initial

À Rouen, la [consultation du 11 mai 2025](https://www.boamp.fr/pages/avis/?q=idweb:25-52575) et le [résultat du 24 décembre](https://www.boamp.fr/telechargements/FILES/PDF/2025/12/25-141748.pdf) portent le même identifiant de procédure 40442424-056b-4c5b-bddc-3441a766b21a. Le second renvoie au premier. Le résultat cite Bouygues Énergies & Services, C25117, conclusion le 27 novembre 2025. Les 2 150 000 € HT plafonnent les commandes sur quatre ans, périodes éventuelles comprises. Vérifier la décision de reconduction avant de prévoir une remise en concurrence. Le PDF de résultat a pour empreinte SHA-256 48b03ed2cd79edd0653ddfdf653bdf93f3974910abc3c91824489f62cbf3b0e7.

Dans les données essentielles de la commande publique (DECP), décembre 2025, rang 62 208, la ligne 2025C2 mentionne le même objet, le même montant et une notification le jour de la conclusion. Acheteur 20002341400101, titulaire 77566487301366. Concordance forte. Garder les références distinctes jusqu’à confirmation de leur correspondance. Le marché 2026C25117 de mars 2026, rang 4 247, concerne le barrage de Ribou. Une recherche par suffixe aurait induit une erreur.

## Portée de la vérification interne

Du 1er octobre 2025 au 30 septembre 2026, 402 avis repérés et 123 406 écartés. Aux 150 avis du tirage initial contrôlés sur PDF ont été ajoutés 600 autres avis tirés par ordre d’empreinte sur le solde de 123 256. La clé de tri reprend la révision antérieure. Lecture13 conserve les empreintes des réponses JSON normalisées par collecte12. Recherche lexicale dans le titre et les données structurées des 750 avis, puis lecture des cinq signaux. Une omission confirmée dans le complément. Les 745 absences de signal restent sans qualification humaine exhaustive. Pas d’estimation de rappel. Pour une lecture extérieure en aveugle, distribuer uniquement les originaux et des codes aléatoires avant toute consultation de ces résultats. Documenter une éventuelle exposition préalable.

La recherche élargie après cette découverte identifie 138 autres titres par rapport au relevé initial de 1 198 sur trois exercices, dont les deux avis de Rouen. 66 des 138 relèvent du dernier exercice. Le filtre sur les carburants, cartes et péages signale 98 objets potentiellement mixtes. Les catégories restent exploratoires. Ne pas additionner ces résultats au sondage. La règle prospective ajoute les services de recharge ouverts mentionnant ensuite un véhicule, une motorisation électrique ou hybride ou la mobilité. Les 111 signaux au 27 décembre restent inchangés.

## Trois vérifications avant de lire un prix

1. Contrôler le périmètre. Les 20 paires de strictes regroupent 40 acheteurs et 16 fonctions. Même fonction textuelle, code CPV, durée, procédure, nature, forme et type de prix, technique et modalités d’exécution. Acheteurs distincts et titulaires sans SIREN commun dans chaque paire. Écart de notification au plus égal à 180 jours. Rapport de montants au plus égal à deux. Cette dernière restriction sélectionne sur le résultat et réduit la dispersion. Onze paires étaient présentes dans les cinquante précédentes. Six concernent l’assurance. Après inspection, trois fonctions ont été retirées pour ambiguïté de périmètre (copieurs, collecte de déchets et papier). Ce choix rétrospectif exclut une interprétation confirmatoire. Comparer les bordereaux, volumes, options, garanties et prestations incluses avant tout classement.
2. Distinguer les états successifs. Les 149 lignes de etats13 couvrent 48 clés acheteur et référence. Deux clés recouvrent des identités divergentes. Six clés comportent au moins une modification dans 20 états cumulés. Quatre mentions de reconduction concernent une seule référence du Var. Les liens aux avis restent des pistes. Une date concordante seule ne valide aucune attribution.
3. Vérifier la réception. Dans le Var, rapprocher une commande de la période 612T et sa réception signée. À Paris, isoler la télérelève à 4 M€ du centre de contact à 1 065 000 € malgré la clé commune. En Sarthe, 145 403,70 € HT au BOAMP contre 120 593,50 € déclarés. Le facteur hypothétique 1,20 laisse 691,50 € inexpliqués. Demander le détail signé, les avenants et le procès-verbal du véhicule. Aucune chaîne close. Voir [états et références](SUITES_10.md) et [empreintes mensuelles](decp.json).

## Compétences, expérimentation et coût de sortie

Le répertoire associe 115 opérations à leur fiche, phase, condition de transfert, épreuve proposée et mesure. Parmi 69 adresses techniques, 51 guides ont été lus. Dix restaurations concernent une ressource limitée. La capacité du service destinataire à reprendre l’activité reste à éprouver. Sur 50 expérimentations suivies depuis la construction, sept accélérations et onze abandons sont documentés à un an. Parmi les 32 autres, 23 présentent ensuite un jalon et neuf restent indéterminées. Les phases publiées ne mesurent ni l’usage ni la persistance du savoir-faire.

Dans le simulateur, inscrire la transition au départ, l’appui récurrent chaque année et la sortie en fin de période. Multiplier la probabilité annuelle de perte par le coût conditionnel de reconstitution, avec un incident au plus par an et une exposition constante. Déduire les postes déjà couverts par l’appui. Tester les hypothèses hautes et basses. Les coûts de reprise restent à mesurer sur données de service. Les [séances](../docs/PILOTES_10.md) restent proposées. Aucun résultat professionnel ou administratif recueilli.

## Réutilisation

Depuis /v3/index.json, résoudre les noms de fichiers relativement au catalogue. Requête GET, JSON UTF-8. Chaque ligne est un objet de chaînes. Le fichier frontiere.sqlite reprend exactement les sept tableaux en texte. Une cellule vide indique une information absente. Ne pas sommer les déclarations mensuelles. Pour repérer les dossiers à reprendre dans SQLite, exécuter

```sql
SELECT acheteur, marche, count(*) AS etats, max(CAST(modifications AS INTEGER)) AS maximum_declare
FROM etats13 WHERE variantes='1' GROUP BY acheteur, marche HAVING maximum_declare>0;
SELECT c.service,c.fiche FROM cohorte c JOIN apres365 a USING(id) WHERE a.premier='inconnu';
SELECT operation,condition,test,mesure FROM realisations WHERE restauration='identique';
```

Dans un dossier de travail neuf avec Python 3.11 ou supérieur, à partir des registres du dépôt, exécuter python -m scripts.edition12 sortie CACHE_HEBDOMADAIRE puis python -m scripts.edition13 sortie. Le cache contient les 13 réponses hebdomadaires DILA du 1er octobre au 27 décembre 2026 nommées par date de début ISO. Omettre cet argument pour relire la source courante, susceptible de révisions. Pour reconstruire uniquement v3, créer un dossier vide puis lancer edition13. Le portail complet utilise aussi v1 et v2.

Pour réexaminer les sources, suivre ces commandes depuis la racine après préparation des archives BOAMP quotidiennes, des éditions DECP dont les empreintes figurent dans decp.json et des PDF de sondage.csv nommés par identifiant. Les extractions temporaires restent hors dépôt. La vérification des rangs compte à partir de un.

```sh
python -m scripts.extraire13 DECP EXTRAITS
python -m scripts.paires13 EXTRAITS
python -m scripts.achats13 EXTRAITS
python -m scripts.relire13 DECP
python -c "from scripts.collecte12 import collecter,lire,Path; collecter(Path('INITIAL'),[r['id'] for r in lire('sondage.csv')])"
python -m scripts.echantillon13 COMPLEMENT
python -m scripts.omissions13 INITIAL COMPLEMENT PDF
python -m scripts.extension13 EXTENSION
python -m scripts.controle_fiches FICHES
```
