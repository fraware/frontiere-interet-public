# Reproduire le cycle 22

Les fichiers CSV sont en UTF-8, séparés par des points-virgules. Les dates de collecte sont en UTC. Les empreintes SHA-256 portent sur les octets lus, sauf pour les notices BOAMP dont la représentation JSON est normalisée par scripts/collecte12.py. Elles identifient les versions utilisées. Elles ne garantissent pas la permanence d’une réponse HTTP.

## Contrôles hors réseau

Depuis la racine, avec Python 3.12, les dépendances de test du dépôt et Node, dans une copie de travail dédiée car les générateurs réécrivent leurs tables.

```sh
python -m pytest -q tests/test_cycle22.py
node tests/hybride22.cjs
python -m scripts.episodes22
python -m scripts.fraicheur22
python -m scripts.appariements22
python -m scripts.couts22
git diff -- demande
```

Le contrôle des coûts compare chaque limite à son voisin extérieur. Les 640 scénarios JavaScript utilisent une somme mensuelle distincte de la formule fermée et testent l’égalité des prix au seuil. Pour l’interface, ouvrir hybride22.html avec hybride22.js dans le même dossier. Pour une édition du site au format du cycle 21, exécuter `python -m scripts.edition22 chemin/vers/dist`.

## Avis et titulaires

Créer un répertoire temporaire, conserver un espace de plusieurs centaines de Mo et disposer de curl. Les requêtes relisent les données publiques. Des corrections du diffuseur peuvent entraîner une différence avec les empreintes gelées. Les 54 paires sont celles du cycle 21.

```sh
p=$(mktemp -d)
mkdir -p "$p/bo"
python -m scripts.archives21 > "$p/reseaux"
python - "$p" <<'PY'
from scripts.retours21 import cohortes
from scripts.collecte12 import collecter,lire
from pathlib import Path
import sys
p=Path(sys.argv[1])
ids={x['origine'] for x in cohortes(p/'reseaux')}
ids.update(x[k] for x in lire('perimetres21.csv') for k in ('origine','retour'))
collecter(p/'bo',sorted(ids))
PY
python -m scripts.previsions22 "$p"
python -m scripts.contrelecture22 "$p"
python -m scripts.durees22 "$p"
python -m scripts.omissions22 "$p"
python -m scripts.sensibilite22 "$p"
python -m scripts.attributions22 "$p/bo"
python -m scripts.liens22 "$p"
python -m scripts.reseaux22 "$p"
python -m scripts.appariements22
python -m scripts.organismes22 "$p"
```

Les identifiants sont consultables sur https://www.boamp.fr/pages/avis/?q=idweb:21-13037 en remplaçant le numéro. La table des décisions consigne les exclusions. La qualification des neuf paires et les sept compléments de noms sont des lectures documentaires codées à recontrôler à chaque changement de source. Les identifiants complémentaires d’organismes sont des hypothèses explicites, vérifiées par la réponse individuelle du registre, la date et le territoire. Ne pas transformer les rapprochements proposés en SIRET signataires.

## Relevés physiques et services

La collecte nationale change à chaque appel. Pour une nouvelle série dans un répertoire vide, utiliser les commandes suivantes. Le cycle 22 a utilisé deux blocs de 12 et 10 captures. Les durées réelles entre fins de téléchargement sont conservées. Les interruptions au-delà de 120 secondes ou les fichiers manquants censurent la série. La procédure gelée vérifie la stabilité du parc du Calvados. Si ce parc évolue, construire une nouvelle cohorte et documenter les entrées et sorties.

```sh
mkdir -p "$p/irve"
curl -fsSL https://proxy.transport.data.gouv.fr/resource/consolidation-transport-irve-statique -o "$p/static"
python -m scripts.collecte22 "$p/irve" 22 60
python -m scripts.panel22 "$p"
python -m scripts.episodes22
python -m scripts.fraicheur22 "$p"
python -m scripts.stations22 "$p"
python -m scripts.services22 "$p/sites"
python -m scripts.deploiements22
```

La table des états conserve le premier état de chaque point puis chaque changement du triplet état, occupation, horodatage. L’absence est explicite. Pour chaque capture, la contrelecture avec répertoire compare le journal reconstruit aux colonnes du fichier national. Sans répertoire, elle contrôle les totaux et rejoue les seuils. Les fichiers nationaux complets, les pages téléchargées et les journaux bruts ne sont pas redistribués. Une réponse 401 n’est pas une preuve d’absence de déploiement.

## Reconstructions

Utiliser un environnement Linux x86-64 jetable, sans secrets ni données privées, un compte non privilégié et les ports locaux libres du script reprise21.sh. Les commandes de construction exécutent du code des projets. Le répertoire de travail de mesure doit contenir les trois archives de [reprise19.csv](reprise19.csv) sous les noms identifiant.tgz, avec empreintes identiques. Node 24.24.0 et npm 11.21.3 sont disponibles dans le chemin de recherche. Les répertoires pg et tool sont préparés en amont.

```sh
npm install --prefix "$p/pg" @embedded-postgres/linux-x64@19.0.0-beta.20
npm install --prefix "$p/tool" node-linux-x64@26.12.1
python -m scripts.essais22 "$p" 2
```

La préparation PostgreSQL d’Agréments est incluse dans le contrôle. Suite territoriale inclut la base et la compilation dans la même phase. Les horloges sont locales et les autres charges de la machine ne sont pas isolées. Les empreintes des journaux, susceptibles de varier, ne servent pas de critère d’équivalence.

## Transcriptions

Les décisions juridictionnelles sont pointées ligne par ligne dans [paiements22.csv](paiements22.csv). Les coûts proviennent des tableaux et fiches du rapport 26 ROD2-18. Le rapprochement des montants et des dates ne remplace pas une consultation des pièces comptables originales. Le document France Travail associé à [emploi22.csv](emploi22.csv) porte l’empreinte SHA-256 `329fcfd04d15c566711acea82a724ae2473d72da260980ae071326053a6895f1`. Les sources et les limites sont détaillées dans [l’étude](ETUDE_22.md).
