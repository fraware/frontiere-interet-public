# Cycle 32 · Refaire les mesures

Référence de départ 24e52d6faa38b31323fff6deaff9a4643fafa4db. Python 3.11 ou 3.12, Node.js 22, pytest. Depuis la racine, dans un répertoire de travail sans modifications.

```sh
set -eu
d=$(mktemp -d)
python -m scripts.conservation32 restaurer "$d"
python -m scripts.continuite32 "$d"
python -m scripts.estimation32
python -m scripts.veille32
node tests/decisions32.cjs
python -m pytest -q tests/test_cycle32.py
git diff --exit-code -- demande
```

## Observations

Les deux archives XZ du [répertoire de mesures](observations32/) concatènent les réponses CSV du 1er janvier 2027, sans changer l’encodage ni l’ordre. Le [manifeste](originaux32.csv) donne URL, bornes UTC du téléchargement, longueur et SHA-256 de chaque membre. Le lecteur vérifie l’ordre, la fin de flux et les empreintes et refuse tout écrasement. Compter 130 Mo décompressés. Les dates de fin mesurent la lecture, jamais l’ingestion. Décompresser en dehors du dépôt. Pour une nouvelle série, changer d’édition, conserver les échecs à part et ne jamais antidater les observations. La conservation Git ne garantit pas l’immuabilité contre la réécriture de l’historique.

Sources [QualiCharge, ministère de la Transition écologique, Licence Ouverte 2.0](https://www.data.gouv.fr/datasets/infrastructures-de-recharge-pour-vehicules-electriques-donnees-ouvertes) et [consolidation nationale du point d’accès national](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique). Les deux flux partagent des données. Dans le national, des identifiants hors périmètre se répètent. Le contrôle d’unicité porte sur chaque identifiant retenu. Les accords concernent le couple état et date du message. Les évolutions se calculent face à la lecture nationale de 10 h 41 min 10 s et non face à la paire précédente. FRS95 est une extension hors cohorte.

La seconde copie, Frontiere_Observations_Originales_32.zip, associe les [pièces inventoriées](pieces32.csv), les heures et les manifestes. Le jeu statique contient des coordonnées de contact, d’où une diffusion séparée. Après extraction, comparer chaque taille et empreinte à pieces32.csv. Les cinq fichiers brut29 à brut302 correspondent aux cinq mesures du 1er janvier des cycles 29 et 30, dans l’ordre. Les états du 31 décembre reposent sur les relevés compacts du cycle 28. Les CSV intégraux du 31 décembre ne sont pas dans l’archive.

## Substitutions et parcours

[Essais initiaux](https://github.com/fraware/frontiere-interet-public/actions/runs/53137610415) et [réplication avec barrière](https://github.com/fraware/frontiere-interet-public/actions/runs/53138661357). Relancer composants32.yml manuellement. Les identifiants de tâches des journaux sont les clés de essais.json. La tâche 164552267232 produit ensemble.json. Filtrer les lignes OBS32. Le temps monotone est comparable uniquement entre processus du même hôte. Les durées changent à chaque exécution. Le premier essai utilise une archive commune, vérifiée après transfert. Les versions alternatives sont chargées et vérifiées avant isolation. Les deux substitutions changent la résolution du verrou temporaire. Aucune modification du dépôt applicatif amont. Pour reconstruire communs32.csv, placer les [archives originales](reprise19.csv) sous les noms identifiant suivis de 30.tgz, puis lancer python -m scripts.essais32 DOSSIER_ARCHIVES DOSSIER_ZIP_EXTRAIT/npm32. Les métadonnées du registre évoluent, les empreintes des paquets doivent rester identiques.

[Poste GitHub](https://github.com/fraware/frontiere-interet-public/actions/runs/53137961547), tâche 164549007615. Sur le second poste, exécuter python -m scripts.poste32 avec curl et pdftotext. Les trois parcours en lecture seule sont définis dans scripts/parcours24.py. La fenêtre inclut le temps de téléchargement. Les empreintes des réseaux portent sur les identifiants et horodatages triés. Ni test d’écriture ni transaction utilisateur.

## Comptes et contrats

Pour les six [éditions](editions29.csv), installer ijson puis lancer python -m scripts.archives32 DOSSIER_VIDE. Prévoir au moins 1,2 Go temporaire et environ 4 Go transférés. Vérification du nombre d’octets, de la somme SHA-1 historique et de l’effectif avant sélection. Ces sommes servent à identifier des éditions, sans authentifier leur émetteur. Les rangs commencent à 1. Les rééditions se recoupent. Pour Bourg, conserver tout objet contenant « lampe » et toute notification de 2019. Relire les [avis originaux](avis30.csv), les [pages des comptes rendus](attributions31.csv) et la [fiche d’établissement](https://annuaire-entreprises.data.gouv.fr/etablissement/82448465300012).

Pour Paris, télécharger les deux sources ci-dessous ou rejouer la jointure avec les fichiers XML et paris32.csv de la copie séparée, via scripts.reglements32.relier. Les numéros normalisés ne perdent que les tirets et espaces. Le filtre sur le nom et l’école s’ajoute à l’unicité de la référence. Vérification distincte du [SIRET](https://annuaire-entreprises.data.gouv.fr/etablissement/51765203800020).

```sh
curl -fsSL https://opendata.justice-administrative.fr/DTA/2025/08/TA_202508.zip -o "$d/ta.zip"
curl -fsSL https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/liste-des-marches-de-la-collectivite-parisienne/exports/csv -o "$d/ville.csv"
python -m scripts.reglements32 "$d/ta.zip" "$d/ville.csv"
```

SHA-256 de l’édition du tribunal 03669e44de5f2624aed483d093108681872cb4641998f8d9022e6ea378564c00. Export intégral municipal 895e373b55a7bdf08a7cb066dc2d1750fd5d9b5ae2ccdbdab5289b1e341c66df. Les [réponses d’identification](entreprises32.csv) indiquent les sièges au jour de la requête. Une correspondance de SIREN ne justifie pas le remplacement du SIRET historique par le siège actuel. Les montants des tableaux sont exprimés en centimes sauf indication contraire.

Pour Cournonterral, relire l’[annexe communale](actes30.csv) pages 1 à 4. La première page intervertit des intitulés fiscaux. La ventilation transcrite page 2 se recoupe avec les totaux des pages 3 et 4. Le formulaire EXE10 n° 1 et le mouvement national n° 7 partagent le montant révisé. Ces numéros appartiennent à deux systèmes distincts. Aucune ventilation automatique du programme [15021](operation31.csv).
