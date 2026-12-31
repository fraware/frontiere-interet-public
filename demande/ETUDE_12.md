# Quels achats se répètent réellement ?

28 décembre 2026 · [Veille](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/#veille) · [Acheteurs récurrents](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/#retours) · [Échéances](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/#calendrier) · [Catalogue v2](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v2/index.json)

## Lire une échéance avant de prospecter

À Bordeaux Métropole, l’avis [26-5794](https://www.boamp.fr/telechargements/FILES/PDF/2026/01/26-5794.pdf), section 5, fixe au 13 avril 2027 la fin prévue de la période initiale. Le [résultat 26-33157](https://www.boamp.fr/pages/avis/?q=idweb:26-33157), sections 5 et 6, indique CEPECA, la référence 2026g0125m et une conclusion le 31 mars 2026. Trois reconductions tacites d’un an sont prévues, avec une durée maximale de quatre ans. Avant de mobiliser une équipe commerciale, rechercher une éventuelle décision de non-reconduction. La date de notification effective reste à vérifier.

Pour Orléans Métropole, les avis [25-118641](https://www.boamp.fr/pages/avis/?q=idweb:25-118641) et [26-11431](https://www.boamp.fr/pages/avis/?q=idweb:26-11431) indiquent une période de douze mois à partir du 17 mars 2026 et trois reconductions possibles. Le 17 mars 2027 est une borne calculée. Le détail quantitatif estimatif du résultat ne mesure pas les quantités exécutées.

Le [calendrier](calendrier.csv) couvre 358 lignes de lots de 142 avis. Pour 2027, 101 lignes issues de 27 avis et 25 groupes, dont 61 lignes avec un bloc de renouvellement repéré. Le calcul retient le début et la fin annoncés, à défaut une durée entière en mois. Il ignore les durées dépourvues de début et les autres unités. Les dates ne sont pas corrigées automatiquement en présence d’une suite. Vérifier les résultats et avenants, les annulations et les rectificatifs avant utilisation. Le rappel six mois plus tôt est un choix de veille.

## P1.1.7 et P1.1.8 · Du titre à la procédure

Les trois fichiers de [2023](notices2023.csv), [2024](notices2024.csv) et [2025](notices2025.csv) commencent au 1er octobre de l’année indiquée. Comparaison des 1 198 avis à la [DILA](https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/), sur identifiant, date et libellés normalisés de l’objet et de l’acheteur. Aucun écart sur ces champs. Les deux représentations viennent du même producteur. L’empreinte de notice porte sur l’enregistrement JSON à clés triées, celle du PDF sur le fichier reçu. Sur les 796 titres des deux exercices anciens, 672 extraits PDF ont aussi été contrôlés par leur numéro d’annonce. Les 124 autres disposent de la notice structurée. Les 402 avis du dernier exercice conservent leur classement éditorial antérieur.

| Nature déclarée | 2023–24 | 2024–25 |
|---|---:|---:|
| Consultations | 261 | 254 |
| Résultats | 101 | 110 |
| Corrections | 32 | 31 |
| Annulations | 1 | 1 |
| Autres | 1 | 4 |

La qualification thématique reste inégale. Sur 186 titres du filtre IA des deux premières années, 70 exclusions motivées, 97 indices explicites détectés dans l’objet ou la notice, 15 objets précisés à la lecture et quatre arbitrages ouverts. GPT peut désigner un groupement, R.I.A. des robinets d’incendie. Les 610 autres titres gardent un statut lexical. Une mention peut rester accessoire au marché. Le taux de croissance brut de 48,2 % des mentions d’IA publié au cycle précédent n’est pas un indicateur fiable de la demande de solutions.

Les renvois explicites entre avis du corpus et les identifiants européens communs donnent 851 composantes documentaires, y compris les exclusions. Certaines références sortent de la sélection. Des relances peuvent recevoir plusieurs identifiants. Le premier avis de consultation admissible de chaque composante sert à dater sa présence. Parmi les [45 couples acheteur et secteur](retours.csv) observés sur plusieurs exercices, sept apparaissent sur trois. Le cycle 11 en trouvait treize avec toute publication, résultats et corrections compris. La nouvelle règle reste sensible à l’homonymie et aux intitulés. À Canet-en-Roussillon, le même centre de santé donne lieu à des travaux successifs de nature distincte.

## P0.3.7 et P0.5.6 · Comparer des prestations

Relecture des [106 références](perimetres.csv) avec vérification des empreintes des douze éditions mensuelles [DECP](decp.json). Sur les [50 paires](ecarts.csv), 16 différences de forme de prix, 15 de technique d’achat, 18 de type de prix et 19 de modalités d’exécution. Ces catégories se recoupent. Au total, 34 paires divergent sur au moins un champ. Les paires 13 et 47 divergent sur les quatre. Quatre paires présentent un indice de volume ou de lots dans leur objet et deux un indice d’option. Ces expressions repèrent des mots et ne certifient pas un volume comparable. Même pour les 16 paires restantes, suspendre toute conclusion de coût unitaire jusqu’à vérification des bordereaux, décomptes de quantités, options levées, révisions et périodes exécutées.

Le [registre de transmission](transmissions.csv) isole 18 lignes, soit 17 clés acheteur et marché, à partir de deux formulations de formation de formateurs et de transfert de compétences. Quinze clés ont le même acheteur et deux concernent des formations de formateurs. Toutes les lignes portent sur des accords-cadres. Les annonces ne précisent ni la dépense de reconstitution par agent ni le temps jusqu’à l’autonomie. Ces observations liées ne constituent pas dix coûts indépendants. Aucun paramètre de coût local n’a été imputé.

## P1.2.3 et P1.3.3 · Évaluer la reprise

Les [dix essais locaux](restaurations.csv) portent sur des fichiers de données publics de dix produits, choisis pour l’existence d’un exemple lisible. Contrôle du contenu contre l’objet Git à révision figée puis seconde récupération, lecture, stockage SQLite, sauvegarde, suppression de la base temporaire, restauration et recalcul. Les dix valeurs et les structures décodées concordent. Les fichiers sont de véritables ressources des dépôts, dont certaines contiennent des données fictives. Ces essais ne testent ni une installation complète ni le passage à un autre opérateur. L’isolement d’exécution n’étant pas disponible, aucun code applicatif tiers n’a été lancé.

Les [17 dossiers](destinations.csv) séparent l’état déclaré, l’adresse relue, les indices complémentaires et la preuve manquante. Pour les neuf trajectoires sans nouveau jalon, six interfaces de présentation, deux pistes de code et une publication de la [DIESE sur le PINUM](https://www.diese.gouv.fr/actualites-evenements/pinum-pauline-chone-partage-son-experience) datée du 16 décembre 2026. Aucun changement de phase ne peut en être déduit. Sur huit transferts déclarés, le [CNC, rubrique Le portail de l’audiodescription](https://www.cnc.fr/accessibilite-des-oeuvres-et-des-salles-aux-personnes-en-situation-de-handicap), confirme l’année de reprise. Le détail du jour vient du producteur initial. Pour GPL Connect, la fiche juxtapose transfert en avril 2026 et perspective de reprise métier en 2027. Une page indisponible ne prouve aucun arrêt. Le [document budgétaire sur MirAI](https://www.budget.gouv.fr/documentation/file-download/33967#page=29) décrit un développement interne. Il ne documente pas la recette de la transmission.

## P0.1.13, P0.4.6, P0.6.7 et P2.2 · Preuves attendues

Les [dossiers des trois marchés](SUITES_10.md) restent ouverts. La mention explicite de consultation du contrat figure dans l’avis 24-144819. Une commande et un service fait concordants restent nécessaires. Aucun contact extérieur engagé. Aucune séance autorisée enregistrée, aucun des deux jeux de cotations reçu, aucun résultat terrain imputé. Les [règles de relève existantes](../capacites/PROTOCOLE.md) demeurent inchangées.

Le traitement complémentaire [persistance12](../scripts/persistance12.py) part d’une première sortie autonome acceptée. À 3, 6, 12 et 24 mois calendaires, la fenêtre commence à la date anniversaire et dure un mois, fin exclue. Distinguer même agent, relève, échec, défaut d’occasion, perte de suivi, périmètre non comparable, observation manquante et terme futur. Une proportion parmi les cas mesurés doit toujours être accompagnée des effectifs d’origine et du détail des absences. Aucune cohorte éligible disponible. Les autorisations, l’indépendance des témoins, le contenu des justificatifs et la comparabilité des lots exigent un contrôle humain.

## P1.4.3 et P1.5.3 · Données publiques et mise à jour

[Version 1](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v1/index.json) conservée. [Version 2](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v2/index.json) en lecture publique par GET. Résoudre chaque fichier depuis le répertoire du catalogue. Chaque entrée donne les champs, le nombre de lignes et le SHA-256 du tableau JSON UTF-8. Identifiants en texte, dates calendaires ISO, chaîne vide pour un champ non renseigné. Les champs de volume du catalogue sont des nombres. Les dates de réponse de la veille reprennent le format source. Les filtres de la page sont locaux. Pour retrouver les lots d’un avis, joindre calendrier.id et notices.id. Les sources économiques renvoient à un mois puis au rang à partir de 1. Les états de la veille courante sont révisables et distincts de l’étude arrêtée au 30 septembre.

Première veille du 1er octobre au 27 décembre 2026, 29 567 avis, 111 titres repérés, dont 16 ambiguïtés signalées. Tous les titres restent à confirmer. Les 111 premières entrées initialisent le registre. Mise à jour prévue chaque lundi à 8 h en France métropolitaine. La lecture reprend au début du bloc hebdomadaire contenant le jour situé 14 jours avant la dernière borne, pour capter des corrections récentes. Les corrections plus anciennes nécessitent une nouvelle extraction. Comparer les volumes à la DILA, contrôler les doublons, les différences et la production servie. Une erreur laisse l’édition publiée en place. La page institutionnelle contient le lien dans la branche de travail. Le site institutionnel hébergé séparément reste à déployer.

### Reproduire

Dans une copie de travail Python 3.11 ou ultérieur avec curl et pdftotext, reprendre les extraits DECP selon le [guide](UTILISATION.md). Placer dans pdf les extraits disponibles nommés par numéro d’avis et leurs sorties texte homonymes avec pdftotext -layout. Les ressources distantes évoluent. Conserver les téléchargements et examiner toute variation d’empreinte avant remplacement. Pour le contrôle Agreste uniquement, installer jsonschema 4.x. Les annotations des destinations sont une lecture éditoriale.

```sh
python -m scripts.collecte12 notices
python -m scripts.avis12 notices pdf
python -m scripts.recidive12
python -m scripts.economie12 decp
python -m scripts.transmissions12 decp
python -m scripts.restaurer12
python -m scripts.edition12 publication
python -m scripts.controle12 publication
python -m scripts.actualiser12 publication/v2
python -m pytest tests/test_cycle_douze.py
```

[Conditions de réutilisation](../REUTILISATION.md). Garder les données de terrain hors du dépôt.
