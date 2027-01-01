# Que peut-on reprendre et à quel coût ?

1er janvier 2027 · [Méthode et sources](REPRODUIRE_37.md) · [Calculateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage37.html#apprentissage37) · [Cycle précédent](ETUDE_36.md)

**Pour une direction de service**, tester la capacité de restaurer les outils avant d’accepter un plan de sortie. **Pour un acheteur**, exiger la ventilation des montants par lot avant d’estimer une dépense. **Pour un repreneur**, chiffrer séparément l’adaptation des interfaces et la formation. Les résultats ci-dessous précisent dans quels cas ces décisions sont étayées.

## P2.29 · Retrouver un site parisien

Le fichier de 2019 contient 270 points, 89 identifiants de station et 92 combinaisons d’identifiant, adresse et coordonnées. P26 désigne à la fois le 11 rue de Médicis et le 20 rue de Sèvres. P69 et P77 comportent chacun deux numéros de voirie. On écarte les trois identifiants ambigus.

| Source historique | Sites candidats dans l’extrait actuel | Dont distance de 25 m au plus |
|---|---:|---:|
| 62 zones de supervision de 2017 | 23 | 21 |
| Fichier de 2019 | 43 | 42 |
| Correspondance concordante des deux sources | 20 | |

Le filtre demande une adresse normalisée identique et unique, avec un seul site dans les 50 m, qui doit être celui de l’adresse. Pour 2019 il demande aussi trois points groupés. L’extrait actuel fournit 1 976 points identifiés sur 1 979 lignes, répartis entre 395 stations renseignées. Les distances expriment l’écart entre coordonnées déclarées. Une adresse et des coordonnées peuvent provenir du même système.

Au 2 rue Chardon-Lagache, la zone 18 de 2017 est à 0,11 m des coordonnées de FR*V75*P9016*09. Depuis les coordonnées de P86 en 2019, même la station actuelle la plus proche est à 288 m. Le fichier actuel indique une mise en service le 15 mars 2021. Toute attribution des mesures de 2017 à un appareil actuel resterait injustifiée. Il manque un inventaire de dépose et de pose avec numéros de série. [Zones](zones37.csv) · [Filiations candidates, y compris les adresses de 2016](sites37.csv)

## P2.30 · Quel temps minimal de service l’énergie implique-t-elle ?

Du 1er avril au 31 mai 2017, 6 808 sessions de supervision concernent 107 points observés au moins une fois. Les 6 963 profils comprennent 155 identifiants sans session correspondante. Sur 43 couples partageant point, prise de supervision et intervalle, six présentent deux valeurs finales différentes. Les 86 lignes sont écartées. À Chardon-Lagache le 28 mai à 18 h 35 min 49 s UTC, les profils donnent 0 et 5 558 Wh en 95 secondes. Les transactions distinguent les prises 12 et 16 alors que la supervision indique la même prise. Impossible de choisir une valeur fiable.

La quantité recherchée est la fraction des 107 × 61 journées-point durant laquelle l’appareil était capable de délivrer de l’énergie. Elle inclut le temps passé en charge. La disponibilité pour un nouvel usager est une question différente.

| Hypothèse sur les sessions retenues | Contributions | Minimum conditionnel |
|---|---:|---:|
| Plafond de 3 ou 22 kW selon la position | 5 303 | 2,7273 % |
| Plafond uniforme de 22 kW | 5 303 | 1,3158 % |
| 22 kW, hors premier index et incréments incohérents | 3 441 | 0,8066 % |
| Même règle et jusqu’à 100 sessions erronées | 3 441 avant retrait | 0,7256 % |
| Plafonds par position, inscription en 300 s au plus | 1 635 | 0,8852 % |

Le plafond de 3 kW vient de la notice du producteur. Une autre [pièce municipale](https://a06-v7.apps.paris.fr/a06/jsp/site/plugins/odjcp/DoDownload.jsp?id_entite=52694&id_type_entite=6) mentionne 3,7 kW. Utiliser la sensibilité à 22 kW en l’absence de certitude. La date de création informatique ne donne pas l’heure de publication publique. Le scénario de 300 secondes filtre les délais d’enregistrement.

**La borne supérieure reste 100 %.** Sans contrainte sur les erreurs physiques, le minimum tombe à zéro. Aucun silence ne vaut panne. Aucun taux de disponibilité actuel ne se déduit de cette série. [60 scénarios](service37.csv) · [Exclusions séquentielles](exclusions37.csv)

## P1.2.30 et P1.2.31 · Restaurer les outils puis changer de pilote

Deux machines Linux natives ont reconstruit les trois applications sans accès au registre pendant la reprise. La restauration commune des outils a pris 5,591 s sur ARM64 et 6,456 s sur x64. Les durées ci-dessous commencent après cette étape.

| Application et variante | ARM64 | x64 |
|---|---:|---:|
| Agréments, origine | 8,61 s | 8,74 s |
| Agréments, Postgres.js | 8,62 s | 8,34 s |
| Estime | 59,22 s | 60,73 s |
| Suite territoriale | 42,99 s | 46,10 s |

Le témoin sans adaptation du transport a échoué sur les deux architectures après 62 commandes SQL enregistrées. La correction précharge la classe native de connexion avant le simulateur HTTP de la suite. Les contrôles applicatifs sont inchangés. Après suppression de pg 8.23.1, l’adaptateur Knex et Postgres.js 3.4.7 ont enregistré 170 commandes réussies sur chaque machine, dont 56 SELECT et 49 INSERT. Le compteur englobe migrations et tests. La reproduction locale donne 44 tests réussis.

Les deux projets ont des mainteneurs et dépôts distincts. Ils partagent encore la chaîne npm, Node, Knex, PostgreSQL et le système hôte. Le résultat démontre la substitution du pilote pour les parcours testés. Il ne couvre ni les performances en charge, ni TLS, ni l’ensemble des interfaces de pg. Une seule durée par condition interdit un classement de vitesse. Le stock est préparé en ligne. Linux, Python, les bibliothèques système et les utilitaires restent nécessaires. [Journaux](reprises37.csv) · [Échec conservé](https://github.com/fraware/frontiere-interet-public/actions/runs/53189529070) · [Reprise réussie](https://github.com/fraware/frontiere-interet-public/actions/runs/53190096650)

## P1.4.25 · Former maintenant ou attendre ?

Dans le [cas fictif à quatre périodes](arbitrage37.html#apprentissage37), acheter immédiatement quatre jours de capacité coûte 2 800 €. Sur les 3 500 € disponibles, conserver 700 € permet de regagner un jour après une période inactive. En cas de sollicitation, l’apprentissage dispense de cette dépense en deuxième période. Le coût total moyen passe de 9 000 € sans formation à 3 695,20 €, soit 5 304,80 € d’écart dans le modèle.

Le calculateur choisit avant chaque demande, puis réévalue le stock et le budget. La règle est optimale pour des tirages indépendants à probabilité constante, un gain fixe après usage, une dépréciation fixe après inactivité et une formation immédiatement productive. Aucune valeur résiduelle en fin d’horizon. L’apprentissage et l’usure doivent être estimés localement avant toute décision réelle.

## P0.1.39 · Châteaudun

Les [13 déclarations des 11 lots](chateaudun37.csv) retrouvent toutes les valeurs de l’avis européen, avec une date uniforme de conclusion le 24 février 2020. Pour le lot 3, les deux notifications du 12 juin indiquent 620 740 €. Seule la ligne 451197 mentionne VRD 78 aux côtés de Guintoli. Les requêtes rapportées par le tribunal décrivent le groupement et un contrat signé le 29 mai à 560 395,40 € HT. L’écart de 60 344,60 € reste inexpliqué. Conclusion, signature et notification sont des événements distincts.

Le [procès-verbal du 17 décembre 2020](https://www.chateaudunpourtous.fr/wp-content/uploads/PROCES-VERBAL-17-12-2020.pdf) rapporte l’annulation de la délibération 2020-072 et l’autorisation de résilier les marchés. Cette copie hébergée hors du site municipal ne livre ni l’acte d’engagement signé ni le décompte de résiliation. Ne pas imputer un paiement à partir de ces seules pièces.

## P0.1.40 · Touraine

Le [protocole relatif au lot 1, p. 3 à 5](https://smt-touraine.fr/fileadmin/dossiers_documentaires/comites_syndicaux_2025_03_06/comite_syndical_06.03.2025_06_01_protocole_d_accord-marche_22003t01.pdf) donne 542 567,12 € HT, puis 569 468,26 € avec l’avenant 1. La modification nationale de la ligne 654380 affiche 2 102 857,79 €. Or 542 567,12 + 244 497,42 + 1 315 793,25 redonne exactement ce montant. L’autre déclaration du lot 2, à 269 369,93 €, produit un écart de 24 872,51 €. L’hypothèse d’un total de procédure reporté sur le lot 1 mérite vérification. Exclure ce chiffre de toute addition par lot.

Le décompte du 30 juin 2023 précède les factures de novembre. Les deux parts du règlement envisagé hors marché totalisent 22 126,74 € HT. Les ordres 4 et 6 totalisent 18 976,86 €, soit 3 149,88 € de moins. L’origine de cet écart et le versement ne sont pas établis. Le lot 3 conserve sa propre série de cinq modifications et son solde distinct. [Versions nationales](touraine37.csv) · [Contrôles en centimes](ecarts37.csv)

## P1.1.61 et P1.1.62 · Dépendance et charge d’instruction

Sur six éditions nationales, 4 116 références de 2019 à 2025 répondent aux filtres électriques et d’identité, pour 1 125 acheteurs. Les 649 acheteurs ayant au moins deux références en représentent 3 640. Regrouper rétrospectivement deux lignées candidates modifie la concentration de 12 acheteurs. Chez 210701868, elle passe de 3 580 à 6 543 points sur 10 000 pour neuf références. Ce calcul compte les références et ne mesure ni les dépenses ni la concurrence au jour de l’achat. [Résultats](concentration37.csv)

Le [témoignage régional au Sénat](https://www.senat.fr/rap/r24-830-2/r24-830-2.html) permet de retrouver 160 équivalents temps plein en additionnant 60 postes et 25 % de 400 agents. La [fiche TNCP, p. 4](https://www.modernisation.gouv.fr/files/2021-06/15_tncp.pdf) valorise la saisie à dix minutes par marché. Son hypothèse de 150 000 marchés donne 17,86 équivalents à 1 400 heures. Ni l’un ni l’autre ne chronomètre une alerte.

Les données nationales comportent 152 dates de publication antérieures à la notification. Après leur exclusion, le délai médian déclaré est de 23 jours pour les notifications de 2025. Ce délai calendaire ne mesure pas le travail actif. **Aucune durée directement observée d’instruction d’une alerte n’est retenue.** [Délais](delais37.csv)

## P1.3.25 · Vérifier une interruption

Huit vagues espacées de deux minutes sur trois postes donnent 72 contrôles. Les deux postes AS8075 reçoivent 16 refus HTTP 403 sur OILHI tandis que le poste AS13335 retrouve neuf publications à chacun des huit passages. Les 48 autres contrôles réussissent. Le même contraste existait aux trois vagues du cycle 36. Deux réseaux de sortie ne garantissent pas des chemins indépendants de bout en bout. Ni la cause du refus, ni une interruption générale, ni un délai de rétablissement ne sont établis. [Mesures](sondes37.csv) · [Vagues](vagues37.csv) · [Exécution](https://github.com/fraware/frontiere-interet-public/actions/runs/53189346055)
