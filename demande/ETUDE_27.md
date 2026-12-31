# Cycle 27 • Quand faut-il poursuivre l’enquête ?

31 décembre 2026 · [Comparateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage27.html) · [Vérifications et sources](REPRODUIRE_27.md) · [Registre prospectif inchangé](PROTOCOLE_26.md)

**Pour l’acheteur**, commander d’abord l’étude dont les résultats peuvent dispenser de la suivante. **Pour le fournisseur**, vérifier le lieu et l’allotissement avant d’engager les frais d’une réponse. **Pour l’exploitant**, contrôler la chaîne de transmission avant d’interpréter un indicateur de disponibilité.

## P2.14 • Six lectures sur dix-huit créneaux commencés

Au 31 décembre à 11 h 33 UTC, la [série](campagne27.csv) contient six lectures valides sur 18 créneaux commencés, dont le dernier est encore ouvert. Douze créneaux restent absents. Aucune interpolation. La plus longue séquence sans créneau absent comporte deux lectures. L’interruption du suivi ne dit rien du fonctionnement des bornes pendant cette période.

| Lecture UTC | Messages de moins d’une heure | Dont points déclarés hors service |
|---|---:|---:|
| 30 décembre, 18 h 00 | 280 | 16 |
| 19 h 01 | 233 | 13 |
| 22 h 38 | 92 | 6 |
| 23 h 05 | 77 | 7 |
| 31 décembre, 01 h 06 | 40 | 5 |
| 11 h 33 | 376 | 11 |

La dernière ligne provient d’une [lecture manuelle archivée](https://github.com/fraware/frontiere-interet-public/commit/8107b637ba6f78bcbe3408f025e6d942acf7de89). Seuls 7,26 % des 5 179 points avaient un message récent. Ne pas extrapoler les 11 déclarations aux autres points. Aucune panne physique ni reprise du service n’est prouvée.

La collecte horaire a été réactivée. Le [contrôle GitHub indépendant](../.github/workflows/controle-veille.yml) relit les six dernières heures closes à chaque passage, nominalement quatre fois par jour. Il échoue si un fichier manque, contient une erreur, porte un horaire incompatible ou décrit un autre parc. Un flux sans message récent produit un avertissement. Il contrôle la collecte depuis une seconde infrastructure, sans disposer d’une seconde source physique. Un retard du contrôleur peut laisser des créneaux hors de sa fenêtre. Les empreintes identifient les lectures, sans permettre de recréer les flux disparus.

## P1.1.41 • Deux rapprochements prioritaires sur 318

Les 468 réponses de la DILA ont été téléchargées de nouveau. Toutes leurs empreintes canoniques correspondent au cycle 26. Les [périmètres](perimetres27.csv) comparent les codes de prestation, les lieux d’exécution, les lots, les familles d’activité et l’unité légale. L’adresse de l’acheteur n’est jamais utilisée comme lieu d’intervention.

Dans les [avis seuls](paires27.csv), aucune paire ne fournit ici un SIREN exploitable des deux côtés. Le [recoupement](unites27.csv) utilise les communes et des notifications candidates. Il renseigne 276 avis, dont 192 avec identifiant directement exploitable, et permet de comparer l’identité dans 85 paires. [Résultats détaillés](convergences27.csv) sur les cinq dimensions :

| Lecture | Paires | Décision proposée |
|---|---:|---|
| Au moins un écart explicite | 231 | Examiner l’écart de rédaction, d’étendue ou de classement |
| Pas d’écart détecté, information incomplète | 85 | Rechercher la pièce manquante |
| Concordance des cinq critères | 2 | Examiner en priorité les actes et dates d’exécution |

- **Saint-Raphaël**, [19-168715](https://www.boamp.fr/pages/avis/?q=idweb:19-168715) et [22-129297](https://www.boamp.fr/pages/avis/?q=idweb:22-129297). Débouchage et curage des réseaux. Le SIREN 218301182 concorde avec le référentiel communal, la notification candidate initiale et le nouvel avis. Le lieu couvre la commune, sans inventaire des canalisations.
- **Bourg-en-Bresse**, [20-146861](https://www.boamp.fr/pages/avis/?q=idweb:20-146861) et [22-143259](https://www.boamp.fr/pages/avis/?q=idweb:22-143259). Fourniture de lampes au dépôt de la rue Jean-Gutenberg. Le SIREN 210100533 est proposé pour l’origine à partir du nom communal et du département. Le nouvel avis le publie. Le dépôt commun ne garantit pas des équipements identiques.

Ces deux rapprochements indiquent une récurrence fonctionnelle plausible. Aucun ne démontre à lui seul un changement de titulaire ou une reconduction. L’égalité stricte peut manquer un changement de forme juridique ou de libellé. Les 231 écarts ne sont pas 231 faux positifs.

## P1.1.42 • Pourquoi la prévision se dégrade

Sur les [638 cas](rares27.csv) déjà étudiés, onze événements sont observés. L’estimation utilise uniquement les fenêtres closes depuis plus de 30 jours et exclut le même nom normalisé d’acheteur. Les huit règles sont évaluées sur les mêmes cas. Une erreur de Brier plus faible est préférable.

| Règle | Événements attendus | Erreur de Brier |
|---|---:|---:|
| Zéro systématique | 0 | 0,017241 |
| Globale du cycle 26 | 19,09 | 0,017552 |
| Par groupe du cycle 26 | 23,94 | 0,018705 |
| Fréquence brute | 14,29 | 0,017126 |
| Lissage de Jeffreys | 16,77 | 0,017296 |
| A priori de 1 % sur 100 observations équivalentes | 11,10 | 0,016988 |
| A priori de 2 % sur 100 observations équivalentes | 13,24 | 0,017017 |
| Groupe ramené vers la moyenne globale | 17,45 | 0,017464 |

Le lissage initial donne trop de poids à un événement fictif dans les petits historiques. Sur 127 cas ayant moins de 100 précédents, la règle par groupe attend 10,53 événements pour un observé. Sur les 511 autres, elle obtient 0,019351 contre 0,019569 pour zéro. L’excès d’erreur total vient donc de la première strate. Le seuil de 100 a été examiné après observation.

La règle à 1 % réduit l’erreur de 1,47 % relativement à zéro. Elle ne le dépasse que trois années sur six. [Scores par période](scores27.csv). Ce résultat exploratoire ne justifie aucune substitution dans le [gel de 2027](gel26.json). Aucune preuve de capacité à prévoir une attribution individuelle. Les événements rares, les cas partagés entre acheteurs et le choix rétrospectif des variantes empêchent une conclusion générale.

## P1.4.15 • Acheter une information puis décider de la suite

Le [comparateur public](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage27.html) choisit entre aucune étude, une seule, deux simultanées ou une première suivie d’une seconde choisie selon le résultat. Chaque trajet respecte le budget. Une analyse séparée conserve les 32 commandes simultanées du cycle précédent.

Avec les devis fictifs de 1 800 €, le budget de 4 000 €, la fiabilité et la livraison à 90 % et une attente de 250 € par étape, étudier d’abord le prix du contrat.

| Premier résultat | Probabilité | Suite |
|---|---:|---|
| Bas | 22,5 % | Étudier l’équipe et le maintien |
| Central | 45 % | Étudier la prestation résiduelle |
| Haut | 22,5 % | Arrêter les études |
| Non livré | 10 % | Étudier la prestation résiduelle |

Le gain net attendu atteint **1 885,77 €**, contre **996,54 €** pour la meilleure paire simultanée indépendante. La dépense moyenne de commandes est de 3 195 € et son maximum de 3 600 €. La différence de 889,23 € est la valeur simulée de la possibilité d’adapter la seconde étude dans cet exemple.

À paramètres inchangés, le gain du plan reste identique aux deux extrêmes de dépendance des fiabilités. Il n’existe aucune garantie équivalente pour d’autres devis, des délais corrélés, des biais communs ou une mauvaise distribution initiale. Le plan affiché détaille les décisions finales. L’export des 32 combinaisons concerne uniquement le calcul simultané indépendant.

## P0.1.26 • Des paiements identifiables dans deux villes

| Source et périmètre | Lignes retenues | Contrats distincts | Montant cumulé en USD |
|---|---:|---:|---:|
| [Chicago](chicago27.csv), 31 décembre 2025 | 85 | 49 | 10 892 932,55 |
| [Austin](austin27.csv), lignes CT payées en 2025 | 263 | 34 | 68 178 566,17 |

Deux jointures indépendantes en Python et SQL concordent au centime par contrat. Chicago publie les paiements et références de bons. Austin publie le statut Paid des lignes comptables. Les périodes et critères diffèrent. Aucune comparaison des dépenses totales des villes ni assimilation d’une ligne à un virement unique. La sélection des contrats disponibles dans les registres courants crée un risque de sélection. Ces documents ne démontrent ni service fait ni règlement des 29 dossiers québécois.

## P0.3.19 • Deux cuisines et deux modes de calcul

[Reconstitution 2023](repas27.csv) sur le périmètre production et livraison, en divisant les coûts par leurs volumes propres.

| Cuisine | Production reconstituée | Livraison reconstituée | Coût recalculé | Coût publié |
|---|---:|---:|---:|---:|
| Vienne | 1 624 452,09 € | 89 734,79 € | 4,7162 € | 4,70 € |
| Dijon | 6 094 630 € | 407 505 € | 5,3652 € | 5,37 € |

À Vienne, les 366 038 repas produits et les 322 503 livrés ne constituent pas le même dénominateur. Le montant publié additionne 4,42 € et 0,28 €. Les lignes de production donnent environ 4,44 € par repas. L’écart demeure ouvert. À Dijon, le total publié de livraison atteint 407 507 €, soit 2 € de plus que la somme des postes. L’écart disparaît à l’arrondi du coût unitaire.

La [réponse de la Région Réunion, page 53](https://www.ccomptes.fr/sites/default/files/2026-12/RTR%20Restauration%20scolaire.pdf#page=53) indique deux coûts complets estimés, 8,57 € à Vue Belle et 7,55 € à Antoine Roussin. Les affectations de personnel et les amortissements restent à préciser. Les pièces ne permettent pas de reconstituer le coût complet servi à table pour chaque établissement.

## P0.5.18 • Quels métiers examiner ?

[1 074 offres](postes27.csv) déclarées vacantes, clôturées au premier semestre 2026, six métiers et trois versants possibles. Sur 981 offres datables, 72 clôturent au moins 90 jours après la date de vacance annoncée. On en compte 31 en administration de systèmes et réseaux, 20 en développement, 19 en sécurité des systèmes d’information et 2 en administration de bases. [Dénominateurs par métier](metiers27.csv). Les taux de dates absentes varient fortement, notamment pour l’analyse de données.

Quatre références ont une nouvelle annonce identique selon les critères retenus dans les 90 jours suivants. Une offre répétée peut correspondre à un autre poste. Ces données ne prouvent ni vacance continue ni échec de recrutement. Aucun taux d’échec n’est injecté dans le comparateur.

## P1.2.15 • Reprises sans réseau externe

Les [six reconstructions](machines27.csv) réussissent sur deux machines virtuelles avec la seule interface locale, après extraction d’une archive de 1 275 883 520 octets par machine. Les trois sources sont vérifiées par empreinte. Les deux archives ne sont pas identiques. [Exécution et journaux](https://github.com/fraware/frontiere-interet-public/actions/runs/52957900015).

| Application | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---:|---:|
| Agréments | 6,41 s | 5,58 s |
| Estime | 41,80 s | 40,26 s |
| Suite territoriale | 30,27 s | 29,11 s |

Les temps incluent l’installation applicative et les contrôles, hors préparation et extraction de l’archive commune. L’archive est temporaire, produite et consommée sur la même machine. Le système Linux, Python, les bibliothèques du système et les scripts de test restent nécessaires. Le premier essai s’est interrompu au contrôle de l’espace réseau. La seconde exécution vérifie les interfaces visibles par le processus. Aucune mesure du transfert à une nouvelle équipe.

## P1.3.15 • Continuité des parcours publics

[21 contrôles](parcours27.csv) couvrent sept lectures de chacune des trois cibles. Tous ont réussi. Les empreintes des contenus sont stables. La lecture programmée du 31 décembre et une lecture complémentaire ont été conservées. Aucune durée de rétablissement n’est estimable. Les intervalles entre lectures demeurent sans observation.

## P0.7.1 • Maintenance

La vérification automatique inclut les contrôles du registre et six suites JavaScript. Le contrôle IRVE utilise sa propre condition de dépôt. L’[inventaire](maintenance27.csv) repère encore 34 fichiers de procédure contenant au moins une condition liée à l’ancien nom du dépôt, dont 18 avec programmation et 19 déclarant un droit d’écriture. Ce recensement porte sur le texte des procédures, pas sur l’état de tous les travaux. Plusieurs publient des données ou des versions. Ils restent à examiner individuellement avant réactivation. La collecte future de l’intégralité des archives BOAMP de 2027 reste à vérifier indépendamment de la veille du site.
