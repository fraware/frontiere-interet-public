# Cycle 26 • Quand une information change-t-elle la décision ?

31 décembre 2026 à Bruxelles · [Comparer des études](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage26.html) · [Sources et reproduction](REPRODUIRE_26.md)

Pour une collectivité, vérifier la transmission avant de dépêcher un technicien. Pour une entreprise, examiner les lieux précis avant de préparer une offre. Pour un décideur, comparer la valeur commune de plusieurs études avec la possibilité de ne rien commander.

## P2.13 • Que sait-on de la disponibilité des bornes ?

[Ancienneté par point](ages26.csv) · [Synthèse](fraicheur26.csv) · [Série horaire](reseaux26.csv) · [Intervalles](intervalles26.csv) · [Ruptures](ruptures26.csv)

Entre le 30 décembre à 22 h 53 et 23 h 16 UTC, 36 horodatages ont avancé, 4 980 sont restés identiques et 163 points étaient absents des deux lectures. Aucun recul parmi les 5 016 points comparables. Sur les 36 mises à jour, chaque préfixe FRBFC, FRS14 et FRS49 en compte douze. Ces préfixes regroupent les identifiants techniques, sans présumer l'identité de l'exploitant.

| Âge du dernier message à 23 h 16 UTC | Nombre parmi les 5 016 points datés |
|---|---:|
| Moins d’une heure | 77 |
| Au moins 6 heures | 4 462 |
| Au moins 12 heures | 3 970 |
| Au moins 24 heures | 3 029 |
| Au moins 72 heures | 1 894 |

Les quatre dernières lignes sont cumulatives. L'absence de mise à jour en 23 minutes reste compatible avec un rythme de publication lent.

La série horaire distincte comprend quatre lectures sur six créneaux commencés. À 23 h 05, 7 des 77 points récents se déclarent hors service, tous dans FRS14. Le dénominateur dépend de la remontée des données. Une extrapolation au parc de 5 179 points serait trompeuse.

- De 18 h 00 à 19 h 01, huit points de FRS14 déclarent deux fois un état hors service de moins d'une heure. Les prises renseignées concordent. Les 3 642 secondes écoulées impliquent deux horodatages distincts.
- De 22 h 38 à 23 h 05, six points répondent au même critère. En 1 669 secondes, le même message peut satisfaire les deux lectures.
- Les heures de 20 h et 21 h manquent. Aucune persistance sur 6, 12, 24 ou 72 heures n'est mesurable. Deux messages distincts ne garantissent ni une défaillance continue entre les lectures ni une confirmation indépendante sur place.

Le [suivi horaire](https://github.com/fraware/frontiere-interet-public/tree/observatoire/irve-30j-20261230) est réactivé. Les heures perdues resteront visibles. Pour établir une panne physique, rapprocher les identifiants d'une intervention ou d'un contrôle de charge daté.

## P1.1.39 • Distinguer une fonction récurrente d'un chantier différent

Sur 3 653 consultations de départ, le [filtre](PROTOCOLE_26.md) retient [318 paires](candidats26.csv) entre 270 et 1 643 jours. Les [468 avis distincts](avis26.csv) ont été relus par identifiant, acheteur et objet normalisés. Les dates ont été recoupées pour les retours et les intervalles recalculés. L'archive quotidienne et le catalogue ont le même producteur.

Parmi ces paires, 86 ont un titre normalisé identique et 232 ont changé de titre. Ces dernières relient 143 origines à 181 avis ultérieurs. Plusieurs liens par avis sont possibles. Le comptage par paire surestime le nombre de nouveaux marchés.

| [Lecture des titres modifiés](lecture26.csv) | Fonction plausible | Périmètre incertain | Sites distincts |
|---|---:|---:|---:|
| Score ≥ 0,85 | 12 | 7 | 1 |
| Score de 0,65 inclus à 0,75 exclu | 0 | 0 | 10 |

Tirage déterministe par empreinte, une origine par strate au plus pour chaque identifiant. Lecture interne des 60 avis, sans aveugle ni cotation professionnelle indépendante. Ces effectifs ne donnent ni rappel ni précision juridique. À Feucherolles, le score de 0,888889 associe la [Grande Rue](https://www.boamp.fr/pages/avis/?q=idweb:21-75332) et la [rue de l'Étang](https://www.boamp.fr/pages/avis/?q=idweb:23-73556). Exiger la concordance du site et du lot avant de conclure à une continuité.

## P1.1.40 • Une prévision qui accepte d'avoir tort

Le [registre de 113 unités légales](registre26.csv) et son [protocole](PROTOCOLE_26.md) ont été [figés avant observation](https://github.com/fraware/frontiere-interet-public/commit/1480d5ddc787d1774edc1fee5b2953ff8e3c015d). L'événement recherché est la publication d'un avis fonctionnellement proche. Aucune attribution, reconduction ou date de démarrage n'en découle.

Sur les [689 cas historiques](base26.csv), les groupes simple et multiple comptent 11 événements sur 485 et 2 sur 204. Après lissage, les probabilités appliquées aux 67 et 46 acheteurs respectifs sont de 2,464 % et 1,456 %. La somme des probabilités donne 2,32 événements attendus. La référence constante vaut 2,026 %. Le très faible nombre d'événements limite les conclusions possibles.

**Le découpage en groupes dégrade le résultat historique.** Le [contrôle chronologique complémentaire](chronologie26.csv) exclut le même nom d'acheteur normalisé de l'apprentissage et n'utilise que les fenêtres closes depuis plus de 30 jours à l'ouverture de chaque cas. L'avis d'origine doit déjà être paru et son groupe disposer d'un historique. Le dictionnaire a été conçu en connaissant le corpus. Il s'agit d'une analyse exploratoire, distincte du test futur.

| Minimum de cas antérieurs du groupe | Cas notés | Événements | Brier par groupe | Brier constant recalculé |
|---|---:|---:|---:|---:|
| 1 | 638 | 11 | 0,018705 | 0,017552 |
| 20 | 590 | 11 | 0,018866 | 0,018562 |
| 50 | 515 | 10 | 0,019320 | 0,019185 |
| 100 | 392 | 8 | 0,020025 | 0,020053 |

Une erreur plus faible est préférable. L'inversion au dernier seuil porte sur une population différente. Maintenir la référence globale pour les décisions. Ne pas optimiser le seuil sur ces résultats.

Du 1er janvier au 29 décembre 2027, chaque fenêtre couvre 181 jours. Une seule journée absente suspend sa notation. Bilan final après le 28 janvier 2028 sous réserve de disposer des archives. **Aucun résultat prospectif aujourd'hui.**

## P1.4.14 • Quelles études financer ensemble ?

Le [comparateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage26.html) examine les 32 sous-ensembles de cinq études, dont la décision de ne rien commander. Il recalcule la décision la moins coûteuse pour chaque ensemble de signaux reçus, sur 162 états possibles. Calcul local, impression et export des 32 choix au format CSV.

Dans l'exemple, chaque devis vaut 1 800 €, le coût d'attente 250 €, la fiabilité et la probabilité de livraison à temps 90 % chacune. Le plafond de 4 000 € admet 16 choix.

| Choix | Commandes | Gain net attendu |
|---|---:|---:|
| Aucune étude | 0 € | 0 € |
| Prestation résiduelle seule | 1 800 € | 0,56 € |
| Prix du contrat seul | 1 800 € | −370,54 € |
| Prix et prestation résiduelle | 3 600 € | 996,54 € |
| Les deux et l'équipe de maintien, hors budget | 5 400 € | 1 978,68 € |

La paire procure 4 846,54 € de bénéfice brut, soit 1 116,52 € de plus que la somme des bénéfices bruts isolés. Certains signaux ne changent la décision que lorsqu'ils sont connus ensemble. Le coût d'attente parallèle est le maximum des coûts individuels. Chaque étude reste facturée même en retard. Le plafond concerne les commandes. Une étude livrée indique la classe vraie avec probabilité q et tire sinon une classe selon la distribution initiale. Erreurs et livraisons sont supposées indépendantes entre études. Des erreurs communes, une commande séquentielle ou des délais liés au résultat changeraient la valeur. Les montants sont illustratifs. Le test isolé au tarif commun reste séparé.

## P1.1.38 • Identités juridiques et dates de remise

Les [118 lignes candidates](notifications25.csv) contiennent [131 mentions](titulaires26.csv). L'annuaire confirme 130 mentions pour 90 SIRET distincts, dont 104 mentions actives et 26 fermées au moment de la consultation. Pour SADE, le SIRET 56207750356207 échoue au contrôle. Seuls le nom et le SIREN 562077503 concordent. Les 47 séries du cycle 25 couvrent 56 mentions dont 55 établies au niveau de l'établissement. À Carcassonne, les deux lignes permutent les mêmes SIREN 534936257 et 424637247. Ne pas additionner les montants sans pièces complémentaires. Aucun inventaire physique n'est déduit de ces identités.

Les [224 rectificatifs de 2022](archives25.csv) ont également été relus dans les archives XML. Une formulation explicite et unique au premier jour de correction donne [60 dates remplacées](anterieures26.csv). On compte 58 reports et deux avances de 7 et 21 jours. La médiane signée est de +10 jours. Une date citée après coup reste distincte d'une date documentée au lancement.

## P0.1.25 • Règlement des contrats

Pour les [29 dossiers](finances26.csv), les montants initiaux et additionnels concordent avec les soldes publiés. Les [quatre documents complémentaires](documents26.csv) couvrent les organismes de 17 dossiers. Les douze autres restent sans nouvelle couverture. Seule la référence 700361609 apparaît explicitement, page 7 du relevé ministériel, avec ICO Technologies, le montant initial de 20 144,25 CAD et la date de fin du 27 avril 2024. Le montant final publié atteint 30 144,25 CAD. Les neuf mentions des [annexes d'engagement](engagements25.csv) ont été contrôlées à nouveau. Aucun règlement n'est démontré. Une recherche de texte négative laisse subsister les variantes de référence et les défauts de numérisation.

## P0.3.18 • Restauration collective

Pour les [onze établissements](sensibilite26.csv), tester une réduction de 10 %, 25 % ou 50 % du gaspillage au coût direct moyen de [0,45 € par repas en 2022–2024](https://draaf.bourgogne-franche-comte.agriculture.gouv.fr/cout-du-gaspillage-en-restauration-collective-a3588.html). À 25 %, le seuil de coût annuel de l'action pour atteindre l'équilibre va de 122 738,63 à 124 455,49 € sur l'ensemble, si toute la baisse se traduit en achats évités. Seuls les volumes de Mancy et Quetigny varient. La moyenne sectorielle est une hypothèse non mesurée localement. Les coûts indirects, dépenses de personnel et gains effectifs restent inconnus.

## P0.5.17 • Offres techniques de l'État

Dans les seize partitions vérifiées, [121 références distinctes](offres26.csv) mentionnent explicitement des fonctions techniques SIC selon le filtre publié. Sur 116 déclarées vacantes, 111 ont des dates exploitables et 70 clôturent après la date de vacance. L'écart médian signé est de 43 jours, de −173 à +1 507 jours. Six offres ont une autre référence ultérieure de même intitulé, organisme et localisation normalisés. Plusieurs postes identiques sont possibles. Ces données ne relient pas un corps de concours à une nomination et ne donnent aucun taux d'échec.

## P1.2.14 • Conditions de reprise

[Exécution](https://github.com/fraware/frontiere-interet-public/actions/runs/52859103105) · [Six mesures](machines26.csv) · [Protocole](../.github/workflows/reprises26.yml)

Sur deux machines virtuelles Ubuntu 22.04 et 24.04, les trois applications échouent à l'installation npm hors ligne à cache vide puis réussissent avec cache alimenté, scripts d'installation désactivés pour ce contrôle. Les six reconstructions ordinaires aboutissent. Les quatre essais de connexion à une base absente échouent. Seuls les deux essais Agréments indiquent explicitement un refus de connexion. Estime est hors de ce test. Ni le fonctionnement intégral hors ligne ni le temps de reprise par une équipe nouvelle ne sont démontrés.

## P1.3.14 • Parcours de service

[Quinze lectures](parcours26.csv), cinq par parcours, satisfont les contrôles de contenu. Les empreintes des trois cibles sont stables. Aucun délai de rétablissement n'est calculable. Les prochains [relevés quotidiens](https://github.com/fraware/frontiere-interet-public/tree/observatoire/parcours-30j-20261231) sont programmés pour 30 jours à 9 h à Bruxelles, sans formulaire ni authentification. Une indisponibilité entre deux lectures reste invisible.
