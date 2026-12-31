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

**Pourquoi ne pas utiliser la fin de diffusion ?** Sur 3 897 appels à échéance connue sans conflit, la fin de diffusion coïncide avec cette échéance dans 3 099 cas et diffère dans 798. Le problème est particulièrement marqué pour l’extrapolation aux FNS de janvier à août. Il existe une seule date vérifiable pour 2 091 absences. Même si les 2 145 dossiers manquants ont tous une fin de diffusion future à la parution, cette date ne constitue pas un substitut validé. [Contrôle par formulaire](diffusion23.csv) · [Dossiers à revoir](indices23.csv)

## P1.1.31 · Quand renoncer à prévoir ?

Au 1er janvier 2024, on regroupe par acheteur et objet normalisés identiques. Une seule observation par jour. Si le dernier intervalle est compris entre 270 et 1 643 jours, on le reporte une fois. Toute fenêtre de ±90 jours qui déborde de la période allant du 1er janvier 2024 au 30 septembre 2026 entraîne une abstention. Seul le premier retour compte. Les séries sans retour restent dans le calcul.

| Règle sur les 6 886 séries corrigées | Alertes | Abstentions | Succès | Précision | Rappel |
|---|---:|---:|---:|---:|---:|
| Dernier intervalle | 37 | 6 849 | 2 | 5,41 % | 1,98 % |
| Un an après la dernière parution | 1 202 | 5 684 | 6 | 0,50 % | 5,94 % |
| Abstention systématique | 0 | 6 886 | 0 | indéfinie | 0 % |

Les deux succès sont 23-74640 → 25-54645 et 23-121898 → 25-100514. Sans correction, 2 succès sur 33 alertes. Avec tous les appels de 2022, 2 sur 48. Les seuils ont été examinés rétrospectivement. Le second calcul SQL partage la normalisation et les données du premier. Ni la stabilité d’un marché juridique ni l’absence d’une nouvelle consultation sous un autre libellé ne sont établies. La précision ne justifie aucune alerte commerciale automatique.

[Résultats et témoins](selection23.csv) · [Alertes](alertes23.csv) · [Abstentions](abstentions23.csv) · [Rejeu SQL](sequences23.csv) · [76 originaux contrôlés](pieces23.csv)

**À population identique**, les fenêtres des deux méthodes sont entièrement observables pour [20 des 37 alertes](calendrier23.csv). Deux séries reviennent. Le premier retour précède la cible de 34 jours et le second la suit de 31 jours. Les cibles annuelles précèdent les mêmes retours de 349 et 375 jours. Les 18 autres séries restent sans retour identifiable. Avec deux événements, ce résultat est trop fragile pour conclure à une supériorité générale.

## P1.1.29 · Du titulaire à l’ouvrage

Les [18 liens appel-attribution](liens23.csv) reposent sur 36 avis. Les [neuf dossiers territoriaux](ouvrages23.csv) indiquent pour chacun la pièce locale et la limite du rapprochement. Aucun ne relie les deux contrats au même équipement par deux actes d’exécution.

- À Dombasle, la publication locale identifie Bonini et 190 m de canalisations avenue des Vosges. Il manque la référence de commande.
- À Paris, les travaux avenue du Maine ne prouvent pas la reprise du lot de génie civil par le titulaire des injections. Il faut une ventilation des travaux par lot.
- À Pierrefeu, la référence 2023/25 porte deux dates incompatibles. Le registre conserve le conflit jusqu’à vérification de l’acte.
- Pour Viroflay, Saint-Raphaël, GrandSoissons, Grand Nancy, Carcassonne et Megève, le parc, la fonction ou l’opération ne suffisent pas à attribuer un ouvrage précis. Exiger une adresse ou un identifiant commun aux décomptes des deux marchés.

## P2.10 · Distinguer disponibilité déclarée et observation du flux

Le [pilote](releves23.jsonl) couvre sept minutes, de 17 h 16 à 17 h 23 UTC. Sept lectures exploitables sur huit tentatives du [flux national](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique), sur un parc fixe de 5 179 points. Les [résultats par préfixe](continuite23.csv) comptent trois passages déclarés hors service et trois retours. Ces nombres comptent des transitions. Ils ne mesurent ni le nombre de pannes ni leur durée.

Une erreur de téléchargement interrompt la comparaison pour tous. Un point absent, un état inconnu ou un message ancien reste indéterminé. FRS77, FRY03 et FRSIP n’ont aucun message récent sur ces coupes. Une interruption de transmission est possible. L’absence de changement depuis 24 h peut aussi refléter la règle de publication de l’exploitant. Un état récent hors service est une déclaration, potentiellement liée à une maintenance. Une panne physique exige une confirmation indépendante, par exemple un compte rendu d’intervention horodaté. Aucune n’est démontrée ici.

Les [six transitions](prises23.csv) concernent quatre points distincts. Pour les six, l’horodatage du message progresse. Dans cinq cas, le statut de la prise change dans le même sens. Pour FRBFCEVDSII2, la prise n’est pas renseignée. Les champs proviennent du même flux. Leur cohérence ne constitue pas un diagnostic indépendant.

La campagne horaire vise 720 créneaux à partir du 30 décembre à 18 h UTC. Un relevé horaire laisse échapper des événements courts. La couverture se calcule sur les créneaux prévus, y compris les manquants. Le pilote reste séparé. Aucun résultat à 30 jours n’est disponible à la date de cette étude.

**Que donnerait un taux limité aux points renseignés ?** Parmi les 36 253 couples point-relevé exploitables au niveau du flux, 9 710 ont un état récent en service et 374 hors service. Un taux calculé sur ces seules déclarations donnerait 96,29 %, en ignorant 26 169 états indéterminés. Pour le parc entier, en tenant les déclarations récentes pour exactes, la proportion compatible avec les observations va de 26,78 % à 98,97 % selon l’état attribué aux inconnus. Ces [bornes](bornes23.csv) décrivent sept coupes, sans pondération par la durée. La huitième tentative a échoué et sort de ce calcul.

**Premier créneau de la campagne.** Le [fichier du 30 décembre à 18 h UTC](https://github.com/fraware/frontiere-interet-public/blob/da120566e6bf0df865b33a850be4e56274b2f27b/mesures/irve/2026-12-30/18.jsonl) a été enregistré directement puis contrôlé par la tâche horaire. Sur 5 179 points suivis, 1 390 sont déclarés en service, 57 hors service et 3 732 indéterminés selon la règle des 24 heures. Seuls 280 messages ont moins d’une heure. Parmi les 57 points hors service, 21 ont également toutes leurs prises renseignées hors service. Un créneau ne renseigne pas sur les 719 suivants.

## P0.1.22 · Montants de clôture

Le [registre québécois](clotures23.csv) isole 736 dossiers de 181 organismes, avec une clôture publiée en avril 2024, une attribution rapprochée et aucun avis de modification repéré dans les [sept archives](quebec21.csv). On compte 409 montants stables, 165 hausses et 162 baisses en dollars canadiens. Parmi les 501 fins datées de 2024, 274 montants sont stables. Cette sélection fournit des dossiers à examiner. Ni le règlement bancaire ni l’absence de contentieux ne sont prouvés. Ne pas agréger ces montants aux paiements français.

**Correction du périmètre.** Les fichiers de décembre 2023 sont dans un sous-dossier de l’archive. La lecture limitée à la racine en omettait 95 dossiers admissibles et conservait par erreur le dossier 1773297, révisé en décembre. Le calcul du cycle 23 remplace le total précédent de 642. Le cycle 21 reste reproductible avec son périmètre historique.

**Troisième pièce.** Le [rapprochement des dépenses additionnelles](depenses23.csv) trouve 48 lignes sur 39 dossiers par numéro SEAO et référence. Dans 30 dossiers, la somme explique exactement la variation du montant. Une chronologie est incompatible. Les 29 rapprochements restants comprennent sept dossiers avec attribution et fin en 2024 (1802902, 1809591, 1827258, 1832543, 1839732, 1842236, 1843398). Parmi les 194 contrats commencés et terminés en 2024, 133 présentent un montant stable. L’absence de dépense additionnelle publiée ne prouve ni l’absence de litige ni le paiement du solde.

## P0.3.15 · Ce que finance la collectivité

Les [onze fiches](collectivites23.csv) rapprochent le rapport de la chambre régionale des comptes, notamment les pages 74 et 75, et les tarifs. À Poligny, le Jura finance deux sauteuses et trois chariots. Les opérations de Belfort, Sens et Besançon documentent également un financement. L’écart indicatif de 6,19 € entre coût estimé et forfait de 3,81 € pour six lycées ne donne pas une charge exécutée. Les aides, effectifs réellement payés, dépenses immobilières et amortissements par site manquent pour ventiler les comptes. Les onze montants directs restent vides.

**Vauban à Belfort.** La fiche détaillée du rapport donne 9,60 € par repas, contre 9,50 € en annexe 6. Les six postes individualisés totalisent 3,96 €. À structure constante, le solde mixte personnel, investissements et autres postes passe de 5,64 à 5,54 €. Rapporté aux 61 220 repas déclarés, l’écart atteint 6 122 €. Le [calcul de sensibilité](vauban23.csv) borne le coût par équivalent temps plein uniquement sous l’hypothèse extrême que les cinq équivalents absorbent le solde entier. Le rapport attribue la charge de personnel aux collectivités de rattachement sans isoler ici la paie exécutée. Les deux valeurs sont conservées.

## P0.5.14 · Métiers techniques publics

Dans les seize partitions de Choisir le service public, 2 192 références concernent six métiers et trois versants. On écarte les références répétées dans tout le corpus. Sur 2 167 [références uniques](offres23.csv), 2 123 ont deux dates ordonnées. Les [quartiles](emploi23.csv) sont publiés à partir de vingt observations, dans neuf des dix-huit groupes. Pour le développement dans l’État, la durée médiane de publication est de 30 jours sur 319 fenêtres, avec une moitié centrale entre 30 et 33,5 jours. Les dates de prise de poste et les échecs restent inconnus. La probabilité du simulateur reste une hypothèse.

Une seconde lecture par l’index SQLite des 268 102 enregistrements (266 139 références) retrouve les 2 167 clés et métiers, les 2 123 durées et les 44 cas sans durée exploitable. Ce contrôle partage le corpus initial et ne garantit pas sa couverture nationale.

### Une mesure au stade des admissions

Les [rapports des jurys du ministère de l’Intérieur](concours23.csv) distinguent les concours de technicien des systèmes d’information et de communication de classe normale. Chaque numérateur correspond aux admis sur liste principale. Les candidats en liste complémentaire sont comptés séparément.

| Session | Interne, admis / postes | Externe, admis / postes |
|---|---:|---:|
| 2023 | 29 / 81 | 95 / 122 |
| 2025 | 13 / 28 | 43 / 43 |
| 2026 | 8 / 46 | 68 / 68 |

Les affectations locales changent. La série nationale seule donne respectivement 24/60, 13/27 et 5/41 en interne. En 2026, 38 des 46 postes internes ne sont pas couverts par la liste principale initiale. Un service qui compte sur le concours interne doit vérifier les possibilités de report et les nominations avant d’arrêter son calendrier. La session 2024 reste absente faute de tableau vérifié. Les 14 observations par voie et zone ne renseignent ni les reports entre voies, ni les désistements, ni les entrées en fonctions. Elles ne déterminent pas le risque de vacance d’une offre individuelle.

## P1.2.11 · Reprise technique

[Essais à cache vide](reprises23.csv) · [Nouvel essai Agréments](agrements23.csv). Node 22.16.0 est refusé par Agréments, qui déclare ^26.12.1. Avec Node 26.12.1 et PostgreSQL 18.7, les 44 tests passent en 158,33 secondes installation comprise. Les répertoires, caches et bases sont isolés sur un même hôte. Ces essais ne mesurent ni la reprise par une autre équipe ni la reproductibilité sur une machine indépendante.

Estime compile en mode production sous Node 22.16.0 et réussit les dix contrôles ciblés des fonctions numériques et des codes de département. Le temps mesuré est de 1 202,87 secondes, dont 977,91 de construction. Les essais concurrents sur l’hôte empêchent une comparaison de vitesse avec le cycle précédent.

Suite territoriale a compilé et importé les données d’essai, dont quatre organisations et trente opérateurs. Lors du premier essai, les six connexions à la page locale ont échoué (code 7). Le journal du serveur signale un démarrage en sept secondes, sans réponse HTTP vérifiée. Le chronomètre historique ne séparait pas la construction du contrôle en cas d’échec. On conserve leur somme de 912,11 secondes et un temps total de 1 331,53 secondes.

Au [second essai](relance23.csv), la même archive a passé la vérification de la page /partenaires en local après une première connexion refusée. Le total est de 339,82 secondes avec cache npm vierge. Le plafond de relances est passé de 5 à 45 et le répertoire temporaire a été déplacé sur un système de fichiers en mémoire. La charge de la machine a également changé. On ne peut attribuer le succès à un facteur isolé. Le module matomo-next a averti que Node 22 était en dehors de sa plage déclarée. Le résultat ne valide pas cette configuration pour la production.

## P1.3.11 · Contrôles publics

Pour 27 services, 17 adresses ont été testées. Douze lectures ont reçu un code 200 et cinq un code 503. Sur sept liens documentaires sélectionnés, six conduisent à une page dont le titre change et dont le contenu attendu est identifiable. Le parcours Grist reste indéterminé. Les [parcours](parcours23.csv) et [relevés](http23.csv) n’impliquent aucune saisie, authentification ou transaction. Une erreur HTTP isolée ne prouve pas une fermeture.

## P1.4.11 · Note d’arbitrage

Le [comparateur](arbitrage23.html) réunit les références, hypothèses et incertitudes de cinq postes. Il recalcule les bornes et les options les moins coûteuses sur 432 combinaisons, avec un prix externe commun aux options. Ces combinaisons ne sont pas pondérées. Un classement stable reste conditionnel aux bornes saisies. Imprimer la note avec les pièces qui manquent encore avant de décider.
