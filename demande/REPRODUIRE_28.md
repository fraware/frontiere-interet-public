# Vérifier le cycle 28

[Résultats et décisions](ETUDE_28.md) · [Données du cycle 27](REPRODUIRE_27.md)

## Contrôles sur une copie de travail

Python 3.12 avec les dépendances de développement, Node et ijson pour la relecture des données nationales. Les commandes de production remplacent les sorties correspondantes. Partir de la racine du dépôt. Les CSV utilisent UTF-8 et le point-virgule. Les champs laissés vides indiquent une preuve manquante ou un calcul inapplicable.

```sh
set -eu
python -m scripts.controle26
python -m scripts.mesures28
python -m scripts.maintenance28
python -m scripts.mandats28
python -m scripts.archives21 >/tmp/reseaux28
python -m scripts.risques28 /tmp/reseaux28
python -m pytest -q -o addopts='' tests/test_cycle28.py
node tests/sequence27.cjs
node tests/calendrier28.cjs
sha256sum --check demande/empreintes28.txt
```

Le contrôle des procédures est lié à la révision examinée. Pour un changement ultérieur, comparer les droits, les conditions, les étapes et les empreintes avant de régénérer le registre. Le fichier maintenance27.csv reste la photographie antérieure. La commande scripts.maintenance27 produit désormais conditions_heritees.csv.

## Preuves et vérifications complémentaires

**Disponibilité.** Les trois entrées du [dictionnaire de lectures](instantanes28/etats.json) reprennent l'ordre des identifiants du parc de scripts.irve23. Chaque nombre pointe vers une paire horodatage et état. L'indice zéro désigne une absence. Les [lectures compactes](https://github.com/fraware/frontiere-interet-public/tree/e2aa7deeb0408e5326d1d20807e8dff234f74dbc/mesures/irve/2026-12-31) de 11, 12 et 13 h ont été reconstruites à partir des trois téléchargements du [flux national](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique) et comparées intégralement avant extraction. Pour reproduire cette étape avec les originaux, fournir à scripts.mesures28 les six chemins alternés (CSV brut, JSONL compact) dans l'ordre. Seuls les champs nécessaires de la cohorte sont conservés ici. L'empreinte du flux entier ne permet pas de le récupérer. Les horodatages futurs, régressions, corrections à heure égale et absences sont distincts. Aucune interpolation. Les [parcours publics](instantanes28/parcours.json) ont été contrôlés par scripts.parcours24.produire, sans connexion ni soumission de données. Le premier échec détecté et le dernier échec avant retour sont des mesures différentes.

**Marchés et finances.** Prévoir plusieurs gigaoctets temporaires. Reprendre les [extractions du cycle 27](REPRODUIRE_27.md) dans le même répertoire. Les fichiers sources sont contrôlés par empreinte. Les modifications de l'édition publique interdisent une reproduction strictement identique.

```sh
p=$(mktemp -d)
python -m scripts.paiements27 "$p"
python -c 'from scripts.notifications25 import URL;print(URL)' | xargs -I{} curl -fsSL '{}' -o "$p/national"
python -c 'from scripts.collecte12 import collecter;from pathlib import Path;import sys;collecter(Path(sys.argv[1]),"19-168715 22-129297 20-146861 22-143259 25-141387".split())' "$p/a28"
python -m scripts.dossiers28 "$p"
sha256sum --check demande/empreintes28.txt
```

Les cinq [avis DILA](avis28.csv) sont vérifiables individuellement. Les quatre premiers ont été comparés octet par octet aux fichiers normalisés du cycle précédent. Pour la [consolidation nationale](https://static.data.gouv.fr/resources/donnees-essentielles-de-la-commande-publique-fichiers-consolides/20260808-022147/decp-2019.json), filtrer sur les neuf premiers chiffres de l'identifiant acheteur et les termes du script. Contrôler les rangs 309131 et 507674. Un libellé générique ou une autre personne morale peut échapper au filtre. Les dates de clôture sont en UTC.

[Chicago, contrats](https://data.cityofchicago.org/Administration-Finance/Contracts/rsxa-ify5) et [paiements](https://data.cityofchicago.org/Administration-Finance/Payments/s4vu-giwb). Conserver le numéro, l'identifiant et le nom du fournisseur. Les révisions publiées sont triées par approbation et numéro. Une date sans heure n'établit pas l'ordre intrajournalier. [Austin, contrats](https://data.austintexas.gov/resource/84ih-p28j.csv) et [comptabilité](https://data.austintexas.gov/Budget-and-Finance/Austin-Finance-Online-eCheckbook/8c6z-qnmj). Réunir les lignes ayant les trois premiers champs de référence communs pour un même contrat et fournisseur. Les sélections de Chicago et les agrégations d'Austin ont été recalculées en SQL, montants en centimes.

**Restauration.** [Étude ADEME, PDF](https://draaf.normandie.agriculture.gouv.fr/IMG/pdf/rapport_etude_couts_restauration_scolaire_et_transition.pdf), SHA-256 d8ce179ad5e0a8a6102e4d713fc843b2314819970ef095d029d38ac265c4f8f5. Transcription manuelle des figures 6, 7, 10 et 11 aux pages 21, 22, 24 et 25. Les figures 8 et 12 ventilent le prix du repas livré, qui est déjà inclus. Les nombres de repas adultes sont respectivement 20 et 50. Pour 500 élèves le texte et les légendes divergent sur le nombre d'encadrants (37,5 et 40). Les chiffres publiés sont conservés sans recalage.

**Emploi.** Les partitions du registre de recrutement sont contrôlées par scripts.postes27. L'appariement requiert les mêmes intitulé, métier, localisation, organisme, versant et date de vacance, dans les 90 jours après clôture. Les références du [registre](emplois28.csv) servent de clés de recherche. Les annonces de [Bourges](https://www.emploi-territorial.fr/offre/o018260327000977-conseiller-numerique) et de [Metz](https://choisirleservicepublic.gouv.fr/offre-emploi/2026-2296837/) décrivent des postes. Une annonce similaire de la DISI portant une autre référence ne justifie aucune substitution.

**Prévision.** Les règles de scripts.rares27 régénèrent les probabilités à partir des dossiers antérieurs. scripts.risques28 fige les pertes et rééchantillonne avec remise 457 groupes de noms par tirage, 5 000 fois, graine 2801, quantiles inclusifs. Chaque observation contribue selon son poids dans le tirage. Les retraits sont des tests d'influence sur l'évaluation, sans réentraînement. Les noms normalisés ne garantissent pas l'identité juridique. Les dépendances temporelles, l'apprentissage partagé et la sélection rétrospective des règles limitent l'interprétation de la plage de sensibilité.

**Comparateur.** La probabilité de deux livraisons à temps vaut (1 − λ) pᵢpⱼ + λ min(pᵢ,pⱼ). Conditionner la deuxième livraison sur le premier résultat, y compris le cas d'une absence. Les branches impossibles sont écartées. La fiabilité commune suit séparément le mécanisme du cycle 27. Le délai attendu correspond à la somme conditionnelle en série et à l'espérance du maximum en parallèle. Le coût quotidien est linéaire et indépendant du scénario. Aucun délai absolu de décision n'est modélisé. Les tests comparent les cas limites à l'ancien moteur et aux valeurs analytiques du maximum de deux durées. Pour le site, utiliser scripts.edition28 sur une copie du site 27.

**Environnements.** [Procédure](../.github/workflows/transfert28.yml) et [extraits des journaux](instantanes28/machines.json). La source fournit son empreinte par un canal distinct du transfert. Chaque destination vérifie le fichier, n'autorise que l'interface locale pendant la restauration et teste les trois applications. Conservation temporaire de l'archive GitHub pendant un jour. Une nouvelle préparation peut produire une empreinte différente.
