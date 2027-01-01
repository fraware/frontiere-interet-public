# Reproduire les résultats du cycle 35

[Étude](ETUDE_35.md) · [Inventaire de 330 pièces](pieces35.csv)

L’archive de travail Frontiere_Preuves_35.zip est conservée séparément. SHA-256 `11866cbfa9aeedf5d5f130fc38fcfeb674ef75c7f71132aba2a1f802116ee460`. Les fichiers dynamiques d’origine évoluent. Un nouveau téléchargement constitue une nouvelle observation. La reproduction exacte des relevés exige la copie datée. Les tests publics recalculent les agrégats à partir des données déposées.

## Contrôles

Depuis la racine, avec Python 3.12, pytest et Node 24, dans un environnement jetable. Le vérificateur exécute les modules npm épinglés après contrôle des empreintes.

```sh
python -m pytest -q -o addopts='' tests/test_cycle34.py tests/test_cycle35.py
node tests/risques35.cjs
python -m scripts.preuves35 Frontiere_Preuves_35.zip
unzip -q Frontiere_Preuves_35.zip -d pieces35
python -m scripts.verifier35 pieces35
```

Le contrôle sur pièces vérifie les empreintes des copies et index, les XML historiques, les dates BODACC, les établissements lyonnais, les rapprochements individuels, les montants calculés et le chronomètre. Les dates transcrites des décisions, la lecture des scans et les qualifications juridiques demandent aussi une relecture humaine. Les empreintes garantissent l’identité des copies, sans garantir l’exactitude du contenu.

## Retrouver les observations

- **Énergie.** [Bélib’](https://opendata.paris.fr/explore/dataset/belib-points-de-recharge-pour-vehicules-electriques-disponibilite-temps-reel/) et [Qualicharge](https://proxy.transport.data.gouv.fr/resource/qualicharge-irve-dynamique). Les index ev1.json et ev2.json donnent les URL des exports, le référentiel et les heures UTC. Le rapprochement exclut les identifiants statiques ambigus et les doublons amont. Pour la campagne distincte du 2 au 8 janvier, exécuter `python -m scripts.fenetres35 bilan` sur les paires restaurées par [le bilan planifié](../.github/workflows/bilan34.yml). Chaque paire doit tenir dans un seul quart d’heure UTC. En cas de doublon, conserver la première paire terminée. Comparer les lectures disponibles consécutives du même flux. L’intervalle va du début de la précédente à la fin de la suivante. Seuils de progression de 25, 50 et 75 % du parc fixe, avec au moins 95 % du parc présent aux deux lectures. Le seuil central est descriptif. Une interruption élargit l’intervalle. Les reculs sont comptés séparément. Aucune interpolation.
- **Finances.** [Règlements](reglements32.csv), [archives judiciaires](justice33.csv), [rangs nationaux](liaisons34.csv), [Paris](https://opendata.paris.fr/explore/dataset/liste-des-marches-de-la-collectivite-parisienne/), [Châteaudun, deux XML du 20 février](https://opendata.justice-administrative.fr/DTA/2026/02/TA_202602.zip). En Touraine, recherche dans 45 documents du syndicat par reconnaissance de caractères et relecture visuelle des deux tableaux retenus, page 2 des fichiers smt763 et smt543. Couverture non exhaustive. Pour refaire le filtrage des [six éditions](editions29.csv), placer les JSON d’origine dans editions, installer ijson 3.6.0 puis exécuter `python -m scripts.archives35 editions extrait` et `diff -r extrait pieces35/identites`. Rang à partir de 1. Les recherches par SIREN, acheteur et objet sont conditionnelles aux candidats recensés. Le millésime du fichier ne fixe pas l’année du marché.
- **Identités.** [Références municipales](attributions31.csv), [déclaration 2026](bourg32.csv) et [registre des étapes](identites35.csv). Les annonces du BODACC et l’annuaire public sont archivés. Les comptes sociaux de Sonepar France 2022, p. 44, sont référencés en ligne uniquement. Une radiation ou une fusion ne prouve pas la reprise d’une prestation.
- **Temps.** Les [six fiches](instruction35.csv) sont issues des avis [présélectionnés](alertes23.csv). Pour une nouvelle session, utiliser `python -m scripts.instruction35 pieces35/activite nouvelle.jsonl profil`. Le temps monotone va de l’affichage à la justification. L’issue future n’est pas montrée. Séparer les profils et distinguer le tri de l’instruction complète.
- **Reprise.** [Premier essai](https://github.com/fraware/frontiere-interet-public/actions/runs/53181586306), [rejeu corrigé](https://github.com/fraware/frontiere-interet-public/actions/runs/53181978643), [procédure](../.github/workflows/reprise35.yml), [empreintes des distributions](communs32.csv). Les quatre substitutions portent sur path-parse, ms, fast-deep-equal et fast-json-stable-stringify. Les autres composants servent de témoins. Le périmètre se limite aux points d’entrée et cas testés.
- **Accès.** [Exécution hébergée](https://github.com/fraware/frontiere-interet-public/actions/runs/53181737089) et [traces](observations35/). L’ASN de sortie est contrôlé avant et après. Les trois machines sur le même réseau ne comptent que pour une seule origine. Les refus restent distincts des pannes.
- **Arbitrage.** [Calcul](risques35.js) et [énumération indépendante des politiques](../tests/risques35.cjs). Deux périodes, décisions initiales parmi aucune, A, B ou A et B. L’aléa de délai porte sur A et conditionne simultanément le surcoût, les jours mobilisés et l’accès à C. Toute branche de probabilité positive doit respecter les ressources. La décision maximise le gain net espéré, sans prime de risque. Les probabilités sont des hypothèses saisies en pourcentage entier.
