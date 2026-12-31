# Une reprise reste-t-elle avantageuse si le recrutement tarde ?

28 décembre 2026 · [Comparer deux acheteurs et exporter le dossier](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/comparaison19.html)

## Arbitrage à cinq ans

Avec 110 000 € de dépenses annuelles évitables, six mois d’attente, 50 000 € de transition et 5 000 € de recrutement, l’économie actualisée est de 13 390,69 €. Le seuil annuel est de 106 729,41 €. L’équilibre arrive en cinquième année. La marge de sécurité est donc réduite. Avant d’engager les dépenses, chiffrer le délai de recrutement et obtenir une estimation du coût complet du poste.

Le [calcul](decision19.js) retient un poste à 73 296 € hors CAS Pensions et prestations sociales ([programme 134, catégorie A](couts16.csv)), 20 000 € de maintien annuel et 3 % d’actualisation. Seul le coût de référence du poste vient du budget. Le prestataire reste en place pendant l’attente. Le modèle déduit les frais initiaux au départ, puis applique la marge annuelle au prorata des mois repris, avec actualisation en fin d’année. Les embauches avant bascule sont à inclure dans la transition. Le seuil est indéfini si aucun mois n’est repris. De même, une dépense déjà engagée et non résiliable ne doit pas figurer dans le prix externe évitable.

La grille fait varier le coût du poste de ±10 %, le délai de ±6 mois et la transition de ±25 %. Les délais sont bornés à zéro et dédoublonnés. Parmi les 27 cas par défaut, 18 gains sont positifs. Les extrêmes vont de −33 669,35 à +67 566,85 €. La grille n’a pas de loi de probabilité. Les avis choisis n’alimentent pas automatiquement le prix. Le dossier JSON conserve les deux trajectoires filtrées, les liens, les éventuelles options, les paramètres et les résultats de chaque cas. L’impression reprend les avis et la synthèse. Le traitement des saisies est local.

## Ce que les dépenses permettent d’attribuer

Les [paiements directs du ministère des Armées](depenses19.csv) passent de 30,224 milliards d’euros en 2024 révisé à 33,101 milliards en 2025, soit +9,52 %. Le fichier du ministère, feuille Fig.1, fournit des catégories. La somme des lignes 5, 11, 12 et 13 reconstitue la ligne 4 à l’arrondi près. Ne jamais additionner le total et ses composantes. Cette série ne prolonge pas celle des prestations intellectuelles de l’État en 2021.

La normalisation des noms des [quatorze fournisseurs de 2021](paiements18.csv) donne [deux rapprochements](rapprochements19.csv) avec les attributions déjà instruites. CGI France apparaît dans [24-53922](https://www.boamp.fr/pages/avis/?q=idweb:24-53922), Sopra Steria Group dans [25-79803](https://www.boamp.fr/pages/avis/?q=idweb:25-79803). Ces contrats sont postérieurs aux paiements. Les SIREN sont ceux des avis. Aucun versement de 2021 n’est imputable à ces contrats. Le [Sénat, p. 149](https://www.senat.fr/rap/r21-578-1/r21-578-11.pdf#page=149) rattache aussi un coût de 580 232,40 € à la mission de Roland Berger de 2019 sur le pilotage des politiques de solidarité. La date de mission seule ne fixe pas l’exercice d’encaissement. Aucun mandat local supplémentaire établi pour Paris, le Var ou la Sarthe.

### Restauration scolaire

Le [journal de recherche](recherche19.csv) présente une requête par paire des [quarante collèges](paires18.csv), avec le premier résultat comme trace de recherche. Ces liens incluent des homonymes et des documents hors périmètre. Aucun couple n’a fourni pour les deux sites un exercice concordant, une charge exécutée délimitée et le volume servi sur ce même exercice. Cette recherche par noms n’épuise pas les archives des établissements. Les cellules vides sont inconnues.

À titre de contrôle séparé, les [comptes de restauration publiés par Issy-les-Moulineaux](https://data.issy.com/explore/dataset/cout-repas-ville-et-famille-2017-et-2018/) donnent trois exercices [recalculés](repas19.csv). En 2019, le total de 11 728 763 € dépasse de 118 875 € les deux parts additionnées, ville et familles. Les deux années précédentes concordent au centime. La ventilation 2019 reste inexpliquée. Aucun montant de cette ville n’est reporté sur les collèges.

## Contrats, titulaires et transitions

Les [281 mentions](annuaire19.csv) conservent leurs clés d’origine. Pour les 61 propositions, une recherche directe par SIREN retrouve un nom ou sigle concordant. Cette vérification réutilise le même annuaire et ne constitue pas une source indépendante. Parmi les 220 autres, 51 mentions donnent 17 SIREN candidats supplémentaires par concordance du nom ou sigle, de la voie et du code postal, avec un établissement temporellement compatible à la publication. Le filtre vérifie l’unicité de l’unité légale dans une réponse non tronquée et les clés SIREN et SIRET. La voie peut être incluse dans une adresse plus longue. Les 14 mentions Vito Corse et 10 mentions Greenway pèsent à elles seules 24 lignes. Restent 37 pistes locales, 131 cas insuffisants et une requête rejetée pour Field Geospatial. Les 112 propositions restent hors du registre déclaré.

Le [registre des lots](lots19.csv) couvre les 17 successions, soit 32 consultations distinctes. Les 80 lignes de comparaison représentent 73 couples distincts consultation et lot ou position. Une consultation intermédiaire peut jouer deux rôles. Une position de liste n’est pas un identifiant officiel. Les titulaires viennent des résultats européens reliés par identifiant de procédure et lot. Les cases vides ne signifient pas que la procédure est infructueuse.

Le [premier ensemble apparié](transitions19.csv) exige deux attributions, un intitulé normalisé identique hors numéro du lot et un code territorial publié commun. Deux fonctions restent au SDEC dans FRD11. Les références des deux vagues relient les contrats aux titulaires et aux caractéristiques des bornes. SGA Industries reste seule nommée dans les deux lots suivants. Sur les réseaux souterrains, les références 5a, 9a, 10a, 13a et 16a se retrouvent dans les deux premières consultations. Le lot 11B ultérieur est distinct. Une adresse d’acheteur commune ne délimite pas le chantier.

Ces deux fonctions concernent un seul acheteur. Le fichier documente une transition d’attribution. Aucun identifiant ne rattache encore ces contrats à une installation, une équipe d’exploitation ou une interruption mesurée. Il manque la date de prise en charge effective, les incidents et le délai de rétablissement par équipement. Aucune estimation de l’effet de concentration sur la continuité technique.

## Échéances conditionnelles

Le [calendrier](temps19.csv) reprend 358 lots de 142 avis avec date de début et borne documentée. La date publiée ou calculée reste la première borne de travail. Pour 26 lots de [25-94375](https://www.boamp.fr/pages/avis/?q=idweb:25-94375), trois périodes de douze mois sont possibles jusqu’au 31 décembre 2030. Pour 12 lots de [25-35363](https://www.boamp.fr/pages/avis/?q=idweb:25-35363), trois périodes supplémentaires donnent des bornes au 1er janvier 2028, 2029 et 2030. Pour 24 lots de [25-43226](https://www.boamp.fr/pages/avis/?q=idweb:25-43226), le délai de préavis est d’un mois. Les 296 autres lignes gardent leur borne sans projection additionnelle. Une revue est proposée six mois avant chaque borne. La règle est volontairement limitée aux formulations relues. Ces scénarios ne démontrent ni notification effective ni date de remise en concurrence. Aucun gain prédictif mesuré sur cette extension.

## Suivi et essais techniques

Les [32 appels récupérés](observation19.csv) ajoutent 27 révisions et cinq fenêtres vides. Les historiques réinterrogés peuvent être réécrits. À 3, 6, 12 et 24 mois, respectivement 18, 22, 20 et 21 dépôts associés présentent une révision sur les 90 jours précédents, parmi 23 identifiables. Au dernier horizon, le taux sur la cohorte complète est compris entre 42 % et 96 % si les 27 services sans dépôt sont tous inactifs ou tous actifs. Les 108 fenêtres indéterminées restent dans le fichier. Les révisions ne mesurent pas la disponibilité du service.

Les [trois archives](reprise19.csv) correspondent aux empreintes du cycle 18. Sur Agréments, le délai de trois secondes faisait échouer deux essais. Le délai de 500 ms prévu par le projet donne 44 réussites avec dépendances simulées. Sur Suite territoriale, la compilation aboutit avec PostgreSQL. À vide, une requête échoue malgré une réponse HTTP 200. Après chargement des quatre organisations du jeu d’exemple, la page des partenaires renvoie 200 sans cette erreur. Sur Estime, le lanceur Chromium installé pointe vers un binaire absent. Après adaptation de jsdom pour le canevas et les animations, Karma se connecte sans fournir de bilan avant interruption. Les [dix contrôles ciblés](../scripts/estime19.cjs) sur les nombres et codes départementaux réussissent. La suite Angular complète demeure non validée.

## Reproduire les calculs

Depuis la racine avec Python 3.12, curl, openpyxl et les dépendances de développement. Les commandes régénèrent les fichiers sur place. Conserver les réponses distantes, comparer les empreintes et inspecter toute divergence avant mise à jour.

```sh
python -m scripts.budgets19 /tmp/cycle19
python -m scripts.annuaire19 /tmp/cycle19
python -m scripts.contrats19 /tmp/cycle19/bo
python -m scripts.observation19 /tmp/cycle19
python -m pytest -q tests/test_cycle19.py
node tests/decision19.cjs
python -m scripts.edition19 dist
```

La dernière commande suppose l’édition 18 et ses données déjà présentes. Pour les essais applicatifs, utiliser une machine Linux jetable et isolée, sans données privées. Les scripts exécutent du code tiers. Décompresser les trois archives contrôlées dans des répertoires nommés par identifiant sans le premier niveau de l’archive. Installer avec npm ci --ignore-scripts. Depuis leur répertoire parent, installer node-linux-x64@26.12.1 sous tool pour Agréments et @embedded-postgres/linux-x64@19.0.0-beta.20 sous pg avec hydratation des liens de bibliothèque. Les autres composants ont utilisé Node 24.24.0. Lancer [la reprise](../scripts/reprise19.sh) avec bash et les ports 54551 puis 54552 sur des bases neuves. Pour Estime, lancer le fichier de contrôle avec Node depuis le composant. Ces essais ne couvrent pas les environnements de production.
