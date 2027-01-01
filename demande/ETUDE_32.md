# Cycle 32 · Quand une preuve suffit-elle pour décider ?

1er janvier 2027 · [Reproduction et sources](REPRODUIRE_32.md) · [Calculateur local](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage32.html#financement32)

Pour préparer une reprise, conserver des versions de remplacement déjà testées hors ligne. Pour piloter les bornes, publier la couverture avec chaque indicateur. Pour suivre un paiement, vérifier la tranche concernée avant de lui attribuer une réception.

## P2.19 · Un décalage visible, une cadence encore inconnue

**Un retard uniforme de 24 heures est incompatible avec les observations. Un envoi groupé quotidien reste possible.** Ces deux hypothèses ont des conséquences différentes. Une publication toutes les 24 heures peut réunir des événements d’âges très différents.

Sur FRS77, FRSIP et FRY03, [888 points déjà présents](delais32.csv) affichaient encore l’ancien horodatage le 31 décembre à 13 h 10 UTC. À la lecture suivante, le 1er janvier à 9 h 28, ils affichaient un horodatage plus récent, mais antérieur à la première lecture. Sur 269 points, ce nouvel horodatage avait moins de 24 heures lors de la seconde lecture. C’est un contre-exemple à une attente systématique d’au moins 24 heures.

Sous hypothèse d’horloges synchronisées et d’affichage monotone, l’apparition dans les relevés se situe entre la dernière lecture ancienne et la première lecture nouvelle. La plus petite borne inférieure calculée avec les fins de lecture est de 3 842 secondes. Ces bornes incluent les effets du cache et l’incertitude sur le moment où chaque fichier a été constitué. Elles ne localisent pas le retard chez l’opérateur. Les 888 lignes partagent le même intervalle de lecture et ne sont pas 888 répétitions indépendantes.

[Sept nouvelles paires](retards32.csv), entre 12 h 22 et 12 h 39 UTC, confirment que les 2 823 points suivis avec FRS95 n’avancent pas. Le message le plus récent reste daté du 31 décembre à 12 h 06 min 32 s. Le témoin FRS49 atteint le 1er janvier à 12 h 36 min 56 s. L’âge d’un état à l’écran ne mesure pas son délai de transmission, surtout quand il n’y a aucun nouvel événement.

Pour tester une cadence précise, fixer avant toute nouvelle lecture une fenêtre horaire à partir d’une période distincte. Sur au moins sept journées complètes, conserver les deux flux et isoler les sauts communs. Deux sauts séparés dans une même journée hors temps de propagation réfuteraient le modèle d’un seul lot visible par jour. Une journée sans saut reste ambiguë sans journal des événements émis.

## P2.20 · Que vaut une disponibilité calculée sur les seuls répondants ?

Dernière lecture nationale à 12 h 39 UTC. Le parc initial compte 5 179 points. Les statuts inconnus, trop anciens, absents ou futurs restent non classés. On suppose que les autres statuts décrivent encore l’état à l’instant de lecture. La variable mesurée est le service déclaré, indépendamment de l’occupation de la prise.

| Âge maximal | Classables | En service parmi eux | Bornes sur le parc |
|---|---:|---:|---:|
| 1 h | 332 | 92,47 % | 5,93 à 99,52 % |
| 6 h | 680 | 94,26 % environ | 12,38 à 99,25 % |
| 24 h | 1 313 | 96,19 % | 24,39 à 99,03 % |
| 48 h | 2 483 | 97,62 % | 46,80 à 98,86 % |

**Le seuil illustratif de 95 % reste indéterminé dans les 36 scénarios.** À une heure, 307 statuts positifs et 25 négatifs laissent 4 847 états inconnus. Les extrêmes sont réalisables en affectant tous les inconnus au même état. Le milieu de l’intervalle, 52,72 %, minimise la plus grande erreur absolue, car tout autre choix éloigne l’une des deux extrémités. L’erreur maximale atteint 46,79 points. Ce milieu ne doit pas servir de valeur prévisionnelle. Sans aucune confiance dans les statuts, la disponibilité physique reste entre 0 et 100 %.

[Calcul par réseau](disponibilite32.csv) · [Estimation et décisions](estimation32.csv). L’analyse de sensibilité impose, par réseau, un écart maximal de 10 ou 25 points entre la proportion positive déclarée parmi les classables et celle des inconnus. Si l’un des deux effectifs est inférieur à dix, aucune restriction. Pour U inconnus, proportion observée p et écart d, prendre les entiers de plafond de U(p−d) à plancher de U(p+d), bornés à [0,U]. Toute valeur entière de cet intervalle se construit en choisissant autant de points positifs. Les extrêmes s’ajoutent sur les réseaux. Enfin, autoriser 0, 10 ou 50 erreurs parmi les déclarations, en corrigeant au plus le nombre disponible dans chaque sens. Ces restrictions ne sont pas estimées. Les bornes sans restriction tolèrent une sélection arbitraire des absences.

## P0.7.6 · Conservation

Les [14 réponses originales](originaux32.csv) sont versionnées avec leur provenance, leur taille et leur empreinte. La restauration hors connexion contrôle chaque fichier avant le calcul. Une seconde copie regroupe les relevés avec les pièces documentaires. Les fenêtres horaires non observées restent vides.

## P1.2.20 et P1.2.21 · Trois applications, deux composants

Dans Agréments, Estime et Suite territoriale, remplacer fast-deep-equal 3.1.3 par 3.1.5, fast-json-stable-stringify 2.1.0 par 2.0.0 ou les deux ensemble permet de reprendre les trois applications, dans les limites des contrôles exécutés. La seconde substitution revient à une version antérieure. Il ne s’agit pas d’une recommandation de mise en production.

| Essai hors réseau | Premier passage | Réplication |
|---|---:|---:|
| Témoins | 3 réussites | 3 réussites |
| Retrait seul de A, B ou des deux | 9 blocages | 9 blocages |
| Substitution après retrait | 9 réussites | 9 réussites |

Les [journaux structurés](observations32/essais.json) vérifient les versions utilisées par AJV, cinq assertions sur chacune de 100 entrées, puis les contrôles propres à l’application. Le [retrait coordonné](observations32/ensemble.json) ajoute une épreuve distincte. Sur un même hôte isolé, les trois fenêtres entre la barrière de départ et le constat d’échec se chevauchent pendant 5,720 secondes. Les trois installations échouent faute de ressource en cache. Cette expérience démontre un obstacle commun à la reconstruction. Elle ne mesure ni une panne de production ni une probabilité de défaillance.

Les trois verrous partagent [33 paquets aux mêmes versions et empreintes](communs32.csv). Tous renvoient à registry.npmjs.org. Les dépôts déclarés se répartissent entre 18 comptes GitHub. Dix relèvent du même compte, les deux composants testés partagent un autre compte. Ces comptes ne renseignent pas la propriété économique. La substitution de versions laisse subsister des dépendances communes.

## P0.1.31 · Un règlement identifié à Paris

Le [registre de Paris](https://opendata.paris.fr/explore/assets/liste-des-marches-de-la-collectivite-parisienne/) et le [tribunal administratif, dossier 2514863](https://opendata.justice-administrative.fr/DTA/2025/08/TA_202508.zip) désignent le même marché de l’école Lacroix, 20222022T04154. Une seule ligne municipale correspond à cette référence. L’établissement de Sogethec est identifié par le SIRET 51765203800020.

- La facture 240102432 du 2 janvier 2024 concerne la tranche optionnelle. Le tribunal rapporte 26 800,60 € facturés et **17 824 € réglés le 27 mai 2024** après actualisation. L’écart ne constitue pas un impayé démontré.
- Le solde de 27 426,94 € accepté le 3 juin 2024 a été réglé le 16 octobre. La réception du 8 février 2023 concerne la tranche ferme. L’avenant du 30 mars 2023 aussi.
- Les deux garanties réglées totalisent 9 339,04 €, un centime sous la demande. Les trois montants détaillés au titre des intérêts et du recouvrement totalisent 1 433,49 € sur un mandat de 1 459,24 €. Les 25,75 € restants demeurent sans ventilation.

[Sept lignes documentées](reglements32.csv). Les dates de mandatement restent distinctes des dates de règlement. Les pièces comptables originales et la réception de la tranche optionnelle restent à obtenir. Ce cas contentieux ne représente pas les délais usuels.

À Cournonterral, le SIRET 38755514700066 et la notification du 4 mars 2024 rattachent **DARVER** au marché 2024TR0101. La graphie du cycle 31 a été corrigée. Les [huit lignes](ventilation32.csv) de l’avenant totalisent 9 762 707,76 € HT. On retrouve les 9 588 727,81 € HT précédents aux mouvements 2 et 5, puis le total révisé au mouvement 7. Le montant national de départ était supérieur de 14 990 €. La coïncidence avec certains actes de sous-traitance ne fonde aucune imputation. Le mouvement 12 change de date entre les éditions 2025 et 2026. Les [14 mouvements](modifications32.csv) et [36 actes de sous-traitance](soustraitance32.csv) ne justifient pas de répartir les dépenses réalisées entre sociétés. Le titre OSSABOIS et le mandat DARVER sont annoncés. Leur exécution reste inconnue.

## P1.1.51 · Bourg-en-Bresse

Le [contrôle de six éditions](controle32.csv) retrouve 25 occurrences de notifications de 2019, dont 21 relatives aux denrées alimentaires et quatre relatives à deux marchés de lotissement répétés. Aucune ne permet d’attribuer la consultation 2018-070. Les marchés de travaux mentionnant le remplacement des lampes sont écartés du [rapprochement](bourg32.csv).

Pour 2026, 82448465300012 désigne bien Sonepar France Distribution. La concordance du titulaire avec le compte rendu du 13 avril renforce le rapprochement. L’avis 2025-062 annonce 12 mois, de 20 000 à 100 000 € HT. La commune indique 40 000 à 200 000 € pour l’accord 25/165. Deux périodes identiques réconcilieraient ces bornes. La déclaration 2026F00033 porte 100 000 € sur 24 mois. Sa date du 25 février diffère du 4 mars communal. Conserver les deux dates et ne pas projeter une reconduction certaine.

## P1.1.52 · Faut-il instruire chaque signal ?

Sur les [638 cas historiques](rares27.csv), seuls 11 retours sont observés. Le coût d’instruction hypothétique vaut 75 € par dossier simple et 150 € par dossier multiple. Le bénéfice brut d’un retour détecté est fixé ici à 5 000 €. Chaque résultat est calculé après décision, sans créditer les cas non instruits.

| Règle | Instructions | Retours détectés | Coût | Net simulé |
|---|---:|---:|---:|---:|
| Aucune | 0 | 0 | 0 € | 0 € |
| Toutes | 638 | 11 | 62 100 € | −7 100 € |
| Fréquence globale lissée | 487 | 9 | 39 450 € | 5 550 € |
| Fréquence par groupe lissée | 486 | 9 | 39 300 € | 5 700 € |
| Sélective | 443 | 8 | 34 950 € | 5 050 € |

Les [106 abstentions](decisions32.csv) contiennent un retour, les 89 exclusions en contiennent deux. La règle sélective économise 4 350 € face au groupe et manque un événement de plus. Son avantage dépend fortement de la valorisation. [Quatre scénarios](seuils32.csv) illustrent ce changement de classement. Ne pas choisir le gain par événement après lecture des résultats.

Chaque modèle utilise (positifs + 1)/(effectif + 2), sur les dossiers déjà clos, hors acheteur courant. Pour tester la fragilité d’une étiquette, déplacer le nombre de positifs de ±1 dans ses limites et prendre l’enveloppe des deux modèles. Instruire au-dessus du coût même dans le cas bas, écarter en dessous même dans le cas haut, sinon s’abstenir sans dépense. Cette enveloppe ne constitue pas un intervalle de confiance. Les coûts sont hypothétiques et l’exercice rétrospectif.

## P1.4.20 · Financer une information, attendre ou renoncer

Le [calculateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage32.html#financement32) évalue une décision à trois dates. Il actualise la probabilité après chaque signal, sous indépendance conditionnelle, et compare chaque action faisable à la valeur de ses suites. Les coûts d’étude sont déduits des crédits et de la trésorerie. La dépense du projet est comprise dans les résultats nets. Les encaissements futurs ne financent pas une dépense antérieure.

Dans l’exemple, étudier aujourd’hui, attendre un encaissement après un signal favorable puis engager, ou renoncer après un signal défavorable, donne une valeur nette attendue de 8 580 €. Les 405 configurations du [contrôle exhaustif](../tests/decisions32.cjs) donnent la même valeur optimale que le calcul récursif. Les paramètres restent illustratifs. Cette section autonome ne reprend pas les flux des autres calculateurs.

## P1.3.20 · Deux lieux d’exécution, une discordance

Le [poste local](observations32/local.json) et la [machine GitHub Actions](observations32/distant.json) ont exécuté séparément les mêmes [trois parcours](postes32.csv). Les deux ont retrouvé l’interlocuteur territorial de l’ANCT et les ressources attendues de data.etat. Pour Oilhi, le premier a lu neuf publications et le second a reçu HTTP 403. Une indisponibilité générale ne découle pas de ce refus. Les cinq empreintes de réseaux de recharge concordent malgré des fichiers globaux différents. Les environnements d’exécution sont distincts. L’indépendance des opérateurs réseau, des hébergeurs sous-jacents et des chemins physiques reste à établir.
