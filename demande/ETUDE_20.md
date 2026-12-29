# Que coûte une reprise si le recrutement échoue ?

28 décembre 2026 · [Ouvrir la note d’arbitrage](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/comparaison20.html)

## Arbitrer à service constant · P0.5.11 et P1.4.8

Pour 110 000 € par an réellement évitables, le scénario proposé conduit à conserver la prestation. Sur cinq ans à 3 %, l’internalisation coûte en espérance 16 646,67 € de plus. Le résultat change de signe au-dessus de 115 402,59 € par an. Sept des 27 variantes ont un gain positif. Cette grille de sensibilité ne donne aucune fréquence empirique.

Seul le poste de 73 296 € est prérempli d’après le [programme 134, catégorie A, p. 53](https://www.budget.gouv.fr/documentation/file-download/32488#page=53), hors CAS Pensions et prestations sociales. Pour une décision réelle, ajouter les charges manquantes, isoler les dépenses externes résiliables et vérifier que la qualité de service serait maintenue. Les montants ne sont déduits d’aucun des marchés affichés.

- Succès. Après six mois, l’équipe coûte 93 296 € par an, maintien compris. Les trois premiers mois en parallèle représentent 22 644,66 € actualisés de dépenses internes supplémentaires. Le prestataire figure déjà dans la référence. Les économies externes débutent au dixième mois. Après 50 000 € de transition et 5 000 € de recrutement, la perte atteint 13 308,34 €.
- Échec. Le prestataire demeure et la dépense supplémentaire vaut 5 000 € plus la moitié de la transition, soit 30 000 €. Le risque illustratif de 20 % pondère cette branche. Aucune seconde tentative n’est modélisée.
- Le [calcul](decision20.js) applique le prorata mensuel et l’actualisation en fin d’année. Le prix seuil annule le gain espéré. Si le recrutement échoue certainement ou si la reprise dépasse l’horizon, le prix externe ne modifie plus l’écart. Une vérification mensuelle distincte couvre 432 configurations.

## Ce que l’on sait avoir payé · P0.1.19

[Assemblée de Corse, annexe p. 163](https://www.isula.corsica/assemblea/file/224267/#page=163) · [61 paiements](paiements20.csv)

Le marché 14EIROO 001 de la Collectivité territoriale de Corse porte sur le génie civil du carrefour de Furiani, lot 1. Le relevé rattache mandat, bénéficiaire et paiement au même marché. Les paiements TTC atteignent 1 530 034,36 € en 2015, 4 456 212,10 € en 2016 et 843 844,34 € en 2017. Le total de 6 830 090,80 € rejoint celui du rapport. Le montant contractuel révisé de 7 298 707,13 € porte sur plusieurs exercices.

Le mandat 16549 de 23 311,20 € rejeté est exclu. L’avance de 123 377,81 € à Pompéani, reversée à Raffalli, figure une fois dans les décaissements. Les deux bénéficiaires cumulent 5 041 403,01 €, les autres 1 788 687,79 €. Les 28 056 € de factures et 6 986,32 € de solde corrigé ne figurent pas parmi les paiements établis. Le marché a été annulé. Ce cas historique distinct des dossiers du Var, de la Sarthe et de Paris ne prouve ni la réception définitive ni le règlement final.

## Coût d’un repas · P0.3.12

[Chambre régionale des comptes, annexe 6, p. 122](https://www.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf#page=122) · [Onze établissements en 2024](repas20.csv)

Les 2 955 233,59 € TTC d’achats proviennent du tableau issu des comptes financiers et tableaux de bord. Pour cinq établissements, la division par les repas publiés diffère de la moyenne affichée, de un à quatre centimes après arrondi. À Autun, 192 835,12 € pour 68 082 repas donnent 2,83 € contre 2,79 €. Une différence de périmètre reste possible. L’annexe est prioritaire pour ce recalcul. Le tableau 8 et les fiches diffèrent parfois, notamment à Mancy (68 694 contre 53 465 repas) et à Quetigny (60 511 contre 60 479).

Dix coûts unitaires estimés permettent de calculer des totaux implicites. À Poligny, 65 000 repas à 8,90 € impliquent 578 500 €, dont 440 657,61 € hors achats alimentaires par différence. Ce résidu ne ventile ni personnel, ni énergie, ni patrimoine. Imphy reste sans estimation. Ce nouvel échantillon ne clôt aucune des [vingt paires initiales](recherche19.csv). Les comptes originaux détaillés de chaque établissement restent nécessaires pour vérifier le coût complet.

## Identités · P1.1.20

[Registre des 281 mentions](recoupement20.csv) · [Contrôles par SIREN](controle20.csv) · [Sources mensuelles](decp.json)

Les 112 propositions représentent 56 SIREN. Les dénominations normalisées concordent avec l’Annuaire des entreprises pour 112 mentions, dont 65 avec voie et code postal concordants dans la réponse. Cette seconde requête exploite le même registre. Une adresse actuelle ne prouve pas l’identité du signataire à la date d’attribution.

Le rapprochement impose un acheteur au SIREN univoque, une référence alphanumérique identique et au plus 45 jours d’écart entre conclusion et notification. Les positions commencent à 1 dans les fichiers mensuels de janvier à octobre 2025 et janvier à août 2026. Sept autres fichiers sur 25 étaient indisponibles. Le mois de publication des données peut être éloigné de la notification.

Parmi les 169 mentions ouvertes, 102 restent sans identifiant acheteur exploitable par cette règle. Sur les 67 autres, 64 restent sans rapprochement, une attribution IVECO renvoie à trois identités et deux libellés TOTAL MARKETING FRANCE conduisent au [SIREN 531680445](https://annuaire-entreprises.data.gouv.fr/entreprise/531680445). La dénomination actuelle diffère. Ces pistes restent distinctes des 112 propositions et aucune n’est promue automatiquement.

## Deux calendriers pour un même réseau · P1.1.21, P1.1.22 et P2.7

[Dix avis et empreintes](sources20.csv) · [Échéances](echeances20.csv) · [Points de charge](points20.csv)

Dans le Calvados, le rapprochement utilise SDEC Énergie, la zone FRD11 et la fonction. Chaque couple consultation et résultat partage une référence ou un identifiant de procédure.

- Exploitation. 21-54729 et 21-105489 prévoient douze mois à partir du 1er janvier 2022 et trois options annuelles. La consultation 25-33472 paraît le 26 mars 2025, 281 jours avant la fin maximale exclusive. Le résultat 25-74247 nomme Load Stations et Resonance. La conclusion au 1er juillet 2025 invite à vérifier une éventuelle période de chevauchement.
- Fourniture. En 2023, 23-67128 et 23-105785 distinguent SGA Industries pour le 7 kVA alternatif et DBT CEV pour le 20 à 30 kVA continu. Seul le premier rapprochement est proche du lot 1 de 2024. Le second change de périmètre avec l’ajout de 22 kVA alternatif. Les lots 1 et 3 de 24-13165 et 24-62652 correspondent aux lots 1 et 2 de 25-124204 et 26-19514. La publication du 9 novembre 2025 précède de 53 jours la fin maximale exclusive.
- Une alerte 180 jours avant la borne maximale aurait couvert une remise en concurrence sur deux, contre aucune à la borne initiale. Deux lots correspondent au même événement. Choix rétrospectif des cas et des bornes, sans preuve de levée des options. Ce constat ne valide aucune performance prédictive générale.

L’[inventaire du 22 décembre 2026](https://www.data.gouv.fr/datasets/bornes-de-recharge-pour-vehicules-electriques-mobisdec) rattache 1 122 points à 552 stations et 221 codes communaux, avec Load Stations comme exploitant et 200045938 comme aménageur. Le [syndicat](https://www.sdec-energie.fr/mobilite-durable/) précise le rôle de l’opérateur. Le lien avec le contrat 2025000500 vaut au niveau du réseau. Les puissances en kW ne suffisent pas à identifier un lot en kVA. Aucun bon de livraison par station ni historique horodaté des pannes et remises en service n’est établi. Les champs vides signifient inconnu. Ne pas attribuer une panne à SGA ou calculer un délai nul.

## Reprise technique · P1.2.8 et P1.3.8

[Mesures](chronometre20.csv) · [Archives et périmètre](reprise19.csv) · [108 fenêtres](traces20.csv)

Un essai par composant, extraction comprise, en répertoire neuf avec outillage préinstallé et cache npm partagé. Agréments passe 44 tests en 31,99 s installation comprise. Estime compile et passe dix contrôles ciblés en 186,57 s. La Suite territoriale démarre avec une base neuve et répond sur la page partenaires en 120,79 s. Ces durées machine excluent la recherche des dépendances, la formation et la reprise de production.

La relecture du [catalogue](https://beta.gouv.fr/api/v2.6/startups.json) retrouve neuf fenêtres avec une révision liée à Deveco, Services web ANCT ou Estime formation. Quatre autres pointent depuis GPL Connect vers le dépôt de Deveco et sont isolées. Sept requêtes donnent une liste vide, quatre échouent pour Compte ressources, 24 fenêtres renvoient à un espace collectif et 60 restent sans dépôt. Un changement de code ne prouve ni déploiement ni continuité opérationnelle.

## Reproduction

Depuis la racine, Python 3.12, curl, pdftotext et Node. Préparer les avis au format de scripts.collecte12 dans cache/bo, les fichiers decp-AAAA-MM.json de [l’index](decp.json) dans cache et le fichier stations à l’URL épinglée dans scripts/reseau20.py. Les réponses d’API évoluent. Comparer les empreintes avant de rapprocher deux exécutions. Pour le chronométrage, suivre les [prérequis du cycle 19](ETUDE_19.md) en environnement jetable avec les archives nommées par identifiant et suffixe .tgz. La dernière commande met à jour une copie du site 19.

```sh
python -m scripts.paiements20 cache/corse.pdf
python -m scripts.repas20 cache/BFR2026-18.pdf
python -m scripts.recoupement20 cache/bo cache
python -m scripts.controle20 cache
python -m scripts.reseau20 cache/bo cache/stations
python -m scripts.traces20 cache
python -m scripts.chronometre20 cache
python -m pytest tests/test_cycle20.py
node tests/decision20.cjs
python -m scripts.edition20 dist
```
