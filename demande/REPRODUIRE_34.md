# Contrôler le cycle 34

Depuis la racine du dépôt, utiliser Python 3.12, Node.js et les utilitaires curl et Poppler. Les tests emploient pytest. Pour la lecture des six flux JSON, installer aussi ijson. Le [manifeste](pieces34.csv) identifie les 102 fichiers du paquet séparé Frontiere_Preuves_34.zip. SHA-256 du ZIP initial, hors dépôt public, `c8668e02f6f137591046b76927ac34aaa6f4fcfe2b94162ecc7434080e91a727`.

```sh
python -m scripts.preuves34 Frontiere_Preuves_34.zip
python -m zipfile -e Frontiere_Preuves_34.zip pieces
python -m scripts.registre34 pieces
python -m scripts.liaisons34 pieces/decp
python -m scripts.activites34 pieces/public
python -m scripts.mesures34 pieces
python -m scripts.familles34 pieces/paquets
node tests/capacite34.cjs
python -m pytest -q tests/test_cycle34.py
git diff --exit-code -- demande
```

## Finance

Pour repartir des éditions intégrales, télécharger chaque lien de [editions29.csv](editions29.csv) dans un même dossier editions sous le nom indiqué. Exécuter `python -m scripts.archives34 editions`, puis `python -m scripts.liaisons34 editions`. Les fichiers .jl du paquet ne sont que les 22 212 présélections. Le lecteur vérifie taille, SHA-1 et effectif de chaque édition. Les motifs de recherche portent sur les références, noms, objets, identifiants et montants normalisés. Le second passage applique les règles documentaires explicites de [liaisons34.py](../scripts/liaisons34.py). Ces règles ont été établies après examen des résultats. Elles ne mesurent ni rappel ni précision hors échantillon. Les rangs partent de 1. Les rééditions ne constituent pas des sources indépendantes.

[Décisions et points de lecture](justice33.csv) · [Paris](reglements32.csv) · [Romans](romans33.csv) · [contrats et paiements d’Austin](comptes27.csv). Le registre contrôle les empreintes des XML, la présence du montant et sa conversion en centimes. Le point cité gouverne son interprétation. La clé française est celle du dossier. Les vingt objets ont été distingués manuellement. Pour Austin, la seconde jointure SQL vérifie les groupes de lignes du calcul Python. La clé associe type, département, référence, fournisseur et dénomination. Un paiement partiel ou une indemnité reste qualifié comme tel.

## Services et recharge

- [Première exécution sur deux machines](https://github.com/fraware/frontiere-interet-public/actions/runs/53176835559). L’archive 18416636097 a été contrôlée contre son empreinte GitHub. Les fichiers [locaux et distants](observations34) sont regroupés par service, avec une tolérance de cinq minutes. Un refus HTTP est traité séparément. Les deux postes Ubuntu partagent AS8075. Le poste local déclare AS13335. Deux vagues incluant le cycle 33 ne suffisent pas à calculer un taux de disponibilité.
- [Qualicharge](https://proxy.transport.data.gouv.fr/resource/qualicharge-irve-dynamique) et [consolidation](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique). Refaire la lecture des deux CSV locaux dans une copie du dossier irve sans paire.json.gz avec `python -m scripts.campagne34 local copie`. La campagne conserve les horodatages et états des identifiants fixés dans points31.csv et les empreintes des flux complets. La présence d’une paire dans un quart d’heure ne garantit pas la présence de chaque point. Les déclenchements GitHub peuvent être tardifs ou omis. Les deux lectures doivent tenir dans le même quart d’heure UTC. Un double ne comble aucune lacune. Les dates de fin mesurent la réception des réponses.
- Le [bilan](../.github/workflows/bilan34.yml) est prévu le 9 janvier 2027 à 01 h 35 UTC. Pour le rejouer, utiliser gh avec lecture des artefacts Actions et lancer `python -m scripts.bilan34 bilan` dans un dossier de sortie neuf. Avec les artefacts déjà extraits dans des sous-dossiers distincts, utiliser `python -m scripts.campagne34 bilan dossier`. Conservation prévue de trente jours pour les relevés et de quatre-vingt-dix jours pour le bilan. Les gardes de date limitent les mesures programmées à 2027.
- [Advenir](energie33.csv) · [définition ACN](https://ev.caltech.edu/dataset.html) · [copie statique](https://github.com/tongxin-li/ACN-Data-Static/tree/abb7cf15cc7108913e965d4375cc7270d532b65f). Trois premiers fichiers par ordre lexical dans chacun des quatre répertoires Caltech observés. Clé technique construite sur les quatre premiers champs du nom de fichier, sans prétendre identifier le matériel au-delà de cette étude. Contrôler le blob Git, le SHA-256 et la monotonie temporelle. Le critère de trace est un courant positif à plusieurs instants et une variation du compteur. Un seul opérateur fournit les deux mesures.

## Économie et reprise

[Archives municipales](municipalite33.csv) et [pages des conseils](attributions31.csv). Les années absentes ne prolongent aucun contrat. Le regroupement des enseignes est descriptif. [Commission européenne, tableaux 94 et 96](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52025SC0332) et [Insee Première 2101, figure 3](https://www.insee.fr/fr/statistiques/8984823). La dépense salariale simulée est le brut mensuel multiplié par douze et par le nombre de jours-agent, divisé par les jours annuels supposés. Les coûts européens ne sont pas ajoutés à ce montant.

Les dix paquets sont contrôlés par les intégrités consignées dans [communs32.csv](communs32.csv). Les indices des cas divergents commencent à 1 dans [le banc d’essai](../scripts/familles34.cjs). Pour les applications, relancer [le transfert](../.github/workflows/composants34.yml). Le poste source Ubuntu 22.04 extrait les tarballs vérifiés du cache source. Les destinations Ubuntu 24.04 ne reçoivent aucun index de cache npm. Le verrou temporaire conserve les versions et intégrités et remplace les URL distantes par des chemins de paquets. Seule la boucle locale reste disponible. Les scripts d’installation sont désactivés. Le lot comprend les outils, les sources et les paquets pour la cible. Il dépend du système hôte. Les journaux du paquet privé conservent les résultats, pas le lot de transfert temporaire. Ne pas utiliser ces verrous expérimentaux en production.

Le calculateur utilise des entiers en euros et des probabilités en points entiers. [La seconde implémentation](../tests/capacite34.cjs) énumère 512 politiques par scénario sur 1 440 configurations. Le modèle permet l’abstention. Il ne rend pas les fonds de la seconde période disponibles dès la première.
