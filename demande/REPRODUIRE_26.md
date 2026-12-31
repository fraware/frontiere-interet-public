# Vérifier le cycle 26

[Étude](ETUDE_26.md) · [Plan de notation](PROTOCOLE_26.md) · [Fichiers figés](gel26.json)

Travailler depuis la racine d'une copie de la branche programme/registres-et-decisions-2027. Les commandes de production remplacent les sorties. Utiliser Python 3.12 et les dépendances de développement du dépôt, ijson, Node, curl et pdftotext. Prévoir plusieurs gigaoctets pour les archives. CSV en UTF-8, séparateur point-virgule, heures UTC. Une case vide indique une donnée inconnue ou inapplicable.

## Contrôles sur fichiers conservés

```sh
set -e
python -m scripts.controle26
python -m scripts.reseaux26
python -m scripts.offres26
python -m scripts.parcours26
python -m pytest -o addopts='' -q tests
for t in portefeuille26 etudes25 information24 preuves23 hybride22
do
  node "tests/$t.cjs"
done
git diff --stat
```

Le contrôle séparé recompte les âges à partir des [5 016 messages réduits](messages26.csv), vérifie les écarts en microsecondes, recalcule les fenêtres et fréquences et vérifie les seuils en arithmétique décimale. Le test du portefeuille recalcule les 32 gains par énumération directe sur des études hétérogènes. Il vérifie aussi la valeur parfaite, les cinq gains isolés, la monotonie de la valeur brute, un budget nul et des signaux sans information.

## Données évolutives

Les [deux](age_source25.csv) [empreintes](age_source26.csv) identifient les lectures du flux dynamique. Pour reproduire la seconde extraction, placer le CSV intégral correspondant dans un fichier age26 et l'instant ISO de fin dans age26.fin, puis exécuter python -m scripts.ages26 avec leur répertoire en argument. L'URL est mise à jour en continu. Le dépôt conserve les cellules nécessaires au calcul, sans garantir la disponibilité ultérieure du fichier national exact. La [coupe horaire de 23 h](coupes26/2026-12-30/23.jsonl) est identique à la [copie de campagne](https://github.com/fraware/frontiere-interet-public/commit/6733861b96352900aa765caa9f83aea9443e7650).

Les [offres publiques](../institutionnel/besoins_publics/manifest_offres_postes.json) sont celles extraites le 12 octobre 2026. La sélection vise le versant État et les formulations explicites du titre selon scripts/offres26.py. Les acronymes isolés et les variantes orthographiques peuvent produire des erreurs. Les délais emploient des différences de dates civiles, sans ajouter un jour.

Les contrôles des parcours vérifient la présence d'un lien dans la page d'entrée puis le contenu du flux, du PDF ou du tutoriel. Les [deux lectures supplémentaires](parcours26/) sont datées au début de chaque contrôle. Pour un nouveau passage, exécuter python -m scripts.veille25 dans une copie, avec un dossier de sortie distinct en argument. Les outils de collecte, de réseau ou d'extraction peuvent échouer. Un retour observé mesure le délai entre deux contrôles, sans dater le rétablissement réel.

## Commande publique

```sh
set -e
p=$(mktemp -d)
python -m scripts.archives21 > "$p/reseaux"
python -m scripts.fonctions26 "$p"
python -m scripts.avis26 "$p"
python -m scripts.echantillon26 "$p"
python -m scripts.chronologie26 "$p"
curl -fsSL https://static.data.gouv.fr/resources/donnees-essentielles-de-la-commande-publique-fichiers-consolides/20260808-022147/decp-2019.json -o "$p/national"
python -m scripts.extraire26 "$p"
python -m scripts.identites26 "$p"
python -m scripts.annuaire26 "$p"
python -m scripts.registre26 "$p"
python -m scripts.controle26
```

La commande archives21 relit les jours du 1er octobre 2019 au 30 septembre 2026. Le fichier national contrôlé compte 803 487 lignes. Les renseignements de [l'annuaire](https://recherche-entreprises.api.gouv.fr/) peuvent évoluer. Les empreintes des réponses conservées dans les tables repèrent une divergence. En cas d'écart, conserver le gel original, isoler la nouvelle extraction et documenter la différence. Les réponses intégrales de l'annuaire ne sont pas publiées.

Le filtre conserve temporairement les paires de score au moins égal à 0,55. La comparaison par empreinte de la suite des 30 identifiants empêche de réattribuer les appréciations à un autre tirage. Les appréciations qualitatives restent des jugements de lecture. Pour les dates remplacées, reprendre les commandes de [relecture des archives 2022](REPRODUIRE_25.md), puis lancer python -m scripts.archives25 et python -m scripts.anterieures26 avec le même répertoire en argument. La sélection stricte écarte les textes libres et les premiers rectificatifs concurrents.

À la révision du gel, lancer python -m scripts.evaluer26 avec le dossier des archives quotidiennes comme argument. [État au 31 décembre](evaluation26.csv). La collecte future est distincte de la notation. Les fichiers corrompus interrompent le calcul. Une journée absente rend la fenêtre incomplète. Les performances historiques n'entrent jamais dans cette sortie.

## Finances et coûts

Exécuter python -m scripts.pieces26 avec un dossier temporaire existant en argument. Comparer les [empreintes](documents26.csv) et les [annexes](engagements25.csv). La recherche textuelle vise les références exactes par organisme, sans reconnaissance optique. Les montants rapprochés proviennent des données de clôture du [cycle 23](clotures23.csv). Les comptes rendus annuels peuvent couvrir une autre période que le versement recherché.

Les montants des [onze sites](charges24.csv) et volumes principaux ont été relus dans le [tableau de la chambre régionale](https://program-evaluation.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf#page=122). L'accès au texte indexé a fonctionné, les deux téléchargements directs ont renvoyé une erreur 503. Les bornes alternatives proviennent du [cycle 25](repas25.csv). Le coût direct moyen publié par la DRAAF est multiplié par le volume et le taux de réduction supposé, dans la limite des achats. Aucun cumul avec les coûts indirects. Arrondir après agrégation.

## Reprises et interface

Les [journaux GitHub](https://github.com/fraware/frontiere-interet-public/actions/runs/52859103105) des tâches 163635777520 et 163635777848 doivent être placés dans un répertoire sous les noms de ces tâches avec l'extension .log. Lancer python -m scripts.machines26 avec ce répertoire en argument. Les lignes Worker ID, MESURE24 et DEPENDANCE26 suffisent. Le temps total comprend les contrôles supplémentaires. La durée d'une nouvelle exécution variera.

Ouvrir arbitrage26.html dans le répertoire demande. Pour mettre à jour une copie du site du cycle 25, passer à python -m scripts.edition26 le chemin du répertoire contenant index.html. Vérifier les liens depuis l'accueil et comparaison21.html. Les contrôles effectués sous Chromium couvrent des largeurs de 375 et 1 200 pixels, le budget nul, une saisie invalide, la réinitialisation, la visibilité en mode impression et l'export de 32 lignes plus l'en-tête.
