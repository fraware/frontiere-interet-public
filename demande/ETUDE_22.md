# Frontière · Cycle 22

30 décembre 2026 · [Comparer trois organisations](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/hybride22.html) · [Étude précédente](ETUDE_21.md) · [Reproduire les calculs](REPRODUIRE_22.md)

## Décisions proposées

Pour la veille commerciale, afficher le dernier marché et les pièces de son attribution. Réserver les dates calculées à la recherche. Même en élargissant la définition d’un retour, la règle de calendrier retrouve moins de huit publications dans la fenêtre visée pour mille alertes émises.

Pour le pilotage des bornes, afficher la fraîcheur des données avant tout classement. Dans trois des six réseaux étudiés, aucun des points n’a de message vieux de 24 heures ou moins au dernier relevé. Une comparaison des prestataires sur cette base confondrait la qualité du flux et celle du service.

Pour l’acheteur, demander des prix séparés pour la transition, le maintien en interne et le contrat résiduel. Le comparateur indique à partir de quel prix la reprise devient moins coûteuse, à niveau de service supposé égal.

## P2.9 · À quel moment un point de recharge revient-il en service ?

[Parcs](parcs22.csv) · [Relevés horodatés](releves22.csv) · [Journal différentiel](etats22.csv) · [États par réseau](disponibilite22.csv) · [Fraîcheur](fraicheur22.csv) · [Épisodes](episodes22.csv) · [Stations](stations22.csv)

Les 22 captures de la [consolidation nationale](https://doc.transport.data.gouv.fr/type-donnees/infrastructures-de-recharge-de-vehicules-electriques-irve/donnees-dynamiques) couvrent le 30 décembre de 14 h 29 min 57 s à 14 h 51 min 03 s UTC, entre fins de téléchargement. Les 5 179 identifiants du fichier statique donnent 113 938 observations potentielles. Chaque réseau est délimité par le préfixe et le SIREN de l’aménageur. Le choix est raisonné. Le périmètre du Calvados retrouve les 1 122 identifiants antérieurs. Deux opérateurs figurent dans le périmètre FRS49. Les anciennes collectes restent séparées.

| Réseau | Parc | Absents au dernier relevé | Messages de 24 h ou moins | En service parmi ces messages | Hors service parmi ces messages |
|---|---:|---:|---:|---:|---:|
| Calvados, FRS14 | 1 122 | 0 | 546 | 529 | 17 |
| Maine-et-Loire, FRS49 | 785 | 124 | 396 | 396 | 0 |
| Yonne, FRBFC | 686 | 21 | 567 | 489 | 38 |
| Ecocharge77, FRS77 | 668 | 4 | 0 | 0 | 0 |
| SEY78, FRY03 | 692 | 0 | 0 | 0 | 0 |
| La borne bleue, FRSIP | 1 226 | 15 | 0 | 0 | 0 |

À la dernière capture, 47 messages ont au plus cinq minutes, 309 au plus une heure et 1 509 au plus un jour. Parmi ces derniers, 40 ont un autre état. Les bornes dans le fichier de fraîcheur supposent exacts les états récents classés et attribuent successivement tous les indéterminés aux deux extrêmes. Un ancien message peut correspondre à un état inchangé. Un point en service peut être occupé.

Sur 144 points déjà hors service au départ, sept reviennent en service pendant le suivi. Leur heure de sortie est inconnue. Les 20 nouvelles sorties publiées concernent 15 points de 12 stations. Elles forment 17 couples station et relevé, dont deux regroupent respectivement trois et deux points. Parmi ces 20 sorties, 16 ont un retour visible sur 11 points, quatre restent ouvertes. Sur les 16 séquences complètes, l’écart médian entre horodatages des messages vaut 121,78 secondes et celui entre captures 120,25 secondes. Pour FRBFCEVDRSC2, ces écarts sont de 100 et 300 secondes. Le flux peut diffuser tardivement un état.

Ces durées décrivent les séquences closes durant une courte observation, qui favorise les épisodes brefs. Les transitions intermédiaires peuvent échapper au relevé. Aucun ticket d’intervention ni essai de charge ne confirme la cause du signal. Aucun effet d’un changement de titulaire ne peut en être déduit.

## P1.1.27 · De la consultation au titulaire

[54 paires d’origine](perimetres21.csv) · [Pistes](pistes22.csv) · [Décisions par pièce](decisions22.csv) · [108 périmètres](territoires22.csv) · [Neuf comparaisons](appariements22.csv)

Les 108 avis ont été rapprochés de leurs empreintes antérieures. Le premier passage trouve 115 couples candidats dans les archives sans date limite, entre 7 et 550 jours, par mots communs et acheteur ou objet identique. Un second passage interroge directement les références inverses du [BOAMP](https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/). Après union, 116 couples sont instruits. La décision exige une référence explicite à l’avis initial, une attribution postérieure et une publication au plus tard le 30 septembre 2026. La ressemblance seule ne suffit jamais.

Sur 32 résultats reliés, une procédure est sans suite. Les 31 autres indiquent des noms dans 19 champs publiés, cinq chaînes de lots et sept passages textuels. Neuf paires sont renseignées aux deux dates. Trois reprennent le même nom à la casse près, deux indiquent des noms différents et quatre demandent une vérification d’abréviation, d’orthographe ou de composition. Les 45 autres paires restent indéterminées au moins d’un côté. Un changement de nom ne prouve pas une substitution d’entreprise.

- À GrandSoissons, [SATER](https://www.boamp.fr/pages/avis/?q=idweb:21-13037) puis [NCA](https://www.boamp.fr/pages/avis/?q=idweb:22-106749) figurent pour des contrôles de réseaux. Les bons de commande déterminent les tronçons à traiter.
- À Viroflay, [VIOLA](https://www.boamp.fr/pages/avis/?q=idweb:20-159061) puis [Seip Île-de-France](https://www.boamp.fr/pages/avis/?q=idweb:25-2882) apparaissent. La continuité du parc demeure à documenter.
- À Limoges, la [procédure sans suite](https://www.boamp.fr/pages/avis/?q=idweb:21-37804) précède [l’attribution](https://www.boamp.fr/pages/avis/?q=idweb:22-38296). Compter cette séquence comme un changement de titulaire serait une erreur.

106 avis livrent un champ de lieu ou de quantité. Une adresse, un code géographique ou un plafond financier ne constitue pas un inventaire physique. Les neuf comparaisons restent documentaires.

## P1.1.28 · Que vaut une alerte sur l’ensemble des séries ?

[Calendriers et résultats](previsions22.csv) · [Pièces de retour](retours22.csv) · [Scores](scores22.csv) · [Durées filtrées](filtre22.csv) · [Scores filtrés](scores_filtres22.csv)

Les 2 557 journées du 1er octobre 2019 au 30 septembre 2026 livrent 57 754 lignes après présélection lexicale. Chaque série débute par le premier avis admissible, publié au plus tard le 31 mars 2022. Le critère principal est le premier appel ultérieur au même acheteur et objet normalisés, entre 270 et 1 643 jours inclus, avec date de réponse postérieure à la publication. Il mesure une réapparition textuelle. Une reformulation, un achat hors BOAMP ou un changement d’acheteur peuvent lui échapper. Le premier avis du corpus peut lui-même succéder à une consultation plus ancienne.

| Règle à ±90 jours | Alertes | Bien datées | Hors délai | Sans retour observé | Précision | Rappel |
|---|---:|---:|---:|---:|---:|---:|
| 36 mois | 3 653 | 21 | 68 | 3 564 | 0,57 % | 23,60 % |
| Durée du cycle 21 ou 36 mois | 3 653 | 22 | 67 | 3 564 | 0,60 % | 24,72 % |
| Durée du cycle 21 seule | 1 258 | 14 | 40 | 1 204 | 1,11 % | 15,73 % |
| Durée stricte seule | 1 147 | 11 | 36 | 1 100 | 0,96 % | 12,36 % |

La précision divise les succès par les alertes, le rappel par les 89 retours. Sans alerte, le rappel vaut zéro et la précision est indéfinie. Sur les 89 retours, les deux premières règles réussissent ensemble 11 fois. La règle mixte gagne 11 cas et en perd 10. Les gains nets par année initiale de 2019 à 2022 sont −1, 0, +2 et 0. Le cycle 21 choisissait le maximum de 12 à 48 mois dans des champs incluant lots et options. Deux avis présentent même une durée de validité d’offre admissible. En exigeant une durée unique dans l’objet ou l’accord-cadre, avec repli à 36 mois, le score revient à 21. Les règles sont évaluées rétrospectivement sur un corpus déjà exploré.

### Une rupture de couverture modifie le dénominateur des retours

[Couverture mensuelle](couverture22.csv) · [96 exclusions](omissions22.csv) · [35 appels](candidats22.csv) · [Sensibilité](sensibilite22.csv)

Au premier trimestre 2022, seules 123 lignes sur 2 184 présélectionnées renseignent une date limite future. Parmi les 96 correspondances écartées sur toute la période, 61 sont des attributions et 35 des appels d’offres. Pour 18 de ces derniers, une date future apparaît dans RECEPT_OFFRES. À origines constantes, leur réintégration porte le nombre de séries avec retour à 101 et les succès de la règle mixte à 24. En acceptant les 35 appels, on obtient 116 retours et 28 succès. Certains avis concernent une série déjà positive. Le champ de fin de diffusion n’est jamais utilisé comme date de réponse.

Cette correction ne récupère pas les origines manquantes. La méthode SQL indépendante reproduit le décompte principal et les identifiants. Les notices complètes confirment dates, intitulés normalisés, acheteurs et nature pour les 3 653 départs et les 89 retours. Ces contrôles reposent tous sur la même source administrative.

## P1.1.26 · Quelle personne morale achetait à la date du marché ?

[Organismes par ligne](organismes22.csv) · [Unités légales et sources](unites22.csv) · [Données d’origine](acheteurs21.csv)

Les 189 lignes ont été confrontées aux empreintes des avis et décomposées en 280 mentions d’organismes, répétitions comprises. Les 167 propositions antérieures correspondent à 69 SIREN dont le contrôle arithmétique, la dénomination conservée et la chronologie concordent. Dans 152 cas, au moins une commune ou un code postal correspond au siège. Les 15 autres demandent une vérification d’établissement. La concordance avec le même registre n’est pas une preuve indépendante de signature.

Les 20 lignes de groupement conservent chacune leurs membres. Sur l’ensemble des 280 mentions, 279 disposent d’une piste, pour 102 unités distinctes. Les rapprochements supplémentaires résultent d’une lecture nominative et territoriale. Leur statut reste celui de candidats.

- Pour le SDE 24 de 2024, [l’ancienne unité](https://recherche-entreprises.api.gouv.fr/search?q=252401476) a fermé le 4 mai 2026. La [nouvelle](https://recherche-entreprises.api.gouv.fr/search?q=105217285), créée le même jour, aurait introduit un anachronisme.
- L’[hôpital Saint-Louis d’Ax-les-Thermes](https://www.ght09.fr/chsl/) est distinct de son homonyme d’Ornans. Le code postal de La Rochelle distingue la Charente-Maritime de la Haute-Saône.
- [NEOMA](https://neoma-bs.fr/mentions-legales) indique une unité candidate pour le campus de Reims. Le libellé [Hôpitaux de Provence](https://fr.ap-hm.fr/site/hopitaux-de-provence) désigne un groupement. Aucune personne morale unique ne lui est affectée.

## P0.1.21 · Dix affaires, plusieurs degrés de preuve

Le [registre des décisions](paiements22.csv) donne les références, les liens vers les textes, les flux et leurs limites. Les valeurs sont en centimes. Une date vide indique que la date du versement n’est pas retenue. Les montants HT et TTC restent séparés. Les décisions relatent des faits de paiement sans fournir systématiquement les justificatifs bancaires originaux.

- **SIMOUV, 22DA01059.** Le virement de 3 783 261,60 € du 26 novembre 2014 et la restitution de 380 753,74 € du 10 mars 2015 totalisent 4 164 015,34 €. La levée des réserves a été signée le 12 janvier 2015. La cour décrit un extrait bancaire pour le premier versement. Le rapprochement porte sur le solde.
- **Baincthun, 20DA00174.** Un mandat de 80 114,89 € et un titre de recettes de 18 490,45 € expliquent les 61 624,44 € reçus. La révision de prix est distincte.
- **Pont-Audemer, 16DA01568.** Sur 67 126,29 €, 43 754,67 € sont versés et 23 371,62 € restent dus selon la cour. L’encaissement ultérieur est inconnu.
- **Chevreuse, 14VE02750.** Le mandat du 13 octobre 2008 et le versement du 28 octobre sont distingués. En Île-de-France, 22PA02966 détaille des paiements séparés à Sicra et à un sous-traitant.

Les deux résiliations, le décompte judiciaire d’Argonay et deux cumuls d’acomptes ferroviaires servent à tester les exclusions. La cible de dix décomptes définitifs avec paiements individualisés reste ouverte. La sélection contentieuse ne mesure pas la fréquence des difficultés de paiement.

## P0.3.14 · Les charges de onze établissements

[Réconciliation](couts22.csv) · [Charges connues](charges21.csv) · [Chambre régionale des comptes, rapport 26 ROD2-18](https://program-evaluation.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf)

Les références de la page 64, des fiches individuelles et de l’annexe 6 ne sont pas interchangeables. Six moyennes de la synthèse diffèrent de celles de l’annexe 6. À Besançon, la synthèse reprend 2,99 € pour les denrées alors que la fiche donne ce chiffre pour l’ensemble des charges de l’établissement et 2,95 € pour les denrées. L’annexe donne 3,23 €. À Belfort, la fiche isole 0,45 € de viabilisation et regroupe personnel et investissements avec d’autres coûts dans 5,64 €.

À quantités et périmètre constants, le fichier calcule le stock initial moins le stock final nécessaire pour expliquer la moyenne de l’annexe, si la consommation égale les achats augmentés de cette différence. L’arrondi au centime est pris en compte. À Autun, il faudrait une hausse des stocks de 2 545,94 à 3 226,75 €. C’est une condition arithmétique. Aucun inventaire ne l’atteste. Les cinq écarts demeurent et le coût complet nécessite encore les paies affectées, les consommations et les tableaux d’amortissement des collectivités.

## P0.5.13 · Recrutement

[19 lignes de référence](emploi22.csv) · [France Travail, enquête 2025](https://statistiques.francetravail.org/offres/offrespub/228438) · [Tableau 1 et graphique 5](https://images.pr-rooms.com/Handlers/HTFile.ashx?FZD=fmKKT8%2FJrwYpgQdvkX6t%2Fg%3D%3D)

Pour les agents de maîtrise, techniciens et cadres, la médiane parmi les offres pourvues est de 61 jours. Les abandons faute de candidat représentent 6,3 % des offres du champ. Pour les établissements de 1 à 9 salariés, ces valeurs sont de 51 jours et 6,4 %. Les dénominateurs diffèrent selon l’indicateur. Les cellules vides conservent les regroupements absents ou non significatifs. Ces marges ne permettent pas d’estimer la probabilité d’échec d’un recrutement informatique dans une administration déterminée. Le simulateur laisse le risque modifiable.

## P1.2.10 et P1.3.10 · Reprendre un logiciel et vérifier un service

[Chronométrages et empreintes des journaux](essais22.csv) · [Réponses HTTP](services22.csv) · [Historique et déploiement](deploiements22.csv)

Deux passages en ordre inverse, dans des répertoires neufs avec cache npm vierge, ont abouti pour les trois composants. Les temps comprennent préparation, installation et contrôles. Les dépendances système et les archives sources étaient disponibles.

| Composant | Premier passage | Second passage | Contrôle final |
|---|---:|---:|---|
| Agréments | 104,88 s | 75,58 s | Migrations et 44 tests |
| Estime | 405,52 s | 365,49 s | Compilation et 10 contrôles ciblés |
| Suite territoriale | 232,64 s | 293,63 s | Base d’exemple et réponse de la page partenaires |

La hausse pour Suite territoriale provient principalement de l’installation, passée de 120,57 à 179,99 secondes. Deux répétitions ne déterminent ni la distribution des délais ni la cause d’un arrêt antérieur par signal. Le temps de prise en main humaine, la remise en production et la reprise de données réelles restent hors mesure.

Sur 27 services, 17 ont une adresse publique répertoriée. Dix renvoient une réponse 200 avec titre et sept une réponse 503 depuis le point d’observation. Les pages statistiques sont comptées séparément. Les 22 captures historiques et les neuf fenêtres de révision attribuables restent distinctes des quatre fenêtres de dépôt partagé. Les six interrogations des interfaces de déploiement, dont deux pour un même dépôt, ont reçu un code 401. Aucun déploiement de production ni fonctionnement de bout en bout n’est confirmé par ces contrôles.

## P1.4.10 · Arbitrage local

[Comparateur en ligne](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/hybride22.html) · [Page autonome avec son fichier de calcul voisin](hybride22.html) · [Calcul](hybride22.js)

Chaque stratégie de reprise a son propre coût initial irréversible, ses délais, son équipe, son maintien et son risque. La stratégie hybride ajoute un prix résiduel indépendant. Le coût attendu est le coût externe de référence augmenté des frais initiaux et, en cas de réussite, des nouvelles charges diminuées des paiements externes évités après chevauchement. À risque de 100 % ou sans mois externe économisé, aucun seuil fini n’est proposé. Ce calcul suppose des prestations équivalentes. Il ne chiffre ni les dommages d’une interruption ni la valeur future des compétences. Les montants d’ouverture sont fictifs.
