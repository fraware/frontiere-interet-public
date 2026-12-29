# À quel prix reprendre une activité et comment apprécier la dépendance ?

28 décembre 2026 · [Comparer deux acheteurs et simuler une reprise](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/comparaison18.html)

## Arbitrer à service constant

À 110 000 € par an de dépenses externes réellement évitables, la décision s’inverse selon le coût de transition. L’exemple prend un poste de catégorie A du programme 134 à 73 296 € par an, 20 000 € de maintien hors personnel, cinq ans et 3 % d’actualisation. Seul le coût du poste provient des [références budgétaires](couts16.csv), hors CAS Pensions et prestations sociales. Il faut compléter ces charges avant toute décision réelle. Les autres paramètres sont des hypothèses.

| Transition immédiate | Seuil annuel externe | Gain actualisé de la reprise |
| ---: | ---: | ---: |
| 50 000 € | 104 213,73 € | +26 499,43 € |
| 150 000 € | 126 049,19 € | −73 500,57 € |

Le plafond de transition compatible avec l’équilibre est donc 76 499,43 €. Pour retrouver le seuil, diviser la transition par la somme des facteurs annuels d’actualisation de 1 à N, puis ajouter personnel et maintien annuels. Le calcul suppose des flux constants en fin d’année et une valeur résiduelle nulle. Inclure la double exploitation, le délai de recrutement, l’outillage et les coûts de sortie. [324 scénarios](seuils18.csv) couvrent douze références. Le [comparateur](comparaison18.html) distingue dates publiées, échéances indicatives et titulaires nommés. Le filtre porte sur les avis, une même procédure peut en avoir plusieurs.

## Du prix au paiement

Le tableau 3, page 32 du [rapport de la Cour des comptes](https://www.ccomptes.fr/system/files/2023-07/20230710-Recours-par-Etat-aux-prestations-intellectuelles-cabinets-conseil_0.pdf#page=32), restitue des crédits de paiement de l’État issus de Chorus en 2021 pour les prestations intellectuelles. Les [quinze lignes](paiements18.csv) totalisent 465 297 724,15 €, dont 403 757 407,53 € sous quatorze libellés nominatifs et 61 540 316,62 € regroupés. Ne pas ventiler ce dernier montant entre prestataires finaux. La sélection des principaux fournisseurs interdit une estimation de la concentration de la dépense totale. Les données ne permettent aucune imputation aux trois [marchés locaux encore ouverts](ETUDE_17.md).

## Vingt comparaisons de volumes

Les [vingt paires](paires18.csv) associent quarante collèges publics en gestion directe avec production sur place. Le [registre national](https://www.data.gouv.fr/datasets/registre-national-des-cantines) est recoupé avec la campagne 2024 sur identifiant, SIRET, département, gestion, production, modèle et secteur. Seules les déclarations de site sont admises. Les volumes viennent du registre courant. La campagne établit la présence du site en 2024 sans dater le volume. Les [empreintes](sources18.csv) identifient les extractions. Le registre est mutable.

Filtre de cohérence de 120 à 200 jours équivalents, SIREN distincts, écart relatif au plus petit volume limité à 5 % par jour et 2 % par an. Priorité au plus faible écart annuel puis à la différence journalière absolue, une paire par département. Cinq égalités annuelles, écart maximal de 0,1531 %. Des nombres arrondis ou extrapolés restent possibles. Ne comparer les prix qu’après vérification des menus, portions, journées d’ouverture, personnels et charges incluses. Aucun prix unitaire payé n’est déduit de ces volumes.

## Distinguer une relance d’un changement de prestataire

Les [51 signaux](evenements18.csv) couvrent dix mentions de relance, onze extensions d’objet, quatorze mentions de renouvellement à interpréter et seize autres retours fonctionnels. Une extension de locaux ne démontre aucun avenant. Le libellé de [612T](etats13.csv) mentionne expressément une première reconduction. La mise à jour d’août ne constitue pas un second contrat.

Les [17 successions](liaisons18.csv) sont reliées aux [résultats européens](attributions15.csv) par identifiant de procédure distinct de chaque côté. Quatorze manquent de preuve bilatérale. Trois cas méritent une lecture particulière.

- À Dreux, [clôture sans attribution](https://www.boamp.fr/pages/avis/?q=idweb:25-115516) le 18 octobre 2025, [nouvelle consultation](https://www.boamp.fr/pages/avis/?q=idweb:25-115799) le 19 puis [attribution](https://www.boamp.fr/pages/avis/?q=idweb:26-21146) le 4 mars 2026, date de publication. Relance probable. Aucun titulaire sortant déduit.
- Les travaux souterrains du SDEC passent de lots territoriaux à un résultat dont le périmètre reste à réconcilier.
- Sur les [deux fonctions de recharge comparables](continuite16.csv), SGA Industries figure dans les deux vagues. La perte de cotitulaires décrit une réduction des alternatives contractuelles. Aucun remplacement opérationnel intégral démontré.

### Identités juridiques

Les [281 mentions](identites18.csv) correspondent à 153 libellés interrogés dans l’annuaire public. Pour chaque mention, le rapprochement exige un nom normalisé ou sigle, un code postal, un établissement temporellement compatible à la publication, des clés arithmétiquement valides, une unité locale unique dans les résultats et une adresse unique dans le formulaire. Les réponses tronquées et conflits avec un autre SIREN du corpus bloquent la proposition. Dans 49 cas la voie concorde aussi et dans 12 autres le SIREN apparaît dans une autre mention de même nom. Ces 61 propositions couvrent 39 SIREN distincts. La seconde règle réutilise le corpus. Un même nom peut cacher plusieurs titulaires. Les 220 autres mentions comprennent 79 pistes postales, 54 noms seuls ou ambigus et 87 sans concordance selon ces règles. Aucune proposition n’écrase le registre déclaré. L’API ne restitue pas nécessairement tous les établissements historiques.

## Peut-on anticiper une remise en concurrence ?

[Sept exercices BOAMP](prediction18.csv) d’octobre 2019 à septembre 2026, cinq évaluations consécutives. Les archives journalières sont contrôlées par empreinte. Unité retenue par année et secteur lexical, un libellé d’acheteur normalisé avec au moins un avis initial et date limite non antérieure à sa parution. Les titres normalisés identiques ne comptent qu’une fois. Un même avis peut relever de plusieurs secteurs. La cible exige une nouvelle publication du même acheteur et secteur au cours de l’exercice suivant avec au moins quatre termes communs et un indice de Jaccard ≥ 0,60. Ce protocole diffère de la série instruite du cycle 17.

Chaque prévision exploite les transitions déjà achevées à la coupure. Lissage par ajout d’un succès et d’un échec. Sur 592 observations dont dix retours, [erreur quadratique moyenne de Brier](scores18.csv), plus faible quand la prévision est meilleure, pondérée par observation.

| Méthode | Brier |
| --- | ---: |
| Toujours zéro | 0,01689 |
| Taux global antérieur | 0,01724 |
| Un ou plusieurs titres | 0,01790 |
| Taux par secteur | 0,02006 |

Le modèle nul manque tous les retours. Son avantage moyen souligne la rareté des événements. Les effectifs, la dépendance entre exercices et les changements de libellés ne justifient aucune promesse prédictive. Les règles lexicales ont été élaborées rétrospectivement. Réserver les alertes à une vérification humaine.

## Continuité technique et substitution

La [cohorte entière](cohorte18.csv) reprend les cinquante premières entrées en construction de 2022 à 2024 dans l’ordre du catalogue utilisé par [la sélection initiale](../scripts/echantillons.py). Aucune condition de survie ou d’activité ultérieure. Le catalogue lui-même peut omettre des services disparus. Une fenêtre de 90 jours précède chaque anniversaire mensuel indiqué. Les liens actuels aux dépôts introduisent un biais de disponibilité et peuvent viser une composante partagée.

| Mois | Révision trouvée | Fenêtre vide | Requête indisponible | Dépôt indéterminé |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 12 | 4 | 7 | 27 |
| 6 | 16 | 0 | 7 | 27 |
| 12 | 15 | 1 | 7 | 27 |
| 24 | 11 | 1 | 11 | 27 |

À 24 mois, la proportion de services avec révision du dépôt associé est comprise entre 22 % et 98 % sous imputation extrême des inconnues. Une révision ne prouve ni disponibilité en production ni autonomie d’une équipe.

Le [retrait simulé](retrait18.csv) répartit un poids identique entre lots, puis entre titulaires de chaque lot. Sur le périmètre strict du SDEC, la somme des carrés des parts passe de 2/9 à 1. Après retrait de SGA Industries, deux fonctions sur deux ont une autre entreprise désignée en 2024 et aucune en 2026. Le périmètre élargi donne trois sur trois puis zéro sur trois. La concentration et la redondance sont calculées sur les mêmes listes. Ce lien mécanique ne mesure aucun effet causal. Aucun essai documenté de reprise à 90 jours sur ces lots, donc bornes de 0 à 100 %. Aucun identifiant commun établi entre ces lots et les historiques de code. La relation à trois variables reste non identifiable.

## Reproduction

Depuis la racine, Python 3.12, curl et pdftotext. Les appels distants dépendent des quotas et des versions publiées. Conserver les caches et comparer les empreintes avant de remplacer les données. Les fichiers de résultats sont régénérés sur place.

```sh
python -m scripts.mesures18 /tmp/f18
python -m scripts.identites18 /tmp/f18 /tmp/bo18
python -m scripts.liaisons18
python -m scripts.trajectoires18
python -m scripts.prediction18
python -m scripts.cohorte18 /tmp/f18
python -m pytest -q tests/test_cycle18.py
```

Pour le site, exécuter `python -m scripts.edition18 dist` après l’édition 17 sur le répertoire contenant v4.

## Essais de reconstruction

Les [quatorze composants npm](compilations18.csv) sont ceux dont le manifeste et le verrou avaient été contrôlés. Les quatorze installations ont abouti après reprise. Sur onze commandes de construction, dix ont réussi, dont deux documentations (Albert et Eval AP) et le client mobile d’AMI. Trois composants sans commande de construction retenue sont laissés vides. Les essais portent sur le composant indiqué, sans validation du service complet.

| Composant | Essais | Limite |
| --- | --- | --- |
| MonProjetSup | 32 réussis | Interface uniquement, mode de test et adresses fictives |
| Réglementation nitrates | 205 réussis | Suite JavaScript |
| Suite territoriale | 342 réussis | La construction échoue sur la page partenaires car DATABASE_URL est absente |
| Estime | Bloqués | Chrome absent pour Karma, compilation réussie |
| Agréments | Bloqués | Port de test Pajemploi manquant, même après passage à Node 26.12.1 |

Pour reproduire, utiliser une machine jetable sans données privées ni accès aux services internes. Les projets exécutent leur propre code. Le répertoire temporaire seul ne l’isole pas. Linux, Node 24.24.0, npm 11.21.3, variable NODE26_BIN pointant vers le répertoire du binaire Node 26.12.1 pour Agréments. Lancer `python -m scripts.compiler18 /tmp/f18-build`. Installation avec scripts automatiques désactivés, deux projets simultanés et limite de 300 secondes par commande. Les journaux sont conservés dans le cache de travail. Un zéro indique une commande terminée avec succès, une cellule vide signifie qu’aucune commande de ce type n’a été exécutée. Les avertissements de version et de taille de fichiers restent à traiter avant tout déploiement.
