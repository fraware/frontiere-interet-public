# Refaire l’analyse ou préparer une veille

Les données de la branche sont publiques dans les CSV et interrogeables après génération locale. Le répertoire comporte 115 pistes. Les exercices de décision restent locaux. Les données saisies pour un diagnostic ne font pas partie des exports.

## Explorer hors connexion

Ouvrir index.html dans le dossier décompressé. Les quatre collections portent sur les compétences, les projets suivis, les achats et les vingt comparaisons. Les sources s’ouvrent en ligne uniquement sur demande. Dans la veille, sélectionner un domaine et éventuellement un stade, une expression du titre ou un nom d’acheteur. Exporter le profil. Le navigateur n’enregistre aucune alerte à distance.

Dans la base SQLite, conserver les identifiants en texte et distinguer un champ vide d’un zéro. Les montants sont des chaînes décimales dans tous les exports. Les convertir explicitement à la précision souhaitée après contrôle du périmètre. Les dates sont au format ISO quand le jour est connu. Les données brutes conservent les codes de phase du producteur. « transfere » signifie transfert déclaré et « opere » exploitation dans le réseau. Les questions ci-dessous portent sur les publications et les activités, pas sur des paiements.

```sql
SELECT activite, COUNT(*) AS projets FROM repertoire GROUP BY activite;
SELECT service, operation, test, mesure, fiche FROM repertoire WHERE activite='Instruction';
SELECT nouveau_jalon, COUNT(*) FROM cohorte GROUP BY nouveau_jalon;
SELECT * FROM consultations_suivies WHERE consultation='26-25713';
SELECT * FROM bilan_paires ORDER BY ecart DESC;
```

## Produire une édition

À la racine du dépôt, Python 3.11 ou ultérieur. Sans dépendance externe pour les CSV, JSON et SQLite. Ajouter PyArrow pour les fichiers Parquet et l’option --parquet à la première commande. Chaque dossier de destination doit être neuf. Les vues SQL sont incluses dans SQLite. Le manifeste contrôle les fichiers de données et de requêtes. Les interfaces sont ajoutées ensuite.

```sh
python -m scripts.diffusion edition
python -m scripts.explorer edition
python -m scripts.diffusion juillet --profil demande/profil.json --jusquau 2026-07-31
python -m scripts.diffusion septembre --profil demande/profil.json --precedent juillet/etat.json
```

Le profil d’exemple sélectionne les avis d’IA. L’essai rétrospectif produit 87 éléments jusqu’à juillet, puis dix supplémentaires et zéro à édition constante. Ce test utilise la classification annuelle finale. Il ne simule pas la connaissance historique des corrections. Le fichier veille.xml est un flux RSS local à consulter ou à importer dans un lecteur compatible. Le fichier etat.json permet le calcul des différences suivantes. Les avis sortis de la sélection y sont listés séparément. Leur disparition ne prouve aucune annulation. Aucun envoi ni interrogation périodique d’un serveur n’est activé.

Pour une nouvelle édition complète de même schéma, passer --avis chemin/avis_annuels.csv avec le dernier état. Utiliser un nouvel état après changement de profil. Chaque critère d’une même liste est une alternative. Les listes sont cumulatives. La correspondance recherche une suite de mots entiers, sans distinction d’accent ni de casse, dans le titre et le nom de l’acheteur. Un groupe sélectionné entraîne ses autres avis, sous réserve du stade demandé. Vérifier la clôture sur le profil d’acheteur. Les données se terminent en septembre 2026.

## Reconstruire les tables

[Plan](PLAN_10.md) et [manifeste DECP](decp.json). Les sources attendues sont les extraits BOAMP nommés par numéro d’avis, les fichiers de déclaration mensuels du manifeste, le catalogue JSON figé, les pages HTML nommées par identifiant de service sans extension et les 150 extraits du sondage. Les versions courantes peuvent différer. Les empreintes détectent ce changement. Les extraits ne sont pas redistribués ici. La lecture du catalogue tolère les sauts de ligne littéraux dans les chaînes. La génération des tables suivantes remplace les CSV correspondants dans une copie de travail.

```sh
python -m scripts.echantillons catalogue.json fiches sondage
python -m scripts.controle_fiches fiches
python -m scripts.fonctions_achats decp
python -m scripts.controle_paires decp
python -m scripts.longitudinal pdf decp
python -m pytest tests/test_cycle_dix.py
```

Poppler est nécessaire au rapprochement PDF. Les fichiers DECP demandent environ 2,8 Go sur disque et sont lus mois par mois. Prévoir plusieurs minutes. Les classifications d’opérations, les épreuves et les annotations de lecture sont des décisions éditoriales et demandent une relecture. Le répertoire et la cohorte s’appuient sur le [programme beta.gouv.fr](https://beta.gouv.fr/approche/). Les rapprochements mobilisent le BOAMP et les [données essentielles consolidées](https://www.data.gouv.fr/datasets/donnees-essentielles-de-la-commande-publique-fichiers-consolides). Voir les conditions de réutilisation du dépôt et de chaque producteur.
