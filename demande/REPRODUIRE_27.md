# Vérifier le cycle 27

[Étude et décisions](ETUDE_27.md) · [Gel de 2027](PROTOCOLE_26.md)

Utiliser une copie de travail depuis la racine du dépôt. Les commandes de production remplacent les sorties correspondantes. Python 3.12, dépendances de développement du projet, ijson, Node, curl et pdftotext sont nécessaires pour tout rejouer. Prévoir plusieurs gigaoctets disponibles. Les CSV utilisent le point-virgule et UTF-8. Les heures sont en UTC. Une case vide indique une information manquante ou inapplicable.

## Contrôles sur fichiers conservés

```sh
set -e
python -m scripts.controle26
python -m scripts.campagne27
python -m scripts.postes27
# Le recensement historique est figé. Pour le diagnostic courant, utiliser scripts.maintenance28.
python -m scripts.archives21 > /tmp/reseaux27
python -m scripts.rares27 /tmp/reseaux27
python -m pytest -o addopts='' -q tests
for t in hybride22 preuves23 information24 etudes25 portefeuille26 sequence27
do
  node "tests/$t.cjs"
done
git diff --stat
```

La série IRVE combine les [lectures nouvelles](coupes27/) et celles des cycles 24 à 26, sans combler les intervalles vides. Les 18 cases vont de 18 h le 30 décembre à 11 h incluse le lendemain. La dernière lecture est datée de 11 h 33. Pour vérifier les six dernières heures closes en temps réel, utiliser python -m scripts.campagne27 avec le répertoire mesures/irve de la [branche de collecte](https://github.com/fraware/frontiere-interet-public/tree/observatoire/irve-30j-20261230) comme argument. Le premier relevé des [parcours](parcours27/) est la [copie du passage programmé](https://github.com/fraware/frontiere-interet-public/commit/d4698040e94a5265930c3cb54004bc80b5dfc824). Les erreurs éventuelles sont conservées.

Les [16 partitions d’offres](../institutionnel/besoins_publics/manifest_offres_postes.json) sont contrôlées avant publication des résultats. Les références à variantes multiples sont exclues. Une réapparition exige même métier, versant, organisme, localisation, intitulé normalisés et même date de vacance renseignée. On conserve la première nouvelle référence publiée dans les 90 jours après clôture. Un intitulé modifié peut échapper au filtre. Le contrôle ne dispose pas d’un identifiant de poste permanent.

## Avis et identités

```sh
set -e
p=$(mktemp -d)
python -m scripts.perimetres27 "$p/a27"
curl -fsSL 'https://geo.api.gouv.fr/communes?fields=nom,code,siren,codesPostaux' -o "$p/communes27"
curl -fsSL 'https://static.data.gouv.fr/resources/donnees-essentielles-de-la-commande-publique-fichiers-consolides/20260808-022147/decp-2019.json' -o "$p/national"
python -m scripts.identification27 "$p"
```

Les réponses JSON de l’API BOAMP sont ordonnées par clé avant empreinte, selon le [collecteur](../scripts/collecte12.py). Les [468 empreintes](avis26.csv) et les identifiants sont vérifiés. Les codes CPV désignent des familles de prestations. Comparaison exacte des ensembles de codes extraits et des lieux normalisés. Comparaison des titres ou descriptions des lots après tri et normalisation, ou de deux déclarations de lot unique. Les champs absents, les formulations non prises en charge et les actes manquants empêchent toute conclusion. Les deux familles de termes de la [signature](../scripts/fonctions26.py) doivent concorder.

Les propositions communales exigent une dénomination explicite de mairie, ville ou commune, le nom de la ville concordant et un seul candidat après filtrage sur les deux premiers caractères du code géographique et du code postal. Ce filtre est imparfait pour les adresses spéciales et ultramarines. Il n’établit pas l’identité historique. Les lignes candidates DECP sont relues à leur rang dans l’édition contrôlée. Une divergence d’identifiants empêche l’usage de la proposition. Les deux rapprochements retenus sont des dossiers à instruire, sans étiquette de vérité terrain.

## Prévisions

Le calcul retrouve les 638 lignes antérieures, les dates, les effectifs et les probabilités à huit décimales. Pour chaque fenêtre, n observations d’apprentissage dont k positives, et m observations du groupe dont j positives. Les variantes sont zéro, (k+1)/(n+2), (j+1)/(m+2), k/n, (k+0,5)/(n+1), (k+1)/(n+100), (k+2)/(n+100) et (j+50p)/(m+50), où p est la fréquence globale lissée du cycle 26. La perte est la moyenne des carrés des écarts entre probabilité et indicatrice. Le test la recalcule en décimal. Les années correspondent à l’ouverture des fenêtres. Les variantes ont été conçues après observation de la rareté. Ne pas les utiliser pour modifier le protocole prospectif.

## Arbitrage séquentiel

Les valeurs de fiabilité q et de livraison p restent propres à chaque étude. À l’extrême indépendant, la probabilité que les deux mécanismes donnent la classe vraie par la voie fiable est q₁q₂. À l’extrême commun, elle vaut min(q₁,q₂). Un tirage non fiable peut aussi donner la classe vraie par hasard. Le paramètre de mélange interpole ces deux lois sans changer les marginales. Les frais sont dus même en l’absence du résultat. Le coût d’attente est le maximum en parallèle et la somme des étapes engagées en série.

Le programme minimise les coûts joints pondérés dans chaque branche. Pour chaque première réponse, il choisit entre arrêter et acheter l’une des études restantes dans le budget. La première décision est prise avant connaissance du signal. Le gain d’une politique entièrement fixée est affine dans le mélange. Le meilleur gain est le maximum de fonctions affines. Le regret de la politique fixée est donc convexe et son maximum est atteint à une extrémité. Le test énumère séparément les quatre configurations binaires de fiabilité et retrouve les valeurs indépendantes du cycle 26.

Ouvrir arbitrage27.html localement. Pour mettre à jour une copie du site du cycle 26, lancer python -m scripts.edition27 avec le répertoire contenant index.html comme argument. Les contrôles Chromium ont couvert 375 et 1 200 pixels, le budget nul, une valeur invalide, la réinitialisation, l’impression et l’export simultané.

## Comptes publics et reconstructions

```sh
set -e
p=$(mktemp -d)
python -m scripts.paiements27 "$p"
python -m scripts.contrepreuve27 "$p"
python -m scripts.repas27 "$p"
```

Les [quatre requêtes et empreintes](comptes27.csv) identifient les éditions lues. Une mise à jour ou un ordre différent des lignes peut faire échouer un contrôle. Conserver alors les deux versions séparément. Les exports complets des portails évolutifs ne sont pas redistribués.

- [Chicago, paiements](https://data.cityofchicago.org/Administration-Finance/Payments/s4vu-giwb) et [contrats](https://data.cityofchicago.org/Administration-Finance/Contracts/rsxa-ify5). Sur 249 lignes de la journée avec référence et bon, 169 ont une référence numérique. Cent ont un numéro de bon unique dans la sélection et une référence numérique. On retient les 85 avec une unique ligne initiale approuvée à la date du paiement, même contrat et même nom de fournisseur, identifiant renseigné. Les avenants ne multiplient pas les paiements.
- [Austin, registre de paiements](https://data.austintexas.gov/Budget-and-Finance/Austin-Finance-Online-eCheckbook/8c6z-qnmj) et [contrats](https://data.austintexas.gov/Budget-and-Finance/Contracts/84ih-p28j). Comparer 3 280 lignes payées à 102 entrées CT par type, département, référence, identifiant et nom du fournisseur. La clé de ligne comprend la pièce référencée et ses numéros de ligne. Aucune extrapolation aux autres types de dépenses.
- [Vienne, tableau 7](https://www.ccomptes.fr/sites/default/files/2025-10/ARA202546.pdf#page=41) et [Dijon, tableau 19](https://www.ccomptes.fr/sites/default/files/2026-11/BFR2026-34-35.pdf#page=74). Les postes sont transcrits dans scripts/repas27.py. Contrôle du fichier intégral, de la présence des montants et des volumes aux pages indiquées, sommation décimale et vérification des ratios. Les lignes détaillées et leurs sous-totaux ne sont jamais additionnés ensemble.

La [première tentative](https://github.com/fraware/frontiere-interet-public/actions/runs/52957550934) s’est arrêtée sur le contrôle de l’interface réseau. Les journaux de la [seconde](https://github.com/fraware/frontiere-interet-public/actions/runs/52957900015) doivent être enregistrés dans un répertoire sous les noms 163963317897.log et 163963318274.log, puis relus par python -m scripts.machines27 avec ce répertoire en argument. Le [protocole](../.github/workflows/autonomie27.yml) archive localement les sources, outils, PostgreSQL, npm et dépendances. Les deux machines ont utilisé leur propre archive. Il faut une exécution Linux jetable autorisant un espace réseau isolé.
