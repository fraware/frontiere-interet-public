# Ce que les registres permettent de décider

28 décembre 2026 · [Choix préalables](PLAN_10.md) · [Complément de sélection](COMPLEMENT_10.md) · [Contrats](SUITES_10.md) · [Réutiliser les données](UTILISATION.md)

## Chercher une compétence

Le [catalogue](https://beta.gouv.fr/api/v2/startups.json) contient 679 identifiants. Dans [les 100 premiers lancements datés sélectionnés et les 53 autres](lancements.csv), le terme de lancement est celui du producteur. Il peut inclure une expérimentation restreinte. Il n’établit ni la mise en production générale ni l’effet du service. L’extension recense tous les identifiants ayant un tel événement au plus tard à la date d’arrêté. Elle est publiée à part dans la colonne serie après examen du premier ensemble.

1. Dans la série initiale, 76 fiches associent cet événement à une phase de réalisation, 23 n’apportent pas ce second élément et une appelle une vérification chronologique. Sur l’ensemble des deux séries, ces effectifs passent à 118, 31 et quatre.
2. La phase de réalisation signifie qu’au moins une entrée en construction, accélération, consolidation, exploitation ou transfert est datée. Les événements de 2027 sont exclus. Un lancement inscrit après un abandon est réservé. C’est le cas de SELFIM, Écol-lieu, Formation civique et Oriane. Une réouverture ou une erreur de date reste possible.
3. Trois pages annoncent que leur description est provisoire et générée par IA, [Projets](https://beta.gouv.fr/startups/projets.html), [Messages](https://beta.gouv.fr/startups/messages.html) et [Espace membre](https://beta.gouv.fr/startups/espace-membre.html). Leurs dates restent au registre. Elles sortent du répertoire opérationnel.

Le [répertoire](metiers.csv) retient 115 réalisations déclarées. Les huit [épreuves par activité](epreuves.csv) précisent la condition de transposition, le travail à refaire et la mesure proposée. La vue SQL repertoire les joint aux fiches nominatives. 69 références mentionnent un dépôt de code. Les droits, les versions exécutables et les disponibilités sont à vérifier. Aucun de ces chiffres ne mesure des équipes mobilisables. Les douze références antérieures restent distinctes, sans addition automatique.

Pour une direction, chercher une opération puis exiger une épreuve sur une situation locale. Pour un entrepreneur, rechercher les tâches pour lesquelles l’outillage de reprise est absent après examen du code et du service. Pour le chercheur, conserver les abandons et les dossiers incertains. Exemple, un transfert de service appelle un essai du repreneur sur un nouveau dossier et une vérification des appuis maintenus.

## Devenir de cinquante expérimentations

[Table individuelle](cohorte.csv). Prendre comme origine la première construction déclarée entre 2022 et 2024. La phase de construction est ici un indicateur d’entrée en expérimentation. Chaque projet dispose de 365 jours de recul calendaire. L’intersection avec le registre de lancement compte douze projets. Le tirage n’est représentatif ni de toute l’administration ni des projets absents du catalogue.

| Au cours des 365 jours suivant l’entrée | Nombre | Lecture |
|---|---:|---|
| Dernier nouveau jalon d’accélération | 7 | Changement de phase documenté |
| Dernier nouveau jalon d’abandon | 11 | Arrêt déclaré dans la fenêtre |
| Aucun nouveau début de phase daté | 32 | Maintien et absence de mise à jour restent indiscernables |

À la date d’arrêté, les derniers jalons disponibles sont 16 abandons, 9 transferts, 9 constructions, 8 accélérations, 5 consolidations et 3 exploitations au sein du réseau. Les durées de suivi diffèrent. Comparer les trajectoires à horizon commun. Un transfert ne démontre pas la capacité du repreneur. Les changements de phase ne renseignent pas l’usage mensuel. Le champ lancement_dans_annee inclut le jour initial.

Le contrôle compare les dates et libellés de 465 étapes dans 191 fiches HTML distinctes avec le flux du programme. Les deux canaux partagent un producteur. Les dates de lancement du flux ne sont pas toutes affichées sur les pages. Le relevé recoupe les calendriers des phases. Les dates de lancement restent déclaratives. Les noms officiels sont conservés dans les exports.

## Mesurer les omissions sans extrapoler le rappel

[Échantillon de 150 avis](sondage.csv). Population de 123 406 avis hors des 402 signaux déjà instruits. La lecture interne n’a repéré aucune demande explicite correspondant aux cinq domaines dans les titres. Deux titres insuffisants ont été examinés dans les extraits. 26-47176 concerne l’entretien d’installations de fluides médicaux. 25-140644 porte sur des articles à usage unique. Dans 26-89915, la recharge décrit le fonctionnement d’un véhicule. L’achat de bornes ne ressort pas de ce passage. Les 150 fichiers ont fait l’objet d’un rapprochement d’identifiant et d’une recherche textuelle complémentaire. Aucun examen humain indépendant n’est comptabilisé.

Sous l’hypothèse d’un tirage uniforme sans remise et d’un codage exact, l’inversion de la loi hypergéométrique donne une borne supérieure unilatérale à 95 % de **2 438 titres sur 123 406**, soit environ **1,98 %**. Si les deux titres insuffisants sont comptés comme omissions, cette borne monte à 5 103, soit 4,14 %. L’échantillon est trop petit pour estimer précisément une prévalence rare. Il ne justifie aucun chiffre de rappel du filtre. Les achats dont seul le cahier des charges mentionne la technologie restent hors de cette mesure. Le hachage rend la sélection déterministe, l’intervalle repose sur son assimilation à un ordre aléatoire.

Pour la réplication, remettre seulement les identifiants et objets dans un ordre aléatoire à deux personnes distinctes. Consigner le domaine, la justification et l’incertitude avant ouverture de la lecture interne. Conserver les désaccords.

## Vingt comparaisons fonctionnelles

[Quarante déclarations](fonctions.csv) · [Contrôle par paire](controle_paires.csv). Le premier filtre a rapproché la paie et le prépaiement. Après correction de cette erreur, quinze paires respectent les règles initiales. Les cinq suivantes acceptent aussi les codes avec clé après tiret. Le code publié dans le tableau conserve les huit premiers chiffres. Les deux groupes couvrent quarante SIREN distincts. Aucune paire du cycle précédent ne réutilise ces acheteurs.

L’écart absolu médian est de deux offres. Sept paires concernent des copieurs en location. Trois paires partagent un titulaire identifié, dont la paire 7 avec des objets très proches et une commande groupée possible. Dans dix paires, au moins une clé acheteur et marché recouvre plusieurs combinaisons de date et d’objet dans les fichiers de 2025. Les vingt comparaisons restent identifiées par mois et rang précis. Leur rattachement longitudinal par le seul numéro serait hasardeux. Après exclusion exploratoire des clés ambiguës et titulaires communs, neuf paires restent et l’écart moyen passe de 2,95 à 4 offres. Aucune sélection sur ce dernier contraste.

Les volumes, licences, prestations jointes et territoires diffèrent encore. Par exemple, la paire 17 compare l’entretien d’un outil de bibliothèque et la fourniture d’une solution. Vérifier les coûts de mise en place séparément. La paire 19 affiche 19 et 5 offres malgré une fonction de refonte et d’hébergement commune. Ces rapprochements servent à choisir les dossiers à lire. Ils ne mesurent aucun effet causal.
