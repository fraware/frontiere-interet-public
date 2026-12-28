# Frontière · Programme de travail 2027

[Dernier bilan](../demande/ETUDE_10.md) · [Vérifier les contrats](../demande/SUITES_10.md) · [Interroger la base et préparer une veille](../demande/UTILISATION.md) · [Essais à conduire](PILOTES_10.md)

Version de travail du 28 décembre 2026 · [État initial du dépôt](https://github.com/fraware/frontiere-interet-public/tree/9b4e14c37c3f975ee12698bfd9a1793702e71967)

## Mandat

Accélérer l’apprentissage des institutions publiques. Pour chaque tâche étudiée, établir ce que l’équipe cherche à produire, qui sait le faire, comment cette compétence a été mobilisée et ce qui subsiste après un changement de personne, d’outil ou de prestataire.

L’Observatoire établit les faits. Les instruments aident à choisir une action. Les missions de l’Institut éprouvent les solutions et documentent leur transmission. Le résultat d’une mission, y compris un échec, doit enrichir le dossier d’origine quand sa diffusion est autorisée.

**Critère de priorité.** Quelle décision changerait si nous obtenions cette information ? Si la réponse reste vague, différer le développement. Retenir aussi les cas où l’enquête conclut qu’une intervention serait inutile.

## Registre de reprise

| État | Travail | Condition de sortie |
|---|---|---|
| Première version contrôlée | `P0.1` · [Quatre dossiers](CORRESPONDANCES.md) | [Contrôles et réserves](CONTROLE_P01.md) · [avis original et suites](AUDIT_P01.md) |
| Partiel | `P0.1.9` · [Rapprochements et contrats](../demande/CONTRATS.md) | Originaux, annexes et réception à obtenir |
| Première série complète | `P0.2.3` et `P0.3.3` · [25 problèmes](DECISIONS.md) et [cinq appariements](APPARIEMENTS.md) | Comparabilité à vérifier sur le terrain |
| Prototype testé localement | `P0.4.2` · [Interface](DIAGNOSTIC.md) | Première séance en service à conduire |
| Paramètres vérifiés | `P0.5.2` · [Cinq arbitrages](ARBITRAGES_VERIFIES.md) | Charges locales et devis à recueillir |
| Collecte documentaire | `P0.6` · [Observations professionnelles](OBSERVATIONS_PRO.md) et [double lecture](../evaluation/contre_enquete/README.md) | Retours directs et arbitrage extérieurs |
| Première fenêtre | `P1.1` · [Demande technologique publique](../demande/README.md) | Étendre les dates, mesurer les omissions et vérifier les suites |
| Série annuelle | `P1.1.1` à `P1.1.3` · [Douze mois](../demande/ANNEE.md) et `P0.1.10` · [Exécution](../demande/EXECUTION.md) | Revoir les prix discordants, obtenir réceptions et décisions de reconduction |
| Série descriptive | `P0.3.4` · [Dix paires](../demande/PAIRES.md) et `P1.2` · [Répertoire](../demande/competences.csv) | Vérifier les groupements et la disponibilité des équipes |
| Essais techniques | `P0.4.3` et `P0.5.3` · [Outils](OUTILS.md) | `P0.6.4` · [Séance extérieure à conduire](SEANCE.md) |

À chaque reprise, lire ce tableau et le dernier bilan. Vérifier les changements du dépôt depuis la référence du bilan. Reprendre le premier travail ouvert dont les dépendances sont satisfaites. Limiter le travail simultané à une livraison et une vérification indépendante. Un blocage externe laisse la production documentaire avancer.

## Premier cycle · Du 4 au 29 janvier 2027

Dates indicatives pour quatre semaines de travail. Aucun engagement de partenaire, effectif ou financement présumé. En cas de disponibilité réduite, diminuer le nombre de cas avant de réduire la vérification.

| Période | Travail dans le dépôt | Vérification attendue |
|---|---|---|
| 4–5 janvier | Inventorier objets, identifiants, scripts, tests et sorties. Comparer le [modèle 0.2](MODELE_DONNEES_V0.2.md), les [tâches](../capacites/taches.csv), les [lectures](../capacites/releve/lectures.csv) et les [six marchés](SIX_CAS_PILOTES_BOAMP_2026-10.md). | Pour chaque champ, indiquer la source de référence, les manques, les divergences et les transformations nécessaires. |
| 6–8 janvier | Construire les relations des quatre dossiers. Produire une vue lisible et un export à partir des mêmes données. | Détecter identifiant inconnu, doublon, date imprécise transformée en jour exact, pièce commune comptée deux fois et relation sans justification. |
| 11–15 janvier | Rédiger les quatre fiches. Examiner les pièces primaires et chercher une explication concurrente par dossier. Conserver les recherches infructueuses. | Toute affirmation déterminante renvoie à une pièce localisée ou porte explicitement le statut d’hypothèse. Retirer une pièce doit permettre d’identifier les conclusions à revoir. |
| 18–22 janvier | Préparer trois exercices, leurs réponses de référence, les documents à remettre et les erreurs critiques. Tester la lecture sur papier avant tout développement d’interface. | Séparer l’essai interne de la lecture indépendante. Conserver les désaccords et les décisions indéterminées. |
| 25–29 janvier | Reproduire les sorties dans un environnement propre, corriger, publier un bilan de travail et décider du cycle suivant. | Lister les contrôles exécutés, les utilisateurs effectivement rencontrés, les résultats manquants et les raisons de poursuivre, modifier ou arrêter chaque piste. |

### Trois décisions pour éprouver les quatre dossiers

| Destinataire | Décision proposée | Pièce ou épreuve décisive | Erreur critique |
|---|---|---|---|
| Direction de régie · FAC et TEL | Quelles opérations éprouver avant de reprendre une chaîne de facturation ? | Traiter un changement de tarif à partir d’index validés, puis rejouer séparément une interruption des flux de télérelève sur données témoins. | Déduire de la mise en service du logiciel la maîtrise de toute la chaîne ou une dépendance actuelle. |
| Responsable de politique publique · FCR | Quelle preuve demander avant de considérer la simulation rétablie ? | Faire traiter un plan de comptes inédit et rapprocher les résultats d’une référence indépendante. Accepter une autre méthode si elle satisfait les critères. | Clore la difficulté à la date d’une audition ou d’un recrutement. |
| Entrepreneur et acheteur · SGDSN | Faut-il investir dans une offre récurrente d’évaluation de systèmes d’IA ? | Examiner le dossier de consultation, l’attribution éventuelle, la nécessité d’indépendance et les achats ultérieurs. Chercher un deuxième acheteur distinct. | Transformer un avis isolé en preuve de pénurie ou de demande récurrente. |

FAC et TEL sont deux tâches complémentaires d’une même régie. Elles ne constituent pas deux réplications indépendantes. Les exercices décrivent des décisions possibles. Aucun mandat de ces organismes n’est présumé.

## Règles communes aux dix développements

Conserver les identifiants existants. Une relation indique les objets reliés, son sens, la période concernée, la date de connaissance, la pièce, le passage, le statut de preuve et l’éventuelle contradiction. Une correction conserve l’état antérieur. Distinguer une source première de ses reprises. Le même fait alimente les différentes vues.

Chaque fiche tient sur une première page avec annexes. Indiquer le destinataire, la décision, les options dont le maintien de la situation, les faits datés, les explications concurrentes, les conséquences attendues, la donnée qui ferait changer d’avis et la prochaine vérification. Rendre explicites les conditions de transposition.

Appliquer les [règles de décision](REGLES_DECISION.md), le [plan des sources](PLAN_SOURCES_PUBLIQUES.md), les [conditions de réutilisation](../REUTILISATION.md) et les [règles de sécurité](../SECURITE.md). Les diagnostics particuliers restent locaux. Aucun classement général des administrations. Aucune valeur nulle imputée à une observation absente.

## Ordre de réalisation

Les volumes ci-dessous sont des cibles cumulatives de travail. Chaque bilan sépare les pistes repérées, les dossiers instruits, les conclusions corroborées, les cas écartés et les inconnues. L’atteinte d’un volume ne vaut jamais validation.

### `P0` · Établir la valeur sur des décisions réelles — premier trimestre

| Référence | Livrable et dépendance | Critère de réception |
|---|---|---|
| `P0.1` | Correspondance des données et contrôles du premier cycle | Quatre dossiers reproductibles, provenance et limites conservées dans chaque vue. |
| `P0.2` | Bibliothèque interrogeable de 25 problèmes après `P0.1` | Recherche par tâche, institution, période et territoire. Retrouver la persistance éventuelle du problème au fil de plusieurs achats et les cas résolus. |
| `P0.3` | 20 précédents reliés aux problèmes après `P0.1` | Critères de comparaison fixés avant sélection, différences explicites, cas écartés justifiés et suite datée ou inconnue. |
| `P0.4` | Diagnostic de continuité hors ligne après essai papier | Reprendre le [calcul de relève](../capacites/releve/README.md). Vérifier sur cas synthétiques la concordance des résultats, les séries incomplètes, l’absence de transmission réseau et l’effacement local. |
| `P0.5` | Cinq notes d’arbitrage après `P0.2` et `P0.3` sur premiers cas | Aux trois exercices ajouter mutualisation d’une expertise et décision de prolonger une expérimentation. Montrer les coûts connus, conditions de réversibilité et incertitudes pour chaque option. |
| `P0.6` | Relecture et terrain, lancés dès janvier | Appliquer la [double lecture des 45 événements](../evaluation/PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md). Suivre séparément les neuf tâches du [protocole de relève](../capacites/PROTOCOLE.md), les refus et les absences de réponse. |

**Passage aux extensions.** Pour chaque usage à étendre, obtenir un essai par un professionnel extérieur à la conception, documenter sa décision et corriger toute erreur critique avant réessai. Un essai établit la faisabilité locale. Si l’accès au terrain manque, poursuivre la vérification des pièces et maintenir l’usage au stade expérimental. Les suivis de relève jusqu’à J210 continuent indépendamment des échéances trimestrielles.

### `P1` · Étendre les usages éprouvés — deuxième et troisième trimestres

| Référence | Développement | Première vérification avant extension |
|---|---|---|
| `P1.1` | Demande technologique publique dans cinq secteurs après `P0.2` | Commencer par l’évaluation de l’IA. Dédoublonner procédures, lots et titulaires. Séparer estimations, plafonds, attributions et paiements. Documenter couverture et exclusions avant comparaison. |
| `P1.2` | Recherche des compétences après `P0.1` et `P0.3` | Pour un besoin, montrer mission déclarée, réalisation attestée et disponibilité confirmée séparément. Comparer les résultats à la recherche actuelle sur un lot réservé. |
| `P1.3` | Suivi de 50 expérimentations après `P0.3` | Définir la cohorte avant de rechercher le devenir. Distinguer maintien, généralisation, transfert, transformation, abandon et suivi inconnu. |
| `P1.4` | Données ouvertes après stabilisation des identifiants | Livrer CSV, JSON, Parquet, DuckDB, requêtes SQL et exemples Python et R. Faire reproduire un chiffre en moins de quinze minutes par un nouvel utilisateur. Ouvrir une interface de programmation versionnée si l’usage récurrent est établi. |
| `P1.5` | Veille personnalisée après deux éditions comparables | Enregistrer une recherche et générer un flux RSS. Tester ajout, correction, retrait, republication identique et changement de conclusion. Chaque alerte indique la pièce nouvelle et son incidence. |

### `P2` · Mesurer les effets et la portée — quatrième trimestre et au-delà

| Référence | Développement | Décision de poursuite |
|---|---|---|
| `P2.1` | Exécution de dix politiques après `P1.3` | Reconstituer d’abord une chaîne de la décision au maintien de l’usage. Conserver les étapes manquantes et distinguer date du fait et date de publication. |
| `P2.2` | Évaluation comparative de Frontière, préparée dès janvier | Étendre les usages améliorant la qualité des décisions ou réduisant le temps à qualité comparable. Publier aussi les effets défavorables et les résultats incertains. |
| `P2.3` | Comparaison européenne après `P2.1` | Essayer une tâche dans deux pays. Vérifier responsabilités, périmètres, périodes et couverture documentaire. Renoncer au classement si les unités diffèrent. |

**Diffusion.** À chaque édition, sélectionner dans le registre les problèmes dont une nouvelle pièce change l’interprétation. Publier une synthèse « Les problèmes publics à résoudre » avec dossiers clos, inconnues et moyens de contribuer. Réutiliser les mêmes données pour le site, les notes et les téléchargements.

## Mesurer la contribution de Frontière

Dès les premiers essais, conserver séparément la décision envisagée avant consultation, la décision après consultation, la pièce déterminante et le résultat à échéance convenue. Une décision maintenue et mieux justifiée compte comme observation. Un changement d’avis ne prouve pas une amélioration.

Pour `P2.2`, réserver des dossiers inédits. Fixer avant recrutement le résultat principal, la différence utile, la taille nécessaire et les règles de traitement des abandons. Répartir aléatoirement les participants par métier et expérience entre outils habituels seuls et outils habituels avec Frontière. Même temps disponible et mêmes consignes. Faire apprécier les productions anonymisées par deux lecteurs ignorant le groupe.

- Mesure principale proposée — proportion de réponses justifiées par les pièces et exemptes d’erreur critique selon une grille arrêtée avant l’essai.
- Mesures complémentaires — temps, qualité des précédents, reconnaissance des inconnues, coût d’entretien et confirmation ultérieure par le destinataire.
- Publier effectifs, exclusions, désaccords, intervalles d’incertitude et résultats par tâche. Tenir compte des réponses répétées par personne et par cas. Un pilote trop petit reste descriptif.

## Responsabilités et cadence

| Rôle à pourvoir | Responsabilité | Trace attendue |
|---|---|---|
| Direction scientifique | Priorités, périmètre, décision de diffusion | Arbitrage mensuel motivé |
| Équipe de recherche et de développement | Sources, fiches, logiciel, tests et reproduction | Version, commandes, résultats et limites |
| Lecteurs indépendants | Vérification des pièces et contestation des inférences | Avis séparés avant rapprochement |
| Service partenaire | Épreuves autorisées, référence de réussite et suivi | Résultat local et seul bilan autorisé à la diffusion |

À chaque séance, mettre à jour le registre de reprise. Chaque semaine de travail, examiner une décision et ses pièces. Chaque mois, décider quels travaux poursuivre, corriger ou suspendre. Chaque trimestre, confronter les résultats aux critères de passage. Toute nouvelle priorité indique le travail qu’elle déplace et le fait qui motive ce changement.

### Bilan à compléter à chaque livraison

- Date, référence du dépôt et identifiant du chantier.
- Utilisateur, décision, état de départ et résultat attendu.
- Livrable, sources, contrôles exécutés et résultat obtenu.
- Relecture indépendante, essai professionnel et suivi, chacun avec son propre statut.
- Incertitudes, dépendances externes, correction ou arrêt éventuel.
- Prochaine action vérifiable et responsable à confirmer.

**Point de départ du 27 décembre 2026.** Programme rédigé. Première action ouverte — dresser la table de correspondance `P0.1` pour FAC, TEL, FCR et 26-77392. Aucun résultat de terrain attribué à ce programme.


**Bilan `P0.1` du 27 décembre 2026.** Vue documentaire et export communs sur quatre dossiers, contrôles ciblés et relecture des six pièces de FAC, TEL et FCR. La première lecture de l’avis reposait sur une reproduction. Voir la mise à jour ci-dessous. Aucune relecture humaine indépendante ni épreuve réelle. Prochaine action `P0.2` et `P0.3` — instruire la reprise de facturation, distinguer la télérelève et chercher un précédent extérieur comparable avant de proposer un arbitrage.

**Bilan `P0.1.1` à `P0.1.3` du 27 décembre 2026.** [Audit des sources](AUDIT_P01.md) et [registre complet](FILIATION.md). Avis original consulté. Le calendrier de PLACE a changé. Attribution et éventuelle récurrence à établir. Correspondances établies pour les 145 observations. Les six tâches à producteurs disjoints dans le périmètre des citations demandent une vérification des informateurs. Maintenir `P0.6` ouvert.

**Bilan du 27 décembre 2026 après 2dab6c8.** [Quinze décisions](DECISIONS.md), dont dix nouveaux dossiers reliés au corpus. [Preuves et limites](PREUVES.md). P05 récupéré. P06, P54 et suites contractuelles restent ouverts. [Diagnostic](DIAGNOSTIC.md) éprouvé sur données fictives et [trois arbitrages](ARBITRAGES.md) à recalibrer localement. Aucune validation professionnelle ou extérieure. Prochaine étape pour le dépositaire à désigner, recevoir deux lectures gelées. Pour le service partenaire, fixer les critères du premier essai avant tirage.

**Bilan du 28 décembre 2026 après b08a534.** Les cinq domaines d’achat sont étudiés dans une fenêtre de 60 journées. Les 25 éditions mensuelles de données essentielles servent au rapprochement ciblé. Leurs volumes ne sont pas des nombres de contrats distincts. Trois témoignages publics et aucun essai professionnel direct. Priorité au responsable de terrain pour l’épreuve de relève et au dépositaire pour les deux lectures. Aucun mandat externe engagé.

**Bilan du 28 décembre 2026 après afc1129.** 365 journées contrôlées et 402 extraits BOAMP examinés. Le rapprochement révèle notamment deux prix publiés pour le véhicule sarthois. Les dix paires numériques décrivent les offres reçues. La comparabilité des transferts reste ouverte. Diagnostic et simulation éprouvés localement. Douze références de réalisations, aucune disponibilité confirmée. Aucune séance professionnelle effectuée. La prochaine décision revient au service volontaire qui désignera la tâche et autorisera la séance. La vérification documentaire continue avec le détail du prix signé et les actes de réception.

**Bilan du 28 décembre 2026 après 1bbdc7e.** `P0.1.11` et `P1.1.5`, première reconduction repérée dans les déclarations, actes de réception et prix du véhicule en attente. `P0.3.5`, quinze paires initiales et cinq complémentaires. `P0.4.4` et `P0.6.5`, trois services pressentis et aucun essai extérieur. `P0.5.4`, simulation intégrant transition, appui et risque de perte de compétence. `P1.1.4`, 150 avis hors filtre relus en interne. `P1.2.1` et `P1.3.1`, 115 références qualifiées et 50 trajectoires documentaires. `P1.4.1` et `P1.5.1`, exports contrôlés et veille locale par différences entre éditions. Priorités de terrain, engager les lecteurs indépendants et les services volontaires puis vérifier une réception sur pièce.
