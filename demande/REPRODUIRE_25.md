# Reproduction du cycle 25

Utiliser une copie de la branche de travail. Les commandes remplacent leurs sorties. Python 3.12, dépendances de développement du dépôt, ijson, Node, curl et pdftotext sont nécessaires à la reconstruction complète. Les fichiers CSV sont en UTF-8 avec séparateur point-virgule. Les dates horaires sont en UTC. Une valeur vide marque une observation manquante ou inapplicable.

## Contrôle hors ligne

Depuis la racine du dépôt, dans un environnement isolé :

```sh
python -m pip install -e '.[dev]' ijson
python -m scripts.ruptures25
python -m scripts.parcours25
python -m scripts.avance25
node scripts/seuils25.cjs
node tests/etudes25.cjs
node tests/information24.cjs
node tests/preuves23.cjs
node tests/hybride22.cjs
python -m pytest -o addopts='' -q tests
git diff --stat
```

Le test des interruptions injecte des observations synthétiques de 6 à 72 heures avec lacunes et changements de fraîcheur. Elles ne sont jamais ajoutées aux observations. Pour reconstruire la série sur la branche [de campagne](https://github.com/fraware/frontiere-interet-public/tree/observatoire/irve-30j-20261230/mesures/irve), passer à scripts.ruptures25 le répertoire mesures/irve puis l'heure de clôture ISO avec fuseau. Le calcul du cycle publié utilise les deux coupes archivées au cycle 24 et [celle de 22 h 38](coupes25/2026-12-30/22.jsonl).

Les [âges](ages25.csv) permettent de reconstituer les quatre seuils avec scripts.fraicheur25.resumer. Une nouvelle collecte par python -m scripts.fraicheur25 /chemin/flux.csv produit un nouvel instant et remplace les âges. Les octets historiques du flux national ne sont pas joints. La commande python -m scripts.veille25 demande/parcours25 ajoute un passage des trois parcours en lecture seule. La commande python -m scripts.parcours25 en refait la synthèse. Aucune périodicité n'est présumée.

## Relecture des avis et des comptes

Prévoir plusieurs gigaoctets libres. Les requêtes au BOAMP sont groupées avec trois ou quatre lectures simultanées. Les archives quotidiennes du dépôt sont contrôlées avant extraction. Les sources publiques sont susceptibles de révision. Conserver le cache avec son millésime.

```sh
p=$(mktemp -d)
python -m scripts.archives21 > "$p/reseaux"
python - "$p/bo" <<'PY'
from scripts.collecte12 import collecter,lire
from pathlib import Path
import sys
collecter(Path(sys.argv[1]), sorted(x['avis'] for x in lire("contrats24.csv") if x["prolongee"]))
PY
python -m scripts.inverse25 "$p"
python -m scripts.rectificatifs25 "$p"
python -m scripts.archives25 "$p"
curl -fsSL "$(python -c 'from scripts.notifications25 import URL;print(URL)')" -o "$p/national"
python -m scripts.notifications25 "$p"
python -m scripts.prevision25 "$p"
python -m scripts.controle25 "$p"
python -m scripts.avance25
python -m scripts.pieces25 "$p"
```

Le [catalogue national](https://www.data.gouv.fr/api/1/datasets/donnees-essentielles-de-la-commande-publique-fichiers-consolides/) identifie la ressource decp-2019.json datée du 8 août 2026, 943 748 408 octets. L'empreinte du catalogue est contrôlée avant les deux lectures. Le rang commence à 1. Les rapprochements proposés avec les fournisseurs reposent sur les mots des noms. Le contrôle par SIREN porte sur les acheteurs. Le filtrage manuel des dénominations vaut uniquement pour cette sélection. Refaire cette revue à chaque changement de population. Les publications liées et les noms actuels ne reconstituent pas un instantané historique complet.

Les [fichiers annuels DILA](https://echanges.dila.gouv.fr/OPENDATA/BOAMP/FluxHistorique/Boamp_v240/2022/) et l'interface du catalogue constituent deux représentations du même document. Pour les rectificatifs, lire la date de publication dans GESTION/INDEXATION et non celle du premier avis rappelé. Les exceptions de lecture figurent dans scripts/rectificatifs25.py. Le cas 22-117608 emploie le format américain 9/27/2022. Le cas 22-148556 contient une date antérieure à la publication et reste exclu.

Les annexes du ministère québécois de l'Immigration sont vérifiées par empreinte, numéro de référence, page, double montant et rapprochement décimal. Les [volumes et charges de restauration](repas20.csv) et [estimations contradictoires](vauban23.csv) proviennent du [rapport régional, tableaux 2 et 9, annexe 6](https://program-evaluation.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf#page=72). Le tableau 9 a été recoupé au cycle 25, le téléchargement intégral du PDF a échoué. Pour reproduire la lecture intégrale avec une copie conforme, utiliser scripts.repas20 et scripts.charges21. Les entrées SIC de 2023 sont reprises de [la vérification du cycle 24](pieces24.csv), celles de 2022 du [rapport ministériel](https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2025-09/rapport-social-unique-2022.pdf).

## Machines et interface

Les [deux séries](machines25.csv) possèdent chacune huit journaux. Télécharger les journaux tant qu'ils sont conservés par GitHub avec un compte habilité en lecture. Les identifiants sont propres aux exécutions archivées.

```sh
tail -n +2 demande/machines25.csv | cut -d';' -f1-2 | sort -u |
while IFS=';' read -r run job; do
  gh run view "$run" --repo fraware/frontiere-interet-public --job "$job" --log > "$p/$job.log"
done
python -m scripts.dispersion25 "$p"
```

Le [protocole corrigé](../.github/workflows/reprises25.yml) exige le refus explicite EBADENGINE sur une version non prise en charge. La première série est conservée au commit ab7c5a3a377da541db6c49df7956379dd7056d51. Les journaux d'installation de la première série ne contiennent pas le motif détaillé. Seule la contre-épreuve l'établit directement. Les échecs n'ont aucune durée imputée.

Ouvrir arbitrage25.html avec les fichiers JS voisins. Pour reprendre le site du cycle 24, exécuter python -m scripts.edition25 suivi du chemin de sa copie dist. Les [valeurs initiales](defaut25.json) sont les valeurs numériques des champs des cinq groupes du formulaire. Le calcul est local. Le test analytique à deux états donne 20 de gain et 5 de gain net. L'énumération indépendante des couples état-signal sert de contrôle aux 720 configurations.
