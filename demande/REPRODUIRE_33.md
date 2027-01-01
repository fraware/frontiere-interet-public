# Cycle 33 · Registre de reproduction

Base 60deaed9a28e3b44ba9febe90f735305461dd0ab. Utiliser Python 3.11 ou 3.12, Node.js 22 ou 24, pytest et Poppler. Depuis la racine d’une copie propre, les contrôles suivants ne sollicitent aucun service distant.

```sh
set -eu
d=$(mktemp -d)
python -m scripts.conservation33 restaurer "$d"
python -m scripts.fenetres33 "$d"
node tests/decisions33.cjs
python -m pytest -q tests/test_cycle33.py
git diff --exit-code -- demande
```

## Deux copies et deux usages

Les [réponses des services de recharge](originaux33.csv) sont conservées sans transformation dans [deux archives XZ](observations33/), une par flux. Les longueurs et SHA-256 délimitent et vérifient chaque réponse. [QualiCharge](https://www.data.gouv.fr/datasets/infrastructures-de-recharge-pour-vehicules-electriques-donnees-ouvertes) et [consolidation nationale](https://transport.data.gouv.fr/resources/84098), données ouvertes au 1er janvier 2027, Licence Ouverte 2.0. Les deux chaînes partagent des données. Le lecteur refuse de remplacer un relevé existant.

La copie conservée séparément, Frontiere_Preuves_33.zip, contient également les documents judiciaires et municipaux, le rapport sur les coûts et le fichier de sessions. Elle est destinée au contrôle interne. [Inventaire et empreintes](pieces33.csv). Pour la relire dans une copie du dépôt avec le fichier ZIP dans le répertoire courant, prévoir environ 350 Mo libres.

```sh
python -m scripts.conservation33 verifier Frontiere_Preuves_33.zip
p=$(mktemp -d)
unzip -q Frontiere_Preuves_33.zip -d "$p"
python -m scripts.justice33 "$p/justice"
python -m scripts.archives33 "$p/public"
python -m scripts.energie33 "$p/sessions.csv"
python -m scripts.fenetres33 "$p/irve"
git diff --exit-code -- demande
```

Le paquet inclut les sources de calcul du cycle. Les modules hérités restent dans le dépôt. Il assure une seconde conservation des observations, sans garantie de rétention perpétuelle ni de séparation physique des stockages.

## Observations

Les coupes du [parc du cycle 31](points31.csv) retiennent les identifiants présents à 10 h 41 min 10 s parmi les quatre groupes franciliens et le témoin FRS49. Le calcul distingue les entrées, sorties, avances et retours en arrière. Un changement entre deux lectures encadre la visibilité dans le fichier, sans dater l’ingestion. Pour [la couverture](couverture33.csv), le dénominateur est un objectif de 96 quarts d’heure UTC par jour. Une paire ne compte que si les deux téléchargements tiennent dans le même quart d’heure. La grille du 26 décembre au 1er janvier mesure uniquement cette campagne et inclut le jour en cours. Les créneaux futurs ne sont pas des incidents. Pour tester la cadence, recueillir sept journées révolues, repérer des sauts synchrones et distinguer les jours sans événements de ceux sans collecte. Aucun programme horaire n’a été réactivé.

Le [fichier Avere-France](https://www.data.gouv.fr/datasets/sessions-de-charges-advenir-et-ademe-departements) de novembre 2026 est filtré sur la région 11 et le domaine en_opu. Retenir les débuts de novembre, comparer toutes les colonnes pour le dédoublonnement de sensibilité, exiger fin postérieure au début et énergie finie non négative. Des sessions distinctes pourraient partager tous leurs champs. L’horaire est utilisé tel que fourni. Absence d’identifiant de borne. Aucune jointure par département.

Pour [les parcours publics](postes33.csv), comparer [la tâche GitHub](https://github.com/fraware/frontiere-interet-public/actions/runs/53141443518) et la commande python -m scripts.poste33 sur le second poste. L’ASN est celui que renvoie https://ipinfo.io/org avant et après lecture. Aucune adresse IP enregistrée. Un proxy peut varier selon la destination. Le seuil de simultanéité adopté au cycle 30 est de cinq minutes.

## Contrats, comptes et archives

[Éditions mensuelles](editions33.csv) du [portail de la justice administrative](https://opendata.justice-administrative.fr/DTA/). Pour rejouer la recherche sur les treize éditions choisies, lancer python -m scripts.extraire33 dans un dossier vide passé en argument, puis python -m scripts.justice33 sur ce dossier. Le premier calcule les empreintes des ZIP, parcourt les membres XML et applique le filtre textuel sur marché, facture ou décompte, paiement et société. Le second contrôle juridiction, dossier, mentions des parties et présence d’un montant avec vocabulaire de paiement dans le point numéroté. Les dates ont été contrôlées dans le même point. Les qualifications du [codage](codage33.csv) reposent sur la lecture de la décision. Les motifs priment sur les demandes des parties. L’algorithme ne prouve ni le sens de la phrase ni l’exhaustivité. Ne pas additionner des montants de portée différente.

Pour [Romans-sur-Isère](romans33.csv), installer ijson et passer le fichier decp-2019.json des [éditions nationales](editions29.csv) à python -m scripts.recouper33. Le contrôle repose sur la date de notification et les deux SIRET. Deux déclarations ne comptent pas pour deux paiements. Pour Paris, voir [le rapprochement précédent](reglements32.csv).

[Archives de Bourg-en-Bresse](https://www.bourgenbresse.fr/205-marches-publics.htm). Pages PDF et montants affichés dans lampes33.csv. L’édition 2014 est numérisée et sa recherche optique reste incertaine. Écarter les prestations de remplacement systématique et conserver les références originales. Pour les [coûts](budgets33.csv), relire le [rapport Ravignon](https://www.info.gouv.fr/upload/media/content/0001/10/94c0e2e400ccd5401cdac08eb2e409b31d1ce6b1.pdf#page=90), page PDF 90, page imprimée 83. Les résultats utilisent les 638 fenêtres et la règle sélective du cycle 32 sans réestimation. Chaque scénario applique le même coût à chaque signal et valorise un retour à 5 000 €.

## Reprises et décisions

[Journal de la campagne](https://github.com/fraware/frontiere-interet-public/actions/runs/53141309831). Relancer composants33.yml sur GitHub Actions. Vérifier la somme du transfert, puis les lignes OBS33 des trois tâches. Chaque essai repart d’un dossier neuf. Les logiciels système, Node, le client npm, les sources et les outils sont prépositionnés. Le cas vide retire le cache des dépendances applicatives. Les deux originaux ciblés sont retirés lors de leur substitution. L’adaptateur local expose [isDeepStrictEqual](https://nodejs.org/api/util.html#utilisdeepstrictequalval1-val2-options). La [seconde bibliothèque](https://registry.npmjs.org/fast-stable-stringify/1.0.0) est vérifiée par SHA-512 avant isolement. Les verrous sont expérimentaux. La vérification contrôle les noms, versions et résolutions depuis AJV, cinq assertions pour chacun des cent cas puis la différence entre zéros signés. Les durées incluent les vérifications et varient entre machines.

Le calculateur utilise deux tirages indépendants d’encaissement. Conditionnellement à l’état réel, le second test copie le premier avec probabilité c, sinon il applique de nouveau sensibilité et spécificité. Hors cas dégénéré, c est la corrélation conditionnelle. La décision précède les tirages. Les branches inaccessibles sont exclues. Les comparaisons utilisent des masses entières en BigInt. Le contrôle distinct énumère les états, erreurs, copies et financements, et regroupe les mondes selon les seules données observables.
