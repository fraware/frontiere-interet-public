# Reproduire le cycle 24

Travailler à la racine d'une copie séparée, avec Python 3.12, pytest, Node, curl et pdftotext. Les commandes de production remplacent les sorties. Tous les CSV utilisent UTF-8 et le séparateur point-virgule. Les champs vides signalent une information non établie ou une mesure inapplicable. Conserver les fichiers versionnés pour comparaison.

## Recalcul sans réseau

```sh
python -m scripts.persistance24 demande/coupes24 2026-12-30T19:02:00+00:00
python -m scripts.discordances24
python -m pytest -o addopts='' -q tests/test_cycle24.py tests/test_cycle23.py tests/test_documentation.py
node tests/information24.cjs
node tests/preuves23.cjs
node tests/hybride22.cjs
```

Les coupes compactes suivent l'ordre des identifiants triés du parc du cycle 22. Le premier relevé vient de [la branche de campagne](https://github.com/fraware/frontiere-interet-public/tree/da120566e6bf0df865b33a850be4e56274b2f27b/mesures/irve). La lecture de contrôle à 19 h 01 est propre à cette étude. Ne pas la cumuler avec une autre lecture de la même heure. Les empreintes identifient les flux téléchargés. Ces flux évoluent, les octets historiques complets ne sont pas joints. Pour une nouvelle série, passer le dossier mesures/irve de la branche de campagne et une date de coupure UTC à scripts.persistance24.

## Relecture des pièces publiques

```sh
p=$(mktemp -d)
python -m scripts.formulaires24 "$p/archives"
python -m scripts.tamis24 "$p/bo" > "$p/clauses.txt"
python -m scripts.contrats24 "$p/bo"
python -m scripts.retours24 "$p/bo"
python -m scripts.discordances24
python - "$p/bo" <<'PY'
from scripts.collecte12 import collecter,lire
from pathlib import Path
import sys
collecter(Path(sys.argv[1]), sorted({x[k] for x in lire("appariements22.csv")
    for k in ("origine","retour","resultat_initial","resultat_retour")}))
PY
python -m scripts.recoupements24 "$p/bo"
python -m scripts.pieces24 "$p/pieces"
python -m scripts.parcours24
```

Les archives annuelles sont volumineuses. Pour réutiliser un cache BOAMP déjà constitué, conserver le dossier bo. Une empreinte différente demande un examen de version. Les recherches documentaires complémentaires et la qualification des passages restent manuelles. Les 278 formulaires candidats figurent dans archives/indices.json et le second filtre extrait 26 passages dans clauses.txt. Les quatre transcriptions retenues sont vérifiées dans les XML. Une formulation non reconnue reste possible. Les parcours font des lectures publiques et changent avec les pages.

## Applications et comparateur

Le [protocole des deux machines](../.github/workflows/reprises24.yml) exécute [machines24.py](../scripts/machines24.py). Pour reconstituer le tableau depuis les journaux tant qu'ils restent accessibles, enregistrer les journaux texte des tâches 163489316660 et 163489317034 sous leur numéro suivi de .log dans un dossier et passer ce dossier à python -m scripts.journaux24. Le script contrôle les identifiants de machine, les archives et les codes de sortie. Une nouvelle exécution délivrera ses propres temps.

Ouvrir arbitrage24.html avec ses trois scripts voisins. Pour mettre à jour une copie du site du cycle 23, exécuter python -m scripts.edition24 suivi du chemin de cette copie. La simulation reste locale. Le calcul utilise les coûts non arrondis avant affichage.
