# Vérifier le cycle 31

[Conclusions](ETUDE_31.md) · [Cycle 30](REPRODUIRE_30.md) · [Tests](../tests/test_cycle31.py)

Depuis une copie propre, avec Python 3.12, les dépendances de développement du dépôt, Git, Node, curl, Poppler et Tesseract avec le modèle anglais. Les commandes de génération remplacent les sorties. Examiner les différences avant conservation. Ne jamais substituer une collecte plus récente à une lecture historique.

## Calculs sur les observations conservées

~~~sh
python -m scripts.temporalite31
python -m scripts.essais31
python -m scripts.depenses31
python -m scripts.delais31
python -m scripts.archives21 > /tmp/reseaux31
python -m scripts.valeur31 /tmp/reseaux31
python -m pytest -q tests/test_cycle31.py
node tests/tresorerie31.cjs
~~~

Le premier calcul ordonne les trois relevés du cycle 28, les deux du 29, les trois du 30 et les deux lectures nationales du 31. Le second contrôle l’archive commune, les six cellules par application, les couples suppression et récupération, les empreintes des fichiers de verrouillage et les parcours. Le rejeu économique reconstruit les prédictions historiques du cycle 27. La fenêtre d’apprentissage de chaque observation se termine avant la date de prévision, marge comprise, et exclut le même acheteur normalisé. Les vérifications ne modifient pas le registre prospectif.

## Recharge

La [publication QualiCharge](https://www.data.gouv.fr/api/1/datasets/6818bce2d9af175f6e01a1b2/) donne les deux ressources amont. Le fichier statique national distingue aussi [Alizé](https://www.data.gouv.fr/api/1/datasets/64c28634468d0d94dd98405e/). La [documentation du producteur](https://www.qualicharge.beta.gouv.fr/foire-aux-questions/) distingue les statuts des sessions de recharge. Les dates comparées ici sont celles des messages.

Les six fichiers bruts sont décrits dans [sources31.csv](sources31.csv). Les deux couples ont été lus vers 10 h 37 min 32 s et 10 h 39 min 13 s UTC, puis 10 h 41 min 10 s UTC. Les éléments utiles au recalcul des bornes sont conservés dans points31.csv. Les flux changent. La reconstitution des 94 657 témoins statiques et la comparaison de toutes les colonnes exigent les octets d’origine, dont les empreintes sont conservées. Les six fichiers complets ne sont pas inclus. Les commandes suivantes s’appliquent à un répertoire contenant les six fichiers nommés dans le manifeste, après comparaison des SHA-256.

~~~sh
python -m scripts.transmission31 /tmp/flux31
python -m scripts.contrecalcul31 /tmp/flux31
~~~

La seconde implémentation, avec pandas 2.2.3, relit les CSV, recalcule les quatre cellules par région et opérateur, compare les lignes entières pour les points franciliens de l’opérateur et vérifie les soldes économiques. Pour l’Île-de-France, utiliser les deux premiers caractères du code commune et les départements 75, 77, 78, 91 à 95. L’unité est l’identifiant itinérant unique. Les bornes sont le nombre en service divisé par le parc et un moins le nombre hors service divisé par le parc. Les messages absents, anciens ou indéterminés restent inconnus. Le périmètre des quatre groupes témoins est distinct du parc initial.

## Composants et reprise

[Exécution complète](https://github.com/fraware/frontiere-interet-public/actions/runs/53126698870) · [Sélection et protocole](../scripts/composants31.py) · [Environnement](../.github/workflows/composants31.yml)

Pour chaque cache, répartir les objets selon leur présence dans un autre cache, trier par taille puis chemin et couper chaque liste aux rangs entiers inférieurs d’un et deux tiers. Dans chaque cellule, retenir l’empreinte minimale du texte formé par 31, le nom et le chemin séparés par des barres obliques. Les exécutions utilisent des copies neuves et vérifient les SHA-512. Le temps commence après la copie de l’environnement et le retrait, avant la restitution éventuelle. Il inclut le parcours technique de chronometre21. Les populations comptent des objets par application, avec doublons entre applications.

~~~sh
python -m scripts.paquets31 /tmp/paquets31
python -m scripts.pieces31 /tmp/pieces31
~~~

Le premier script récupère les archives npm sans exécuter leur contenu et vérifie aussi le nom et la version du manifeste. Le second récupère les cinq PDF municipaux, calcule les empreintes et contrôle les blocs de texte des trois marchés de lampes par reconnaissance optique. Comparer les empreintes avec les tables versionnées. Revoir visuellement les pages PDF 29, 48 et 51, indépendamment de la pagination imprimée. Ne pas confondre les références 21/011 et 22/161 avec 21/012 et 22/162. Seule la pièce de 2026 a également été relue dans une [copie distincte](https://politique.pappers.fr/commune/document/06e8ffa3f7fcc1f9477758ec4c0b0de6).

## Comptabilité et nominations

Les actes de Cournonterral et Pernes sont transcrits manuellement. Vérifier la délibération D2026-01 page 2 et DM2023-10 pages 3 et 4 avec les [originaux](actes31.csv). Les sources antérieures figurent dans actes29.csv et actes30.csv. Le rapprochement porte sur le groupe scolaire et sur le lot 04 de la place de la Juiverie. L’avenant d’une autre entreprise du même chantier ne vaut pas règlement de ce lot.

À Cordemais, le [tableau des dépenses](https://www.cordemais.fr/medias/2026/04/2026-041-CM-21-04-2026-PVS-Frais-de-fonctionnement-des-ecoles-publiques.pdf#page=12) alimente les six postes. Pour une dépense D et un volume N, multiplier la variation de D par la moyenne des inverses des volumes, puis la variation de 1/N par la moyenne des dépenses. La somme rejoint la variation de D/N en fractions exactes avant conversion en centimes par repas. Les valeurs vides de perimetres31.csv sont inconnues ou non séparables. Les montants montpelliérains sont approximatifs. Les 108 centimes résiduels à Mûrs-Erigné sont calculés par différence.

Les [ouvertures et nominations](delais31.csv) sont indexées par session et voie. Utiliser la date de signature de l’arrêté et celle du décret, sans les confondre avec la parution au Journal officiel. Les deux dates d’effet et de décision sont reprises de nominations29.csv. Une même date collective n’identifie aucun agent. Les pages du ministère et du Journal officiel n’ont pas toutes pu être rouvertes directement. La [note ministérielle de 2025](https://www.economie.gouv.fr/files/files/directions_services/cge/note-presentation-EP2025.pdf) et les copies des arrêtés permettent des contrôles complémentaires. Ne pas assimiler ingénieurs des mines et ingénieurs de l’industrie et des mines.

## Publications et parcours

Chaque [reçu](observations31/integrations.json) est tiré du journal de la tâche indiquée. Comparer le SHA-256 de l’archive téléchargée à celui annoncé par GitHub. Depuis la révision base, lancer python -m scripts.integration31 suivi du nom de la source et du répertoire décompressé. L’index est temporaire, les fichiers de travail restent intacts. Comparer arbre et controle au reçu. La procédure ne certifie pas l’exactitude du contenu externe. Les reçus ne prouvent pas un téléchargement indépendant des trois archives.

[Mesures des trois machines](https://github.com/fraware/frontiere-interet-public/actions/runs/53127312520) et lecture locale dans observations31. Les essais distants sont rapprochés dans une fenêtre maximale de cinq minutes. Les refus d’accès sont isolés. Le script historique31 lit les fichiers rapprochement.json, refuse les doublons et applique les bornes du cycle 30. Les lacunes de collecte ne sont pas imputées. Pour le site, exécuter python -m scripts.edition31 avec le répertoire dist de la version 20 puis ouvrir arbitrage31.html. Les comparaisons de trésorerie utilisent des unités de 1/1200 euro et des paiements mensuels en fin de mois.
