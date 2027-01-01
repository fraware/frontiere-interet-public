# Quand faut-il réserver des compétences techniques ?

**1er janvier 2027 · Cycle 36** · [Calculateur public](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage36.html#reserve36) · [Sources et reproduction](REPRODUIRE_36.md) · [Étude précédente](ETUDE_35.md)

## P1.4.24 · Deux projets, une seule équipe

Une administration dispose de huit jours de spécialiste. Un incident sur A en consommerait huit, un incident sur B en consommerait six. Séparément, elle peut absorber les deux risques. Ensemble, six jours manquent. Chaque jour perdu coûte 2 000 € sur A et 1 500 € sur B. La priorité va donc à A. La réserve coûte 300 € par jour, mobilisée ou non.

| Probabilité commune | Réserver | Coût espéré sans réserve | Coût espéré optimal |
|---|---:|---:|---:|
| 12 %, sous indépendance des risques de 40 % et 30 % | 0 j | 1 080 € | 1 080 € |
| 20 %, seuil d’indifférence | 0 à 6 j | 1 800 € | 1 800 € |
| 25 %, hypothèse affichée | 6 j | 2 250 € | 1 800 € |
| 30 %, maximum compatible | 6 j | 2 700 € | 1 800 € |

**Le seuil de décision est de 20 %** car un jour réservé évite une perte de 1 500 € uniquement lorsque les incidents coïncident. À 25 %, le gain net espéré est de 450 €. Si la probabilité commune est inconnue, six jours minimisent le pire coût espéré. Dans le scénario d’indépendance, cette précaution coûterait 720 € de plus que la décision optimale. Le choix dépend donc de ce que le décideur cherche à protéger.

Les chiffres sont fictifs. L’outil permet de changer les risques, les coûts, les besoins et le budget. La réserve porte sur une compétence interchangeable pendant la même période. Les coûts sont linéaires. L’exercice est distinct du modèle de financement à deux périodes qui suit dans le comparateur.

## P2.28 · Que prouve une transaction de recharge ?

Deux archives françaises enregistrent des consommations positives par borne et prise. Les identifiants sont locaux à chaque système. Une prise historique ne correspond pas nécessairement à un point d’itinérance actuel.

| Filtre | Bélib’ Paris, avril et mai 2017 | SAP Labs France, travail, 2017 à 2020 |
|---|---:|---:|
| Lignes dans le périmètre | 6 743 | 24 466 |
| Après contrôle des durées, doublons, énergie et chevauchements | 5 779 | 24 356 |
| Après plafond de puissance du réseau | 5 769 | 24 356 |
| Couples borne et prise avec transaction retenue | 333 | 55 |
| Énergie déclarée retenue | 49 023,502 kWh | 565 679,478 kWh |

La [Ville de Paris, page 1](https://a06-v7.apps.paris.fr/a06/jsp/site/plugins/odjcp/DoDownload.jsp?id_entite=52694&id_type_entite=6) décrit des équipements de 3,7 et 22 kW. Dix lignes dépassent même 22 kW en moyenne. Neuf rentrent dans une tolérance de 5 %. La ligne 2447 du fichier de mai attribue 5 558 Wh à 95 secondes, rue Chardon-Lagache, prise 16. Cela impliquerait 210,619 kW. La donnée ne permet pas de trancher entre erreur d’énergie, de durée ou d’affectation. Le plafond commun de 22 kW reste permissif pour les prises lentes. Chez SAP, le plafond général de 150 kW est lui aussi une condition nécessaire insuffisante.

**30 125 sessions passent les contrôles.** Une transaction positive atteste une énergie déclarée sur un intervalle. Elle ne prouve pas une charge constante, l’accessibilité hors session, ni la validité des statuts diffusés en janvier 2027. Il manque une clé stable reliant les deux générations d’équipements ainsi que des périodes communes. Aucun taux de disponibilité francilien n’est recalculé.

Le témoin californien rapproche 30 résumés de sessions des séries de courant correspondantes sur 10 identifiants. Toutes comportent du courant positif. Cinq disposent aussi de mesures simultanées de puissance et courant. L’écart absolu maximal entre énergie du résumé et pic de compteur est de 75,492 Wh. Ces deux copies ont une origine instrumentale commune. L’échantillon sélectionné sur la présence des deux traces ne mesure pas leur couverture.

[Résultats par prise](energie36.csv) · [Sensibilité physique](puissance36.csv) · [Témoin instrumental](temoin36.csv)

## P2.27 · Fenêtres de publication

La campagne est programmée du **2 au 8 janvier 2027 UTC**. Les 672 créneaux sont futurs au 1er janvier. Le bilan du 9 janvier calculera, par flux et par réseau, des bornes de distribution et de médiane des intervalles de progression. Une journée incomplète ne sera pas assimilée à une journée sans publication. Les essais simulés servent seulement à vérifier le calcul.

## P1.2.28 et P1.2.29 · Peut-on redémarrer sans accès au registre ?

| Application | Composant remplacé | x64, origine puis variante | ARM64, origine puis variante |
|---|---|---:|---:|
| Agréments | pg 8.23.1 vers 8.23.0 | 5,69 puis 5,78 s | 8,38 puis 8,28 s |
| Estime | TypeScript 4.6.4 vers 4.6.3 | 42,02 puis 42,94 s | 56,56 puis 58,33 s |
| Suite territoriale | pg 8.23.1 vers 8.23.0 | 31,26 puis 31,45 s | 40,66 puis 40,73 s |

Les douze installations et contrôles ont réussi hors réseau, avec cache npm vierge. Les dépendances ont été copiées sous forme d’archives avant l’essai. La préparation connectée a donc précédé la panne simulée. Node, npm et PostgreSQL restent préinstallés. Les temps comprennent la préparation locale du projet, la vérification des dépendances, l’installation et les contrôles. Ils excluent la constitution de la réserve. Un seul essai par configuration ne permet pas de classer les architectures.

Les contrôles couvrent les migrations et tests d’Agréments, la compilation et dix vérifications de services d’Estime, puis la base, la compilation et la page Partenaires de Suite territoriale. L’essai porte sur des versions antérieures des mêmes composants. La couverture métier reste partielle et le remplacement de fournisseur reste à éprouver.

[Relevés détaillés](reprises36.csv) · [Exécution sur machines natives](https://github.com/fraware/frontiere-interet-public/actions/runs/53185553591)

## P0.1.37 et P0.1.38 · Quel montant retenir ?

**Châteaudun.** Suspendre le rapprochement financier proposé au cycle 35. L’[avis européen 302920-2020, page 10](https://ted.europa.eu/fr/notice/302920-2020/pdf) indique pour le lot 3 Guintoli seul, une conclusion le 24 février et 620 740 €. Le BOAMP 20-82156 reprend la date et le prix. Les deux déclarations nationales indiquent une notification le 12 juin au même montant, dont une inclut VRD 78. Les requêtes rapportées dans les décisions 2506668 et 2506670 décrivent un groupement, une signature le 29 mai et 560 395,40 € HT. La somme des parts correspond au second montant. Les 28 019,77 € réclamés représentent exactement 5 % de celui-ci. Appliquer le même taux au prix publié créerait 3 017,23 € d’écart. Cette cohérence arithmétique ne résout pas la différence de 60 344,60 €. Demander en priorité l’acte d’engagement et sa ventilation si une consultation extérieure est autorisée ultérieurement.

**Paris.** La référence, l’école et le SIRET concordent. La déclaration nationale précède l’avenant du 30 mars 2023. Aucune pièce ne permet de lui imputer les 3 996 € d’écart avec le plafond municipal. Les trois postes du mandat du 20 juin 2025 laissent 25,75 € non ventilés. Rien ne permet d’en déduire un impayé.

**Touraine.** Les cinq modifications déclarées comportent deux montants. De 1 315 793,25 €, on passe à 1 343 408,04 € puis à 1 251 342,66 € le 28 mai 2025, soit une variation cumulée de −64 450,59 €. Le dernier enregistrement du 30 mai ne chiffre rien. Les deux premiers non plus. Le numéro de modification informatique ne suffit pas à lui associer l’avenant 2 notifié le 10 janvier 2024. Le solde de 42 394,34 € TTC réglé le 2 juin reste distinct du prix global. Les éditions nationales partagent une source. Il manque toujours la copie chiffrée des actes et le décompte détaillé.

[Écarts](ecarts36.csv) · [Historique Touraine](touraine36.csv)

## P1.1.59 · Une même adresse, deux entreprises

Deux CODEP, SIREN 758200257 et 494800196, disposaient en 2013 d’un établissement au 17 avenue Arsène-d’Arsonval à Bourg-en-Bresse. La dénomination CODEP ÉLECTRICITÉ favorise le second. En 2006, seul le premier existait parmi ces candidats. Les avis de fusion de novembre 2019 éclairent le lien sans établir chaque attribution.

Sur onze attributions observées de lampes, la concentration par nombre de décisions passe de 1 405 points sur 10 000 pour les libellés exacts à 2 727 ou 2 893 selon les identités candidates testées. Un regroupement rétrospectif des lignées de fusion donnerait 6 033. Ce dernier chiffre est un scénario de sensibilité. Il ne représente ni la concurrence historique ni des parts de dépenses. L’attribution de 2019 reste absente. [Scénarios et effectifs](concentration36.csv)

## P1.1.60 · Combien coûte la vérification d’une alerte ?

Le tableau consulaire de Yaoundé reproduit au Sénat attribue de 5 à 90 minutes au contrôle approfondi, applicable à 65 % des dossiers. La demi-somme des extrêmes pondérée par 65 % restitue 30,875 minutes. À 1 400 heures imputables par an et au salaire brut moyen de la fonction publique de l’État de 2024, cela équivaut à 16,48 € par dossier pour cette rubrique. Cette transposition entre métiers et années sert à tester la sensibilité. Les charges patronales et frais de structure sont exclus. Aucune mesure directe du coût d’une alerte d’achat n’en découle. [Hypothèses](instruction36.csv)

## P1.3.24 · Surveillance des services

Trois vagues, trois postes et deux réseaux de sortie donnent 27 parcours. Les six refus HTTP 403 concernent OILHI sur AS8075. Le témoin AS13335 retrouve neuf publications aux trois passages. Les deux autres services réussissent partout. La répétition justifie de qualifier l’incident de divergence d’accès observée. Aucune panne concordante et aucun délai de rétablissement mesurable. La série dure quelques minutes et ne démontre pas une indépendance de routage de bout en bout. [Série](postes36.csv)
