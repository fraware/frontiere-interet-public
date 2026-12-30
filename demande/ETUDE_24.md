# Cycle 24 • Quelles informations changent la décision ?

30 décembre 2026 · [Reproduction et sources](REPRODUIRE_24.md) · [Comparateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage24.html)

**Pour un fournisseur**, une durée publiée sert à programmer une vérification manuelle. Seules 12 des 884 dates proposées correspondent à un nouvel avis de même libellé à 90 jours près. **Pour un acheteur**, le document le plus prometteur à Carcassonne est le bordereau des quantités payées. **Pour une direction**, le comparateur chiffre le gain maximal attendu d'une information parfaite avant de commander une étude.

## P1.1.32 • Les échéances de 2022

Les deux [archives annuelles de la DILA](https://echanges.dila.gouv.fr/OPENDATA/BOAMP/FluxHistorique/Boamp_v240/2022/) contiennent les [2 145 originaux recherchés](formulaires24.csv). Les identifiants, dates de publication et fins de diffusion concordent. Les mentions de remise repérées dans les XML ont été confrontées à une recherche distincte dans le catalogue JSON, autre représentation des mêmes déclarations. Les deux lectures ne constituent pas deux attestations indépendantes.

| Avis | Remise indiquée en 2022 | Fin de diffusion |
|---|---|---|
| 22-10424 | 21 février à 15 h | 21 février |
| 22-30015 | 7 avril à 15 h | 7 avril |
| 22-39303 | 5 avril à midi | 31 mai |
| 22-59316 | 17 mai à midi | 1er juillet |

On passe de 3 907 à **3 911 sur 6 052** appels de la sélection réseaux avec au moins une date candidate (64,62 %). En écartant les dix [conflits antérieurs](indices23.csv), il en reste 3 901. Pour les 2 141 autres sans date retenue, les règlements de consultation et rectificatifs restent à retrouver. Le filtre lexical peut manquer des formulations. Ont notamment été écartées une ancienne procédure (22-86568), une limite de questions (22-101047) et une ouverture (22-22188).

## P1.1.33 • Prévoir le retour d'une consultation

Le [panel](contrats24.csv) reprend 3 653 séries du cycle 22, parues entre octobre 2019 et mars 2022. La cible est la première nouvelle publication entre 270 et 1 643 jours avec acheteur et objet normalisés identiques. Les [89 retours](retours24.csv) ont été relus. Un changement de libellé peut masquer une remise en concurrence et un avis identique peut être une relance. La fenêtre se termine au plus tard le 30 septembre 2026.

On ajoute à la publication la durée exprimée en mois ou années, de 12 à 48 mois. Les lots doivent tous indiquer une durée compatible. Un nombre structuré de reconductions multiplie la durée par un plus ce nombre, sous hypothèse de périodes identiques. On s'abstient au-delà de 48 mois ou en présence de durées incompatibles. Les clauses libres et la date réelle de notification restent des sources d'erreur. Sur 935 durées exploitables, 884 permettent cette projection, dont 171 avec reconductions positives.

| Parution, mêmes séries | Séries | Retours | Durée initiale et options à ±90 j | Forfait 36 mois à ±90 j |
|---|---:|---:|---:|---:|
| 2019–2020 | 473 | 23 | 9 | 6 |
| 2021–mars 2022 | 411 | 15 | 3 | 4 |
| Total | 884 | 38 | 12 | 10 |

Sur les mêmes séries, la durée initiale seule réussit 9 fois et 48 mois fixes 7 fois. Face à 36 mois, [3 succès communs, 9 gains et 7 pertes](discordances24.csv) expliquent le faible écart. L'avantage s'inverse sur la période récente. Les 43 séries alloties comptent deux retours et aucun succès du modèle prolongé. Le rappel atteint 12/38 sur le périmètre commun et **12/89 sur le panel**, avec 2 769 abstentions. Une alerte à 36 mois sur toutes les séries atteint 21/89 au prix de 3 653 alertes. [Résultats à 30, 90 et 180 jours](scores24.csv).

Pour 20-140847, la projection au 17 novembre 2022 est proche de la nouvelle publication du 15 septembre. Le terme écrit au 31 décembre est différent. Pour 21-29088, le doublement de deux à quatre ans illustre le risque de compter deux fois une option. Cette évaluation rétrospective ne justifie pas une alerte automatique de renouvellement.

## P1.1.34 • Des objets aux équipements

[Neuf successions, 36 avis vérifiés](actifs24.csv). Huit paires partagent un code de nomenclature, Eau de Paris fait exception. Aucune ne documente encore le même équipement et les interventions des deux titulaires. À Pierrefeu, la date communale du 13 janvier 2022 diverge de l'attribution publiée du 5 octobre 2023. À Dombasle, les 190 mètres de canalisation ne suffisent pas à identifier le bon de commande.

La [Ville de Carcassonne](https://www.carcassonne.org/marche-public/travaux-dameliotation-et-dextension-des-reseaux-humides) indique que son bordereau présente des quantités utilisées et payées en 2023, 2024, 2025 et du 1er au 24 septembre 2026. La [consultation 26042](suite24.csv) concorde avec l'avis 26-104294. Le bordereau lui-même manque. Il faudrait rapprocher chaque ligne du bon, du site et de l'attestation de réalisation.

## P0.1.23 • Qui a été payé ?

Sur [29 chaînes québécoises](soldes24.csv), aucune pièce retrouvée n'atteste le règlement effectif. Les [requêtes](recherches24.csv) décrivent les résultats visibles, sans prétention d'exhaustivité. Les [empreintes et pages](pieces24.csv) permettent de distinguer deux confirmations partielles.

- 1832543, référence 9001-24-NB03. Les engagements du ministère des Transports, pages 19 et 47, donnent 59 485,00 + 9 483,86 = 68 968,86 CAD. La modification du 19 avril 2024 explique l'écart.
- 1842831, référence 700361609. La réponse ministérielle page 7 confirme 20 144,25 CAD et la date de fin. Elle ne justifie pas les 10 000 CAD supplémentaires.

Un état de décaissement comportant bénéficiaire, date, montant et référence rapprochable reste nécessaire. Une case vide signifie que la preuve manque.

## P0.3.16 • Qui supporte la charge ?

Les [onze établissements](charges24.csv) distinguent effectifs, denrées, repas et opérations annoncées. Les effectifs ne donnent pas la paie chargée. La viabilisation ne sépare pas les factures d'énergie. Deux dénominateurs restent litigieux à Mancy et Quetigny. Pour Vauban, la presse locale rapporte une opération de 1,6 M€ dont 400 000 € d'aide. Pour Jules Haag, le programme de 2021 mentionne 6,8 M€ HT. Ne pas additionner l'ancienne enveloppe de 9 M€ ni les aides au coût total. Aucune ventilation exécutée complète n'est établie.

## P0.5.15 • De l'admission à la prise de poste

Le [rapport social unique 2023](https://www.interieur.gouv.fr/sites/minint/files/medias/documents/2026-02/rsu_2023.pdf) du ministère de l'Intérieur, pages PDF 48, 51, 54 et 57, donne [172 entrées de techniciens SIC](entrees24.csv), soit 82 + 87 + 3. Parmi elles, 44 par concours, soit 15 + 29 + 0. Les [124 admissions des jurys](concours23.csv) se rapportent aux sessions. L'année d'entrée peut différer. Sans correspondance session, nomination, prise de poste et poste vacant, la différence de 80 ne mesure aucun désistement.

## P1.2.12 • Reprise sur deux machines virtuelles

[Exécution GitHub](https://github.com/fraware/frontiere-interet-public/actions/runs/52815959118) · [Six mesures par étape](machines24.csv). Deux machines virtuelles Ubuntu 24.04, identifiants d'exécution distincts, mêmes archives. Temps en secondes, hors téléchargement initial des sources et installation des outils.

| Application | Machine A | Machine B | Écart absolu |
|---|---:|---:|---:|
| Agréments | 9,62 | 9,40 | 0,22 |
| Estime | 55,07 | 59,71 | 4,64 |
| Suite territoriale | 40,97 | 46,56 | 5,59 |

Les six contrôles aboutissent. Deux passages ne mesurent ni la dispersion habituelle ni le délai de reprise par une équipe nouvelle. Les hôtes physiques ne sont pas identifiés.

## P1.3.12 • Trois parcours publics

[Les trois parcours](parcours24.csv) aboutissent en lecture seule. OILHI donne neuf publications distinctes dans son flux, le document de l'ANCT désigne le préfet de département comme délégué territorial et le portail de données de l'État permet de trouver un guide budgétaire et son lien vidéo. La lecture de la vidéo, le dépôt d'une demande et les espaces authentifiés restent hors périmètre.

## P1.4.12 • Combien vaut une meilleure information ?

Le [comparateur](arbitrage24.html) calcule la différence entre le plus faible coût moyen des trois options et la moyenne du coût le plus faible après révélation de l'état. Pour un seul paramètre, la décision minimise le coût moyen conditionnel à sa valeur. Ces gains ne s'additionnent pas.

Les 162 états combinent quatre dimensions de coût à trois niveaux et un scénario binaire groupant délai et échec. Les dimensions sont supposées indépendantes, une même variation relative s'applique aux deux projets. Avec les hypothèses initiales illustratives, le coût attendu passe de 1 003 334 € à 990 850 € sous information parfaite. **12 484 €** est un plafond théorique. Une étude partielle, tardive ou imprécise vaut potentiellement beaucoup moins. Aucun taux de désistement n'est déduit des données de concours.

## P2.11 • La fraîcheur explique la hausse apparente du service

Le [flux national dynamique](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique) est lu sur les mêmes 5 179 points. Deux [coupes figées](coupes24/2026-12-30) ont été retenues pour ce calcul, la première de la campagne et une relecture spécifique à 19 h 01 UTC. Chaque ligne représente un instant. Le statut « en service » inclut les points occupés.

| UTC | Message de moins d'une heure | En service, âge ≤ 24 h | Hors service, âge ≤ 24 h | Indéterminés |
|---|---:|---:|---:|---:|
| 18 h 00 | 280 | 1 390 | 57 | 3 732 |
| 19 h 01 | 233 | 2 247 | 57 | 2 875 |

La hausse nette de 857 se décompose exactement. **881** points déjà déclarés en service reviennent sous le seuil de 24 h, un autre apparaît et 25 franchissent le seuil en sens inverse. Six passent de hors service à en service et six dans l'autre sens. L'augmentation ne démontre donc pas une vague de réparations. À la seconde lecture, 217 des 233 messages de moins d'une heure indiquent un service, 13 une indisponibilité et 3 un état inconnu. Cette fraction très sélectionnée ne représente pas le parc.

Sur les 51 points déclarés hors service aux deux lectures, **huit** ont à chaque fois un message de moins d'une heure et des prises signalées hors service. Tous relèvent de FRS14. Les fenêtres de fraîcheur sont ici disjointes. La concordance des champs d'un même flux ne prouve ni une panne matérielle ni une interruption continue. Une intervention horodatée ou un essai de charge serait nécessaire.

[Persistance](persistance24.csv) · [Détail des six réseaux](reseaux24.csv). Les bornes de 43,39 % à 98,90 % à la seconde coupe supposent les déclarations de moins de 24 h exactes et affectent les inconnus aux deux extrêmes. Ce ne sont pas des intervalles statistiques. Une erreur ou un espacement supérieur à 90 minutes interrompt la série. La colonne sur six coupes reste vide. La campagne de 30 jours est en cours.
