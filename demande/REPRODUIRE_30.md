# Reproduire le cycle 30

[Résultats et limites](ETUDE_30.md) · [Données du cycle 29](REPRODUIRE_29.md) · [Tests](../tests/test_cycle30.py)

Depuis la racine, Python 3.12, environnement de test du dépôt, Git, curl, pdftotext et Node. Les commandes de collecte écrasent les tables dérivées. Travailler dans une copie propre et examiner le résultat de git diff. Plusieurs sources sont révisables.

~~~sh
python -m pytest -q tests/test_cycle30.py
node tests/credits30.cjs
mkdir -p /tmp/frontiere30
python -m scripts.marches30 /tmp/frontiere30
python -m scripts.liaisons30 /tmp/frontiere30/avis
python -m scripts.seuils30 /tmp/frontiere30 2027-01-01
~~~

## Sources et contrôles

- [Bourg](https://www.bourgenbresse.fr/205-marches-publics.htm) et [BOAMP](https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/). Les pages des PDF, empreintes et liens figurent dans listes30.csv. Les avis proviennent de deux recherches sur objet et acheteur. La deuxième commande relit les huit identifiants séparément, compare les empreintes des objets JSON triés et confronte les dates aux données essentielles du cycle 29. Les deux voies interrogent la même source. Un changement de métadonnée suffit à invalider une empreinte. Les consultations manquantes sous un autre libellé échappent à la recherche.
- [Journal horaire figé](https://github.com/fraware/frontiere-interet-public/tree/0dabbb1ed2f3a98735423abfa6dadcfbe14c7213/mesures/irve). Extraire le répertoire mesures/irve à cette révision et lancer la commande ci-dessous. Le fichier par heure est contrôlé par campagne27. Les cinq lectures détaillées sont conservées sous observations29 et observations30. Le flux dynamique ne permet pas de redemander les mêmes octets historiques. Un second décompte sur les cinq CSV bruts a retrouvé les effectifs par préfixe et par seuil. Les fichiers compacts conservent les empreintes et les états utiles.
- [Reprise par composant](https://github.com/fraware/frontiere-interet-public/actions/runs/53122561638). Les trois identifiants de tâches dans observations30/composants.json rattachent les douze mesures à leurs journaux. Télécharger les trois archives de reprise19.csv sous les noms composés de la colonne id suivie de 30.tgz. L’inventaire vérifie les SHA-256 et les empreintes des objets retirés. Pour répéter l’essai complet, lancer la procédure Reprise par composant sur machines jetables. Les temps varient.
- [Contrôles fonctionnels](https://github.com/fraware/frontiere-interet-public/actions/runs/53123360775). Deux lectures locales et deux distantes sont conservées. Au-delà de cinq minutes, la comparaison devient asynchrone. Seules les erreurs 500, 502, 503 ou 504 concordantes ouvrent un épisode. Les bornes supposent un incident unique entre succès. Une borne supérieure vide signifie que les constats ne permettent pas de la calculer.
- Les deux actes, les comptes et les ouvertures sont sourcés ligne à ligne dans actes30.csv, repas30.csv, flux30.csv et nominations29.csv. Les PDF repris par Pappers sont des copies. À Cournonterral, le SHA-256 du PDF municipal est 2378c04c33afe827aee6560e8a33687cb069fe4eb33132e19fade0515b7b0445. Les deux fichiers diffèrent au niveau des octets. Vérifier les pages 2 et 3. Les rapprochements par voie sont décalés d’un an par hypothèse. Les montants comptables sont exprimés en centimes, les montants des avis et des simulations en euros.
- Télécharger le CSV indiqué dans observations30/offres.json puis le nommer offres.csv. Le traitement vérifie l’empreinte avant de relever les sept références. Il ne publie aucune fiche individuelle supplémentaire.

~~~sh
python -m scripts.heures30 /tmp/frontiere30/mesures/irve 2027-01-01T10:00:00Z
python -m scripts.technique30 /tmp/frontiere30
python -m scripts.cohortes30 /tmp/frontiere30/offres.csv
~~~

## Décisions

Le calcul des seuils vérifie gel26.json puis reprend l’évaluateur existant. Pour une notation ultérieure, remplacer le premier paramètre par le répertoire d’archives BOAMP et le second par la date de coupe. Comparer les règles sur les mêmes unités évaluables. Le gain réalisé par alerte vaut 1 000 fois l’indicateur de l’événement moins le coût. Ne jamais convertir une fenêtre incomplète en absence d’événement. Les seuils de 1, 2 et 3 % sont prospectifs et illustratifs.

Le calculateur énumère les couples début et fin. Aucun emprunt entre exercices. Les coûts de démarrage et de retour sont en début d’année. Le test Node compare 27 cas à prix fixe au calcul indépendant du cycle 22, puis vérifie les contraintes sur les branches. Pour reproduire la publication sur une copie de la version 19 du site, lancer python -m scripts.edition30 suivi du chemin de son répertoire dist.

## Procédures de publication

[Référentiel](https://github.com/fraware/frontiere-interet-public/actions/runs/53123122873), [surveillance](https://github.com/fraware/frontiere-interet-public/actions/runs/53123122883) et [besoins](https://github.com/fraware/frontiere-interet-public/actions/runs/53123630410). Les [empreintes des archives](propositions30.csv) proviennent des journaux de dépôt. Elles n’attestent pas une seconde récupération indépendante. Conservation de 14 jours pour les propositions. La surveillance a signalé huit alertes sur quinze sources. La première proposition de besoins omettait l’import des offres. La dernière vérifie 135 fichiers après relèvement du plafond.

Pour examiner une archive décompressée, vérifier son empreinte avant décompression, puis exécuter sha256sum -c controle dans le répertoire extrait. Dans une copie propre au commit inscrit dans base, contrôler git apply --check puis examiner le correctif avant application locale et vérifier le fichier empreintes avec sha256sum -c. Une proposition sans modification a un correctif vide. Ne pas appliquer un correctif sur une base différente.
