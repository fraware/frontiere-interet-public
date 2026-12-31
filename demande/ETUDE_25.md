# Cycle 25 • Quand déclencher une vérification ?

30 décembre 2026 · [Comparateur public](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage25.html) · [Sources et reproduction](REPRODUIRE_25.md)

Trois décisions découlent du cycle. Pour un exploitant, contrôler d'abord la transmission des états. Pour une entreprise, utiliser les dates de notification pour ouvrir une période de veille. Pour une administration, évaluer la qualité attendue d'une étude et sa date de livraison avant d'en accepter le devis.

## P2.12 • Quel service observe-t-on encore ?

À 22 h 53 UTC, [le flux national](age_source25.csv) permet de dater 5 016 des 5 179 points suivis. Les 163 absents restent hors du calcul d'ancienneté. Les seuils ci-dessous sont emboîtés.

| Âge du dernier message | Points concernés | Part des 5 016 points datés |
|---|---:|---:|
| Au moins 6 heures | 4 426 | 88,2 % |
| Au moins 12 heures | 3 911 | 78,0 % |
| Au moins 24 heures | 3 015 | 60,1 % |
| Au moins 72 heures | 1 890 | 37,7 % |

[Par point](ages25.csv) · [Par réseau](fraicheur25.csv) · [Observations horaires](ruptures25.csv)

Sur FRS77, FRSIP et FRY03, aucun des 2 568 points datés ne présente un message de moins de six heures. Un rythme de publication lent ou une remontée interrompue expliqueraient tous deux ces données. La priorité est de contrôler le rythme attendu et les journaux de transmission avant d'envoyer une équipe sur place.

La série horaire compte les lectures de 18 h, 19 h et 22 h UTC. Les créneaux de 20 h et 21 h sont absents. La lecture de 22 h 38 comporte 92 messages de moins d'une heure dont six déclarent le point hors service. La coupe supplémentaire de 22 h 53 sert uniquement à l'âge des données. Elle ne remplace aucun créneau.

Les indicateurs de persistance exigent une durée écoulée de 6, 12, 24 ou 72 heures, un état hors service déclaré par un message de moins d'une heure à chaque lecture et aucun intervalle supérieur à 90 minutes. Une erreur ou une lacune interrompt le suivi. L'indicateur de silence regroupe les messages anciens et absents. Le signal collectif recherche une chute de la proportion de messages récents de 80 % ou plus à 20 % ou moins entre deux observations contiguës. Ces seuils exploratoires manquent les réseaux déjà silencieux au départ. **Aucune durée de panne physique n'est établie.** Les durées inobservables restent vides.

## P1.1.36 • Le calendrier de notification améliore-t-il la prévision ?

Les 3 653 séries et leurs retours ont été recalculés depuis les archives quotidiennes. L'événement retenu reste le premier avis de même acheteur et objet normalisés entre 270 et 1 643 jours. Les changements de libellé et les relances limitent ce critère.

1. Sur les 884 séries datables du cycle 24, la recherche de références inverses donne [193 avis d'attribution](attributions25.csv), y compris des procédures sans titulaire publié.
2. La lecture de 803 487 lignes du [fichier national](https://www.data.gouv.fr/datasets/donnees-essentielles-de-la-commande-publique-fichiers-consolides) donne [118 rapprochements candidats](notifications25.csv) sur 87 séries. Un terme distinctif du titulaire, trois termes d'objet, une similarité de Jaccard d'au moins 0,60 et au plus 180 jours entre notification et publication du résultat sont exigés.
3. [65 SIREN](acheteurs25.csv) sont examinés. Les dénominations divergentes ou ambiguës, les fonctions incompatibles, les durées hors de 12 à 48 mois et les dates indisponibles à J+180 sont écartées. [57 lignes](filtre25.csv) subsistent. La concordance des dénominations ne certifie pas l'identité historique. Le filtre fonctionnel n'exclut aucun candidat supplémentaire dans cet échantillon.
4. Une seule combinaison de date et durée est admise par série. Les dates comparées doivent rester dans la fenêtre observable. Il reste [47 séries](previsions25.csv), soit 5,3 % des 884, avec cinq retours. Les 837 abstentions ne sont pas des échecs de renouvellement.

| Règle sur les mêmes 47 séries | ±30 jours | ±90 jours | ±180 jours |
|---|---:|---:|---:|
| Notification et durée déclarée | 0 | 0 | 2 |
| Même terme moins 90 jours | 2 | 2 | 2 |
| Même anticipation avec options compatibles | 2 | 2 | 3 |
| Publication avec options du cycle 24 | 0 | 2 | 3 |
| Publication plus 36 mois | 0 | 1 | 2 |

[Scores par période](scores25.csv) · [Sensibilité à l'avance choisie](avance25.csv)

À ±30 jours, les deux succès correspondent à 20-140847 et 21-148840. Les erreurs avec 90 jours d'avance sont de 29 et 26 jours. Les mêmes cas réussissent à 105, 120 et 135 jours d'avance. À ±90 jours, le gain sur la règle précédente disparaît. Pour une entreprise, ces indices justifient une consultation du profil acheteur, sans engager de frais de réponse.

Le rejeu est exploratoire. La règle a été construite en connaissant les retours du panel. La publication déclarée à J+180 ne garantit pas la disponibilité historique de cette version des données consolidées. Des options peuvent déjà être comprises dans la durée déclarée. Le rapprochement du titulaire sert à sélectionner les pièces, sans mesurer un effet causal du fournisseur.

## P1.4.13 • Quelle étude financer ?

[Comparateur](arbitrage25.html) · [Scénario initial](defaut25.json) · [505 valeurs](seuils25.csv)

Chaque étude vise un facteur. Avec une probabilité q, le signal indique sa valeur exacte. Sinon il provient d'un tirage indépendant suivant la distribution initiale de ce facteur. Il peut donc être juste par hasard. Le taux q diffère du pourcentage brut de réponses correctes. Pour chaque signal, le simulateur choisit l'option de coût moyen conditionnel minimal parmi trois. Le bénéfice avant frais est la baisse de coût moyen multipliée par la probabilité d'obtenir le résultat à temps. Le prix de l'étude et le coût de l'attente sont retranchés dans tous les cas.

Avec 75 % de signal fiable, 90 % de livraison à temps et 5 500 € de frais et d'attente, la prestation résiduelle arrive en tête. L'information vaut 260,08 € avant frais, soit un solde de −5 239,92 €. Une estimation haute ferait préférer la reprise interne à la solution mixte. Les autres études ne changent pas le choix. Dès 93 % sur la grille au point de pourcentage, le prix du contrat passe en tête. Même à 100 %, son solde demeure négatif de 863,23 €.

Ces résultats dépendent des hypothèses affichées. Les gains ne s'additionnent pas. Une étude conjointe, un retard corrélé à la difficulté ou une erreur systématique demanderaient un autre modèle. L'estimation complète de 12 484 € du cycle 24 concernait la connaissance parfaite et simultanée des cinq facteurs.

## P1.1.35 • Échéances révisées de 2022

Pour les 2 141 échéances manquantes, 639 avis liés comprennent 411 attributions, 224 rectificatifs, trois intentions de conclure et un appel. Les [224 rectificatifs](rectificatifs25.csv) de 197 consultations ont été retrouvés dans [les XML d'origine](archives25.csv). Les deux représentations viennent de la DILA. Le contrôle porte sur l'identifiant initial, la date de publication du rectificatif, le texte et la date retenue.

170 rectificatifs donnent une date de remise exploitable. En conservant uniquement la dernière publication sans concurrence le même jour, [148 consultations](reports25.csv) ont une date révisée, dont 28 différente de la fin de diffusion. Il reste 1 993 dossiers sans date de remplacement retenue. Les 2 141 dates initiales manquent toujours. Ces révisions ne doivent pas entrer dans un modèle censé prévoir dès le premier avis. Les règlements et profils d'acheteur n'ont pas fait l'objet d'une collecte exhaustive.

## P1.1.37 • Interventions et quantités

[Les neuf dossiers](ouvrages25.csv) comptent trois nouveaux rapprochements financiers à l'origine. À Saint-Raphaël, la notification candidate est datée du 12 février 2020. À Megève, elle date du 5 novembre 2020. À Carcassonne, les lignes 59 060 et 142 868 indiquent le 12 février 2021, les mêmes entreprises en ordre inverse et chacune 600 000 €. Elles comptent pour un seul calendrier. Leur cumul financier serait injustifié sans examen des actes.

La [ville](https://www.carcassonne.org/marche-public/travaux-dameliotation-et-dextension-des-reseaux-humides) indique que les quantités utilisées et payées figurent au bordereau. Le [profil acheteur](https://marchespublics-aude.safetender.com/#/home/tender/7c1b70b5-f0ee-46a1-853d-4400d98eff5c) refuse l'accès depuis la clôture. Aucune quantité payée n'est imputée à un ouvrage sans ligne du bordereau et bon correspondant.

## P0.1.24 • Règlements au Québec

Les annexes du ministère de l'Immigration de février à juin 2024 couvrent six des [29 dossiers](reglements25.csv). Neuf [mentions](engagements25.csv) confirment pour quatre références le montant final à la précision publiée et pour deux le montant initial. Les répétitions entre février et mars ne sont pas des paiements successifs. Les 23 autres dossiers relèvent d'autres organismes. La vérification des décaissements reste ouverte sur les 29.

## P0.3.17 • Budgets de restauration

Le [tableau par établissement](repas25.csv) reprend les estimations de la chambre régionale des comptes pour 2024. Les bornes font varier uniquement les volumes contradictoires et les deux coûts publiés pour Vauban. Sur les dix sites chiffrables, l'enveloppe cumulée va de 9 868 549,69 € à 10 027 299,93 €. À Mancy, la différence de 15 229 repas explique 152 290 € d'écart à 10 € par repas. Pour Imphy, seuls les achats de denrées sont rapportés au volume. Les coûts non ventilés ne permettent pas de conclure sur l'exécution comptable. Une borne identique de chaque côté indique une seule hypothèse documentée.

## P0.5.16 • Entrées des techniciens SIC

Les [rapports sociaux](entrees25.csv) du ministère de l'Intérieur recensent 56 entrées par concours sur 124 entrées en 2022, contre 44 sur 172 en 2023. Les 124 entrées de 2022 et les 124 admissions de la session 2023 sont deux populations différentes. Sans identifiant reliant session et nomination, aucune vacance persistante ni probabilité de désistement n'est estimée.

## P1.2.13 • Reprises techniques

[Première série](https://github.com/fraware/frontiere-interet-public/actions/runs/52854634290) · [Contre-épreuve](https://github.com/fraware/frontiere-interet-public/actions/runs/52855722200) · [Journaux extraits](machines25.csv) · [Dispersion](dispersion25.csv)

Sur 16 machines virtuelles, les deux versions de Node sont croisées avec Ubuntu 22.04 et 24.04. Estime et Suite territoriale réussissent chacun 16 reprises. Agréments réussit huit reprises sous Node 26.12.1. Quatre essais échouent sous Node 24.24.0 pendant l'installation. La contre-épreuve détecte quatre fois le refus EBADENGINE prévu par la version déclarée et le réglage strict du projet. Ces quatre contrôles ne sont pas des reconstructions réussies. Les huit tâches de la seconde série ont satisfait leurs critères.

Les temps médians par configuration vont de 6,55 à 9,25 s pour Agréments, de 40,785 à 57,445 s pour Estime et de 31,915 à 44,89 s pour Suite territoriale. Quatre mesures par cellule réussie, hors téléchargement initial et installation des outils. Le matériel sous-jacent et la charge varient. Les écarts ne s'attribuent pas au seul système.

## P1.3.13 • Continuité des parcours publics

[Les neuf observations](parcours25.csv) couvrent trois lectures par parcours, dont celle du cycle précédent. Les trois cibles sont identiques octet pour octet entre les passages. Le suivi porte sur le flux OILHI, le document d'orientation de l'ANCT et le tutoriel budgétaire. Les lectures ponctuelles ne mesurent pas la disponibilité continue. Aucune soumission, création de compte ou lecture de vidéo.
