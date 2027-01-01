# Reproduction du cycle 37

[Étude](ETUDE_37.md) · [Inventaire SHA-256](pieces37.csv) · [Éditions nationales](editions29.csv)

Le dossier privé Frontiere_Preuves_37.zip contient 46 pièces et l’inventaire. SHA-256 de l’archive `7478e22049c93fa662e585f91beef7d2d1942fa67f4330f274faed9244e63fc8`. Les fichiers bruts contenant des badges et les stocks logiciels ne sont pas redistribués. Les extractions détaillées restent à usage restreint. Les contrôles sur pièces archivées ne dépendent pas du maintien des réponses en ligne.

## Rejouer les résultats

À la racine du dépôt, utiliser Python 3.12, SQLite avec fonctions de fenêtre et unixepoch, xlrd 2.0.1, pytest et Node récent. Définir ZIP avec le chemin absolu de l’archive. Vérifier l’empreinte avant extraction.

```sh
set -eu
python -m scripts.preuves37 "$ZIP"
d=$(mktemp -d)
unzip -q "$ZIP" -d "$d"
python -m scripts.belib37 "$d"
python -m scripts.bornes37 "$d"
python -m scripts.marches37 "$d"
python -m scripts.mesures37 "$d"
python -m scripts.verifier37 "$d"
node tests/reserve37.cjs
python -m pytest -q -o addopts='' tests/test_cycle37.py
git diff --exit-code -- 'demande/*37.csv'
```

Le contrôle des empreintes compare les octets à ceux archivés. Il ne valide pas les déclarations des producteurs. Les tests de cohérence, les contre-calculs et les nouvelles exécutions restent des contrôles internes.

## Recharge

- [Sessions et notice du producteur](https://www.data.gouv.fr/datasets/belib-reseau-parisien-de-bornes-de-recharges-accelerees-22-kw-ac-dc-pour-vehicules-electriques), [inventaires historiques](https://www.data.gouv.fr/datasets/bornes-de-recharge-du-reseau-belib) et [extrait parisien](https://opendata.paris.fr/explore/dataset/belib-points-de-recharge-pour-vehicules-electriques-donnees-statiques/). Les URL de téléchargement et empreintes des onze originaux figurent dans historiques.json. Pour refaire les extractions dans un espace privé, restituer ces onze fichiers selon leurs chemins sous un répertoire source contenant aussi historiques.json. Passer ce répertoire en second argument à scripts.belib37. Le script contrôle les empreintes avant de réécrire les trois dérivés. Les CSV n’ont pas tous le même séparateur.
- Le numéro et la voie sont normalisés. Les coordonnées manquantes, hors de la région ou nulles ne permettent pas de retenir un site. Les candidats sont filtrés avant arrondi par distance de grand cercle sur une sphère de rayon 6 371 km. Le second calcul utilise les cordes cartésiennes. Les rapprochements de 2016 restent textuels. Aucun identifiant de prise historique n’est transféré à un matériel actuel.
- Joindre les profils par identifiant de session. Distinguer une répétition sur la même prise de supervision d’un chevauchement sur le même point. Retirer les deux côtés du conflit. Le rapprochement avec les 6 743 transactions impose un unique enregistrement par nom de zone, début, fin et énergie, sans supposer que les numérotations des prises sont interchangeables. Ces exports peuvent partager une origine.
- Les exclusions sont appliquées dans l’ordre du générateur de scripts/bornes37.py. Les intervalles doivent se suivre exactement, les index être croissants au sens large et la fin correspondre à la clôture. L’énergie est le dernier cumul. Le scénario prudent déduit le premier relevé et écarte les séries dont une différence ultérieure implique plus de 22 kW. Une latence est calculée par intervalle entre createDate et ts + d. Les valeurs négatives sont rejetées. Les seuils portent sur le maximum de la session.
- Pour chaque session, E Wh à puissance bornée par P kW impliquent au moins 3,6 E / P secondes de service. Après élimination des chevauchements on additionne ces durées. Si au plus k sessions retenues sont fausses, retirer les k plus grandes contributions minimise la somme restante. Le dénominateur fixe de 107 × 61 × 86 400 secondes conserve tous les silences. Ce minorant n’exige aucune hypothèse de données manquantes au hasard. Il dépend des plafonds et de l’intégrité des mesures restantes. Il ne s’étend pas aux points jamais observés. SQL recalcule les effectifs, énergies et 60 minima par fenêtres et jointures.

## Reprise et décision

Les [sources applicatives](reprise19.csv) sont vérifiées par SHA-256 et les [outils](outils37.csv) par intégrité npm. Les métadonnées de [node-postgres](https://github.com/brianc/node-postgres) et [Postgres.js](https://github.com/porsager/postgres) attribuent les projets à Brian Carlson et Rasmus Porsager. L’indépendance établie porte sur l’implémentation et la maintenance déclarée. Les dépendances d’infrastructure communes subsistent.

Relancer la [procédure](../.github/workflows/restaurer37.yml) uniquement sur des machines jetables sans secrets. Elle supprime les installations préparatoires locales, limite le chemin de recherche, vérifie l’absence des six commandes et restaure les outils depuis des archives en ne conservant que la boucle locale. Le système d’exploitation n’est pas reconstruit. Les tests portent sur les migrations et la suite Mocha d’Agréments, la construction et le contrôle d’Estime, puis la construction et le contrôle HTTP de Suite territoriale. Le pilote de remplacement ne vise que l’interface sollicitée par les tests. Les temps individuels excluent la préparation du stock en ligne et la restauration commune des outils.

La programmation dynamique mémorise le nombre de périodes restantes, le stock et le budget. Elle essaie chaque ajout entier finançable avant le tirage. Elle ajoute au coût immédiat la moyenne pondérée des deux valeurs futures. À zéro période, le coût est nul. L’induction sur l’horizon établit l’optimalité dans ce modèle fini. Le calcul emploie des entiers arbitraires de dénominateur 100 à la puissance du nombre de périodes. L’arrondi intervient à l’affichage. Le [contre-calcul](../tests/reserve37.cjs) énumère les décisions conditionnelles à deux périodes. La [page](arbitrage37.html) est générée à partir de la version 36 par scripts.edition37 avec en argument le répertoire du site précédent.

## Marchés et services

- Avec ijson 3.6.0, télécharger les six éditions nommées dans editions29.csv. Lancer `python -m scripts.archives37 DOSSIER_DECP selection.jsonl` vers un fichier inexistant. Vérifier l’identité avec la décompression de finance/selection.gz. Le programme contrôle tailles, empreintes historiques SHA-1 et effectifs avant exploitation. Les 2 498 481 lignes contiennent des répétitions. La sélection conserve 7 964 lignes pour les trois analyses.
- [TED 302920-2020](https://ted.europa.eu/fr/notice/302920-2020/pdf), lots 1 à 11. Comparer les lignes 288434 et 451197 avec les décisions 2506668 et 2506670 du [lot de février 2026](https://opendata.justice-administrative.fr/DTA/2026/02/TA_202602.zip). En Touraine, contrôler les pages 3 à 5 du protocole 22003T01 et les lignes 654380, 161492, 1276 et 6120. Les montants transcrits sont contrôlés par sommes en centimes. Garder distincte l’ordonnance 2502490 du [lot de juin 2025](https://opendata.justice-administrative.fr/DTA/2025/06/TA_202506.zip).
- Filtre exploratoire des acheteurs dont le numéro commence par 21 et des codes CPV commençant par 31. Cette règle n’est pas une certification du statut municipal. Clé de référence formée du SIRET acheteur, de la référence et de la date de notification. Parmi 4 396 clés de 2019 à 2025, retenir les 4 116 avec un seul titulaire stable entre éditions et identifiants à 14 chiffres satisfaisant le contrôle de Luhn. Ce contrôle ne prouve pas l’existence légale. Deux suffixes de modification peuvent encore désigner une même opération. Publication retenue à la première date déclarée disponible.
- Concentration par acheteur au niveau SIREN, somme des carrés des fréquences multipliée par 10 000. Simulation des regroupements 758200257 et 494800196, puis 308403955, 956500367 et 824484653. Voir les [avis BODACC](https://www.bodacc.fr/) A201902281522, A202200811746 et A20220195608. Un projet de fusion ou un apport ne date pas à lui seul un transfert effectif des contrats. Les résultats restent des sensibilités.
- [Sondes](../scripts/serie37.py) sur trois pages d’entrée et leurs ressources publiques. Les contrôles portent sur le contenu décrit dans chaque ligne. Les ASN sont vérifiés avant et après le passage. Comparaison dans une fenêtre maximale de 120 secondes, avec deux ASN au moins. Un refus simultané à une réussite reste distinct d’un contenu invalide ou d’erreurs serveur concordantes. Les intervalles entre deux vagues ne sont pas observés.
