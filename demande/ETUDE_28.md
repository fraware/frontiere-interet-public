# Une seconde observation apporte-t-elle une preuve nouvelle ?

31 décembre 2026 · [Décider quand attendre](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage28.html) · [Sources, calculs et limites](REPRODUIRE_28.md) · [Cycle précédent](ETUDE_27.md)

Un exploitant doit vérifier l'heure du message avant de compter une panne persistante. Un acheteur doit comparer les identifiants avant de conclure à un changement de prestataire. Un entrepreneur qui retrouve la même consultation doit encore vérifier que le besoin et les volumes sont restés les mêmes.

## P2.15 · Ce que les bornes ont déclaré

Dans les [trois lectures](instantanes28/etats.json) de 5 179 points, 163 points sont absents à chaque passage. Les cinq catégories suivantes sont disjointes pour ces deux transitions. Les heures sont en UTC.

| Intervalle du 31 décembre | Absents à la fin | Même heure et état | Heure avancée, antérieure ou égale à la lecture précédente | Heure postérieure à la lecture précédente | Autres |
|---|---:|---:|---:|---:|---:|
| 11 h 33 – 12 h 02 | 163 | 4 787 | 9 | 220 | 0 |
| 12 h 02 – 13 h 10 | 163 | 4 628 | 2 | 386 | 0 |

Parmi les 143 points déclarés hors service aux deux premières lectures, 142 ont gardé le même horodatage. Entre les deux dernières, 136 déclarations sont répétées et sept portent une heure plus récente. [Comptes détaillés](messages28.csv). Le cycle précédent restreignait cette analyse aux messages de moins d'une heure à chaque lecture. L'élargissement à tous les âges explique le changement de dénominateur.

Un horodatage avancé établit une nouvelle déclaration dans le flux. La source ne donne aucune preuve indépendante de l'état physique, du nombre de transmissions intermédiaires ni d'une panne continue. Une absence peut résulter d'un défaut d'agrégation. Les lectures ponctuelles n'ont pas comblé les créneaux manquants de la campagne. La programmation horaire a été trouvée en pause.

## P1.1.43 · Deux histoires d'achat différentes

**Saint-Raphaël.** Les [avis de 2019 et de 2022](avis28.csv) concernent le curage des réseaux. Les [notifications candidates](notifications28.csv) du 23 janvier 2020 et du 16 décembre 2022 citent le même établissement acheteur 21830118200018 et le même établissement titulaire 34218829900073, désigné successivement SEAV et Sud Est Assainissement du Var. Aucun changement de titulaire ne ressort de ces deux lignes.

L'avis 19-168715 indique 45 000 à 60 000 € HT par période et la notification 28 350 € sur douze mois. L'écart reste inexpliqué. Pour 22-129297, [l'avis de la commune](https://var.marches-publics.info/avis/index.cfm?fuseaction=marchesP.affPublication&refPub=MPI-pub-2022270230) précise 15 000 à 35 000 € HT sur les douze premiers mois. La notification affiche 140 000 € sur 48 mois. Quatre plafonds de 35 000 € expliqueraient cette égalité arithmétique. Aucun bon, paiement ou acte de reconduction ne valide cette lecture. La liaison aux deux avis demeure une hypothèse fondée sur l'acheteur, l'objet, le calendrier et le lieu.

**Bourg-en-Bresse.** Les consultations du 1er décembre 2020 et du 31 octobre 2022 portent sur la fourniture de lampes au même dépôt. La première prévoit 319 jours puis une reconduction possible d'un an et une fourchette de 20 000 à 100 000 € HT pour la première période. La seconde indique 36 mois et 20 000 à 70 000 € HT par an. [Une troisième consultation](https://www.boamp.fr/pages/avis/?q=idweb:25-141387), publiée le 22 décembre 2025, mentionne douze mois et une date limite au 23 janvier 2026. La recherche dans l'édition DECP retenue ne permet pas de nommer les titulaires de cette série. Ces trois publications ne prouvent ni attribution ni continuité d'exécution.

## P1.1.44 · Quand onze événements déterminent le résultat

Sur 638 observations, 457 noms d'acheteurs normalisés et onze événements, la règle à 1 % conserve l'avantage sur zéro après retrait de chaque acheteur, de chaque année ou de chaque cas positif isolément, prévisions maintenues fixes. Son écart moyen de Brier atteint −0,000254. Les quantiles à 2,5 % et 97,5 % des 5 000 rééchantillonnages par acheteur atteignent −0,000624 et +0,000051. L'avantage reste incertain. [Huit méthodes](risques28.csv). Le [registre prospectif](PROTOCOLE_26.md) demeure inchangé.

## P1.4.16 · Tenir compte du temps perdu

Le [comparateur](arbitrage28.html) utilise deux délais par étude et un coût quotidien. Un premier retard peut modifier la probabilité de recevoir le second résultat. Le partage de la fiabilité et celui des aléas de livraison sont réglables séparément.

Dans le scénario fictif à 50 € par jour, cinq jours en cas de livraison et dix sinon, avec 90 % de livraison et 90 % de fiabilité, un plafond de 4 000 € et des devis à 1 800 €, le choix initial porte sur le prix. Commander l'étude de l'équipe seulement si le prix annoncé est bas. Attente moyenne de 6,7375 jours, coût moyen du délai de 336,88 € et gain net attendu de 1 854,84 €. La simulation ne mesure aucune économie réalisée. Les 32 commandes simultanées du tableau précédent conservent leurs hypothèses propres.

## P0.7.2 · Procédures du dépôt

La [revue des 34 fichiers](procedures28.csv) distingue quatre procédures programmées en lecture seule (captures pilotes, contrôle de veille, export portable et index historique), onze autres disponibles sur commande manuelle et dix-neuf avec écriture dont la condition héritée reste en place. La réactivation du diagnostic transversal conserve l'alerte sur les heures manquantes. La validité du calendrier, le succès d'un passage et la fraîcheur des données sont trois vérifications distinctes.

## P0.1.27 · Du paiement à la pièce justificative

À Chicago, [46 des 85 paiements étudiés](revisions28.csv) concernent 25 contrats comportant au moins une révision approuvée au plus tard à la date du paiement. Pour 35 paiements, le registre donne un lien pour la dernière révision repérée. Quatre liens contrôlés ont renvoyé un visualiseur HTML. L'applicabilité d'une révision à une facture précise reste inconnue.

À Austin, les [263 lignes](austin27.csv) forment [136 groupes](mandats28.csv) par contrat, fournisseur et référence comptable sur 34 contrats. Le registre courant indique une version supérieure à un pour 27 contrats. Il ne date pas la version opposable à chaque paiement. Les factures originales, les réceptions et les soldes demeurent à documenter.

## P0.3.20 · Une base comptable pour comparer les cantines

[Quatre simulations homogènes](cantines28.csv) de la pause méridienne issues du même modèle ADEME, en euros par repas. L'encadrement est inclus. Les externalités sont exclues.

| Élèves en primaire | Sur place | Restaurant satellite | Écart des totaux publiés |
|---|---:|---:|---:|
| 200 | 8,33 | 7,97 | 0,36 |
| 500 | 8,06 | 7,71 | 0,35 |

Le modèle fait aussi varier la capacité de la cuisine centrale. Impossible d'isoler un effet causal du mode de gestion. Les postes arrondis du premier cas donnent 8,34 €. Les trois autres sommes concordent. Les [comptes de Dijon et Vienne](repas27.csv) couvrent seulement la production et la livraison et restent séparés de cette série modélisée.

## P0.5.19 · Une réapparition ne suffit pas à identifier un recrutement

[Quatre paires d'annonces](emplois28.csv) conduisent à trois références distinctes. Les deux annonces DevOps de la DISI Centre Ouest aboutissent à la même référence. Les deux autres concernent le CCAS de Bourges et l'Insee. Aucune nomination ni prise de poste n'a pu être rattachée de façon certaine. Aucun échec imputé.

## P1.2.16 · Reprise sur d'autres machines

Une archive de 1 275 883 520 octets préparée sous Ubuntu 22.04 a été transférée vers deux autres machines virtuelles. Les [six contrôles](transferts28.csv) ont réussi après vérification de la même empreinte et isolement du réseau. [Exécution GitHub](https://github.com/fraware/frontiere-interet-public/actions/runs/52970544520).

| Application | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---:|---:|
| Agréments | 9,69 s | 5,52 s |
| Estime | 63,85 s | 41,65 s |
| Suite territoriale | 47,05 s | 29,88 s |

Temps applicatifs hors constitution, transfert et extraction. Un essai par configuration ne permet pas de classer les systèmes. Le test porte sur des machines virtuelles distinctes, sans garantie d'hôtes physiques séparés ni de reprise par une autre équipe.

## P1.3.16 · Détecter un retour au fonctionnement

Les [24 contrôles](retours28.csv) sur trois parcours publics ont réussi, dont trois nouveaux. Le journal calcule le délai entre le dernier contrôle infructueux et le premier succès suivant. Un essai synthétique vérifie ce calcul. Aucune durée de panne réelle n'est mesurable. Les périodes entre contrôles restent sans observation.
