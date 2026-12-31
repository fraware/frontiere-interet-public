# Reproduire le cycle 23

Depuis la racine du dépôt, utiliser Python 3.12 sans optimisation, pytest, curl et Node. Les exportations sont en UTF-8, séparateur point-virgule. Utiliser une copie de travail séparée. Les commandes de production remplacent les sorties correspondantes. Conserver les données de départ pour comparer les empreintes.

## Vérification hors ligne

```sh
python -m pytest -o addopts='' -q tests/test_cycle23.py
node tests/preuves23.cjs
node tests/hybride22.cjs
python -m scripts.continuite23
python -m scripts.collectivites23
python -m scripts.emploi23
# Contrôle supplémentaire, index d’environ 215 Mo et nombreux accès au disque
base=$(mktemp -d)
python -m scripts.indexer_recrutements_nationaux_sqlite construire --base "$base/csp.sqlite"
python -m scripts.index23 "$base/csp.sqlite"
python -m scripts.incertitude23
python -m scripts.vauban23
```

Le test des données contrôle les partitions mensuelles, les écarts en décimales exactes, les médianes et les dates calculées. Les vérifications d’empreintes prouvent l’identité des octets avec la version enregistrée. Elles ne garantissent pas la justesse des données déclarées.

## Contrôle des pièces et seconde reconstruction

```sh
p=$(mktemp -d)
python -m scripts.archives21 > "$p/reseaux"
python -m scripts.notices23 "$p"
python -m scripts.couverture23 "$p"
python -m scripts.diffusion23 "$p/bo"
python -m scripts.concours23 "$p"
python -m scripts.territoires23 "$p/bo"
python -m scripts.selection23 "$p"
python -m scripts.contrelecture23 "$p"
python -m scripts.clotures23 "$p/qc"
python -m scripts.depenses23 "$p/qc"
```

La première étape lit les 2 557 jours du dépôt, du 1er octobre 2019 au 30 septembre 2026. La suivante dépend du [service BOAMP de la DILA](https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/). Elle interroge les avis par groupes et réutilise le répertoire bo. Les réponses individuelles et les archives financières sont contrôlées dans un espace temporaire. Si une réponse change, examiner le contenu avant de remplacer une empreinte. Les sources territoriales sont consultables dans ouvrages23.csv. Leur interprétation et celle du rapport régional relèvent d’une lecture humaine. La double implémentation Python et SQL ne constitue pas une expertise extérieure.

## Observations datées

```sh
python scripts/irve23.py
python -m scripts.heures23 mesures/irve > "$p/continuite.csv"
mkdir -p "$p/sites"
python - "$p/sites" <<'PY'
from scripts.services22 import produire
from scripts.echantillons import ecrire
from pathlib import Path
import sys
ecrire('http23.csv', produire(Path(sys.argv[1])))
PY
python -m scripts.parcours23 "$p/sites"
```

Ne pas remplacer une observation passée avec une lecture actuelle. Une ligne JSON par heure UTC dans mesures/irve/AAAA-MM-JJ/HH.jsonl. La fenêtre va du 30 décembre 2026 à 18 h inclus au 29 janvier 2027 à 18 h exclu. Ordre des identifiants obtenu par tri des points de la première coupe de etats22.csv. S et H indiquent les déclarations en service et hors service, I un autre état. Une minuscule signale plus de 24 heures, X une date absente ou future, le tiret un identifiant absent. Une ligne erreur ou un intervalle supérieur à 90 minutes interrompt la comparaison (120 secondes pour le pilote). Le fichier compact permet de refaire le comptage. Le flux brut évolue et son empreinte seule ne permet pas de le recréer.

## Applications

Machine Linux x86-64 jetable, sans secret ni base partagée, compte non privilégié. Pour chaque ligne de reprise19.csv, déposer l’archive source sous son identifiant suivi de .tgz dans un dossier de travail absolu. La fonction mesurer vérifie l’empreinte avant extraction. Prévoir les ports locaux du script reprise21.sh et npm 11.21.3. Les commandes suivantes supposent les archives présentes dans le dossier désigné par TRAVAIL.

```sh
p="${TRAVAIL:?chemin absolu vers les archives}"
npm install --prefix "$p/pg" @embedded-postgres/linux-x64@18.7.0-beta.19
npm install --prefix "$p/tool" node-linux-x64@22.16.0
PATH="$p/tool/node_modules/node-linux-x64/bin:$PATH" python -m scripts.reprises23 "$p"
# Nouvel essai de Suite territoriale dans un répertoire temporaire en mémoire
q=$(mktemp -d /tmp/suite23.XXXXXX)
ln -s "$p/pg" "$q/pg"
cp "$p/suite.territoriale.tgz" "$q/"
PATH="$p/tool/node_modules/node-linux-x64/bin:$PATH" python -m scripts.relance23 "$q"
npm install --prefix "$p/tool" node-linux-x64@26.12.1
PATH="$p/tool/node_modules/node-linux-x64/bin:$PATH" python -m scripts.reprise_agrements23 "$p"
```

L’installation des outils est hors chronométrage. Chaque application dispose de son propre répertoire temporaire et cache npm vierge. Le téléchargement, la charge de la machine et la compilation influencent les durées. Le code de sortie concerne le parcours testé. Une installation interrompue doit être diagnostiquée dans son journal. Pour publier le comparateur, exécuter `python -m scripts.edition23 dist` après la construction du site du cycle 22.

Les trois rapports de jury sont transcrits par voie et affectation. Comparer les tableaux des pages 2 et 3 en 2023, de la première page en 2025 et 2026. Le script contrôle leurs empreintes puis les contraintes d’effectifs. Les tests recomptent les admissions et postes par session. Les bornes de disponibilité sont recalculées depuis les chaînes d’états.

La campagne conserve deux vecteurs complémentaires dans le même ordre que les identifiants. Dans prises, F et H indiquent que toutes les prises renseignées sont respectivement fonctionnelles ou hors service, M les deux états à la fois, le point d’interrogation une autre combinaison et le tiret une absence de données. Le champ moins_une_heure vaut 1 pour un âge dans [0, 3 600[ secondes, 0 au-delà ou à la borne supérieure, ? pour une date invalide ou absente et le tiret pour un point absent. Un nouveau relevé du flux ne reproduit pas les heures passées. Le script prises23 s’applique au répertoire brut du pilote, lorsqu’il est disponible, avec contrôle des empreintes de releves23.jsonl.
