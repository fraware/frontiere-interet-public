# Que sait-on avant de prendre une décision d’achat ?

30 décembre 2026 · [Comparer trois organisations](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage23.html) · [Reproduire les calculs](REPRODUIRE_23.md)

**Pour l’acheteur**, vérifier le lot et le périmètre des travaux avant de conclure à un changement de prestataire. **Pour le fournisseur**, surveiller les publications de l’acheteur. La prévision manque 99 des 101 retours observables. **Pour le décideur**, demander les pièces qui déterminent le classement des options dans les scénarios défavorables.

## P1.1.30 · Une rupture de couverture en 2022

Les 8 597 notices présélectionnées pour les réseaux ont été relues individuellement dans le BOAMP. Identifiant, jour, acheteur et objet normalisé sont rapprochés des archives. Le dénominateur est la nature APPEL_OFFRE dans cette sélection. Il ne couvre ni les autres secteurs ni les consultations absentes des archives.

| Période | Appels identifiés | Date structurée postérieure à la parution | Avec récupération dans le texte |
|---|---:|---:|---:|
| Janvier à août | 4 158 | 347 | 2 050 |
| Septembre à décembre | 1 894 | 1 004 | 1 857 |
| Année | 6 052 | 1 351 | 3 907 |

La couverture initiale passe de 8,35 % à 53,01 % entre les deux périodes. La récupération d’une unique date future RECEPT_OFFRES porte la couverture annuelle de 22,32 % à 64,56 %. Une échéance reste indéterminée pour 2 145 appels, dont 2 120 FNS. Les deux dates sont conservées lorsqu’elles divergent (10 cas, dont 22-41818). Ne pas les utiliser comme délais de candidature sans vérifier les rectificatifs. [Table mensuelle](couverture23.csv) et douze fichiers boamp_MM_23.csv avec les empreintes des réponses.

## P1.1.31 · Quand renoncer à prévoir ?

Au 1er janvier 2024, on regroupe par acheteur et objet normalisés identiques. Une seule observation par jour. Si le dernier intervalle est compris entre 270 et 1 643 jours, on le reporte une fois. Toute fenêtre de ±90 jours qui déborde de la période allant du 1er janvier 2024 au 30 septembre 2026 entraîne une abstention. Seul le premier retour compte. Les séries sans retour restent dans le calcul.

| Règle sur les 6 886 séries corrigées | Alertes | Abstentions | Succès | Précision | Rappel |
|---|---:|---:|---:|---:|---:|
| Dernier intervalle | 37 | 6 849 | 2 | 5,41 % | 1,98 % |
| Un an après la dernière parution | 1 202 | 5 684 | 6 | 0,50 % | 5,94 % |
| Abstention systématique | 0 | 6 886 | 0 | indéfinie | 0 % |

Les deux succès sont 23-74640 → 25-54645 et 23-121898 → 25-100514. Sans correction, 2 succès sur 33 alertes. Avec tous les appels de 2022, 2 sur 48. Les seuils ont été examinés rétrospectivement. Le second calcul SQL partage la normalisation et les données du premier. Ni la stabilité d’un marché juridique ni l’absence d’une nouvelle consultation sous un autre libellé ne sont établies. La précision ne justifie aucune alerte commerciale automatique.

[Résultats et témoins](selection23.csv) · [Alertes](alertes23.csv) · [Abstentions](abstentions23.csv) · [Rejeu SQL](sequences23.csv) · [76 originaux contrôlés](pieces23.csv)

## P1.1.29 · Du titulaire à l’ouvrage

Les [18 liens appel-attribution](liens23.csv) reposent sur 36 avis. Les [neuf dossiers territoriaux](ouvrages23.csv) indiquent pour chacun la pièce locale et la limite du rapprochement. Aucun ne relie les deux contrats au même équipement par deux actes d’exécution.

- À Dombasle, la publication locale identifie Bonini et 190 m de canalisations avenue des Vosges. Il manque la référence de commande.
- À Paris, les travaux avenue du Maine ne prouvent pas la reprise du lot de génie civil par le titulaire des injections. Il faut une ventilation des travaux par lot.
- À Pierrefeu, la référence 2023/25 porte deux dates incompatibles. Le registre conserve le conflit jusqu’à vérification de l’acte.
- Pour Viroflay, Saint-Raphaël, GrandSoissons, Grand Nancy, Carcassonne et Megève, le parc, la fonction ou l’opération ne suffisent pas à attribuer un ouvrage précis. Exiger une adresse ou un identifiant commun aux décomptes des deux marchés.

## P2.10 · Distinguer disponibilité déclarée et observation du flux

Le [pilote](releves23.jsonl) couvre sept minutes, de 17 h 16 à 17 h 23 UTC. Sept lectures exploitables sur huit tentatives du [flux national](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique), sur un parc fixe de 5 179 points. Les [résultats par préfixe](continuite23.csv) comptent trois passages déclarés hors service et trois retours. Ces nombres comptent des transitions. Ils ne mesurent ni le nombre de pannes ni leur durée.

Une erreur de téléchargement interrompt la comparaison pour tous. Un point absent, un état inconnu ou un message ancien reste indéterminé. FRS77, FRY03 et FRSIP n’ont aucun message récent sur ces coupes. Une interruption de transmission est possible. L’absence de changement depuis 24 h peut aussi refléter la règle de publication de l’exploitant. Un état récent hors service est une déclaration, potentiellement liée à une maintenance. Une panne physique exige une confirmation indépendante, par exemple un compte rendu d’intervention horodaté. Aucune n’est démontrée ici.

La campagne horaire vise 720 créneaux à partir du 30 décembre à 18 h UTC. Un relevé horaire laisse échapper des événements courts. La couverture se calcule sur les créneaux prévus, y compris les manquants. Le pilote reste séparé. Aucun résultat à 30 jours n’est disponible à la date de cette étude.

## P0.1.22 · Montants de clôture

Le [registre québécois](clotures23.csv) isole 642 dossiers de 172 organismes, avec une clôture publiée en avril 2024, une attribution rapprochée et aucun avis de modification repéré dans les [sept archives](quebec21.csv). On compte 363 montants stables, 143 hausses et 136 baisses en dollars canadiens. Parmi les 425 fins datées de 2024, 235 montants sont stables. Cette sélection fournit des dossiers à examiner. Ni le règlement bancaire ni l’absence de contentieux ne sont prouvés. Ne pas agréger ces montants aux paiements français.

## P0.3.15 · Ce que finance la collectivité

Les [onze fiches](collectivites23.csv) rapprochent le rapport de la chambre régionale des comptes, notamment les pages 74 et 75, et les tarifs. À Poligny, le Jura finance deux sauteuses et trois chariots. Les opérations de Belfort, Sens et Besançon documentent également un financement. L’écart indicatif de 6,19 € entre coût estimé et forfait de 3,81 € pour six lycées ne donne pas une charge exécutée. Les aides, effectifs réellement payés, dépenses immobilières et amortissements par site manquent pour ventiler les comptes. Les onze montants directs restent vides.

## P0.5.14 · Métiers techniques publics

Dans les seize partitions de Choisir le service public, 2 192 références concernent six métiers et trois versants. On écarte les références répétées dans tout le corpus. Sur 2 167 [références uniques](offres23.csv), 2 123 ont deux dates ordonnées. Les [quartiles](emploi23.csv) sont publiés à partir de vingt observations, dans neuf des dix-huit groupes. Pour le développement dans l’État, la durée médiane de publication est de 30 jours sur 319 fenêtres, avec une moitié centrale entre 30 et 33,5 jours. Les dates de prise de poste et les échecs restent inconnus. La probabilité du simulateur reste une hypothèse.

## P1.2.11 · Reprise technique

[Essais à cache vide](reprises23.csv) · [Nouvel essai Agréments](agrements23.csv). Node 22.16.0 est refusé par Agréments, qui déclare ^26.12.1. Avec Node 26.12.1 et PostgreSQL 18.7, les 44 tests passent en 158,33 secondes installation comprise. Les répertoires, caches et bases sont isolés sur un même hôte. Ces essais ne mesurent ni la reprise par une autre équipe ni la reproductibilité sur une machine indépendante.

## P1.3.11 · Contrôles publics

Pour 27 services, 17 adresses ont été testées. Douze lectures ont reçu un code 200 et cinq un code 503. Sur sept liens documentaires sélectionnés, six conduisent à une page dont le titre change et dont le contenu attendu est identifiable. Le parcours Grist reste indéterminé. Les [parcours](parcours23.csv) et [relevés](http23.csv) n’impliquent aucune saisie, authentification ou transaction. Une erreur HTTP isolée ne prouve pas une fermeture.

## P1.4.11 · Note d’arbitrage

Le [comparateur](arbitrage23.html) réunit les références, hypothèses et incertitudes de cinq postes. Il recalcule les bornes et les options les moins coûteuses sur 432 combinaisons, avec un prix externe commun aux options. Ces combinaisons ne sont pas pondérées. Un classement stable reste conditionnel aux bornes saisies. Imprimer la note avec les pièces qui manquent encore avant de décider.
