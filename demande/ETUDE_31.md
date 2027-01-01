# Cycle 31 · Que sait-on encore mesurer et remettre en service ?

1er janvier 2027 · [Méthode et contrôles](REPRODUIRE_31.md) · [Calculateur de trésorerie](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage31.html)

**Décision pour un responsable de service.** Suspendre toute comparaison de disponibilité physique fondée sur les seuls messages récents. Conserver séparément les composants nécessaires à la reconstruction et tester leur remise en place sur une machine isolée. Exiger une preuve de règlement au niveau du fournisseur avant d’assimiler une dépense de programme à une facture acquittée.

## P2.18 · Où les dernières observations s’arrêtent-elles ?

### Trois groupes initiaux et un quatrième retrouvé par extension

Les trois préfixes FRS77, FRSIP et FRY03 couvrent 2 586 identifiants. Le 1er janvier à 10 h 41 UTC, 2 569 sont présents à la fois dans la publication dynamique QualiCharge et dans le fichier national. Parmi les 17 autres, 14 proviennent du référentiel statique Alizé et trois figurent dans le référentiel statique QualiCharge. Ils restent sans observation dynamique dans les deux extractions.

En étendant la comparaison aux points du même opérateur déclaré, Bouygues Energies & Services, on retrouve **254 points FRS95** présentant le même profil. Pour les quatre groupes, la relecture des deux couples de fichiers confirme l’égalité des 2 823 lignes appariées entre amont et aval. Toutes déclarent « en service ». La plus récente est datée du 31 décembre à 12 h 06 min 32 s UTC. Aucune ne renseigne directement le fonctionnement physique au moment de notre lecture.

| Groupe de contrôle QualiCharge | Points statiques | Avec état | Message daté du 31 décembre à partir de 13 h UTC ou ultérieur | Moins d’une heure |
|---|---:|---:|---:|---:|
| Même opérateur, Île-de-France | 2 826 | 2 823 | 0 | 0 |
| Même opérateur, ailleurs | 4 445 | 4 445 | 2 677 | 628 |
| Autres opérateurs, Île-de-France | 11 930 | 11 409 | 6 956 | 1 521 |
| Autres opérateurs, ailleurs | 75 456 | 72 571 | 44 441 | 13 911 |

[Sources](sources31.csv) · [Quatre groupes](temoins31.csv) · [Identifiants suivis](points31.csv)

L’absence de messages récents est visible dès la diffusion QualiCharge. Une perte propre à la seule consolidation nationale n’explique pas le constat. La région seule et l’opérateur seul ne suffisent pas davantage. Le territoire et le seuil de 13 h ont été choisis après examen des données. Le contraste reste exploratoire. Les deux fichiers publics partagent une chaîne de diffusion, ce qui empêche d’en faire deux témoins indépendants.

### L’hypothèse d’une remontée différée

À 13 h 10 UTC le 31 décembre, les derniers événements visibles des trois groupes datent encore du 30 décembre, entre 11 h 59 et 12 h 07. À 9 h 28 le lendemain, les derniers événements datent du 31 décembre à des heures presque identiques. Les horodatages ont avancé pour 178, 467 et 243 identifiants communs, soit **888 sur 2 568**. Un autre identifiant apparaît. Ces messages, déjà anciens lors de la seconde lecture, sont compatibles avec une diffusion par lots. L’intervalle entre les relevés ne localise ni l’heure d’ingestion ni la cause du décalage. Deux journées ne démontrent aucune périodicité. [Dix relevés et six groupes](fronts31.csv).

### Bornes d’identification

Sur les 5 179 points initiaux, 188 sont déclarés en service et 12 hors service dans l’heure précédente. Sous l’hypothèse que ces 200 déclarations restent exactes à l’instant observé, les autres points peuvent prendre l’une ou l’autre valeur. La proportion en service est donc comprise entre **188 / 5 179 et 5 167 / 5 179**, soit **3,63 % à 99,77 %**. Les 94 % calculés sur les seuls 200 points ne s’appliquent pas au parc.

| Ancienneté maximale | En service | Hors service | Sans état récent exploitable |
|---|---:|---:|---:|
| 1 heure | 188 | 12 | 4 979 |
| 6 heures | 398 | 20 | 4 761 |
| 24 heures | 1 426 | 34 | 3 719 |

Sans hypothèse de fidélité et de persistance des états, les bornes physiques restent 0 et 100 %. Pour les trois groupes initiaux, elles restent aussi 0 et 100 % au seuil d’une heure. Des journaux de réception horodatés, des débuts de charge ou des interventions techniques associés aux mêmes identifiants permettraient de départager les mécanismes. [Bornes par préfixe](bornes31.csv).

## P1.2.19 · Dix-huit composants retirés puis restaurés

Les trois applications ont été reconstruites sur trois machines distinctes, à partir de la même archive transférée depuis une quatrième machine. Seule l’interface de boucle locale était active pendant les essais. Sur chaque destination, les objets réellement présents ont été séparés selon la présence d’une copie dans un autre cache, puis répartis par taille en trois groupes. Un tirage déterministe par empreinte sélectionne un objet dans chaque groupe avant les essais.

| Application | Objets présents | Aussi présents ailleurs | Témoin | Échecs après retrait | Reprises | Médiane des reprises |
|---|---:|---:|---:|---:|---:|---:|
| Agréments | 308 | 103 | 10,059 s | 6/6 | 6/6 | 9,249 s |
| Estime | 1 230 | 119 | 71,665 s | 6/6 | 6/6 | 70,962 s |
| Suite territoriale | 1 047 | 173 | 54,423 s | 6/6 | 6/6 | 54,033 s |

Les **39 essais** comprennent trois témoins, dix-huit suppressions et dix-huit restaurations. L’absence d’objets aussi petits que 1 872 octets a bloqué une installation hors ligne. Neuf restaurations utilisent une copie identique provenant d’une autre application. Les neuf autres utilisent la sauvegarde de la même application. Les 18 contenus distincts ont aussi été retrouvés dans le registre npm et rapprochés par nom, version, taille et empreinte SHA-512.

**Limite de la démonstration.** Il s’agit du remplacement de la provenance d’une copie strictement identique. Aucune compatibilité entre versions différentes n’est établie. Les caches ont une origine commune et ne démontrent pas une indépendance de fournisseurs. Les temps excluent la constitution de l’archive et le transfert initial. L’ordre fixe et la seule répétition par condition ne permettent pas d’inférer une accélération. Le plan stratifié ne fournit pas un taux de défaillance pour l’ensemble des composants.

[Résultats appariés](essais31.csv) · [Registre public](paquets31.csv) · [Journaux des machines](observations31/essais.json)

## P0.7.5 · Intégrer sans écraser les données publiées

Les trois procédures rejouent désormais chaque correctif dans un index Git temporaire reconstruit depuis le commit exact de départ. Elles comparent le périmètre, le type et les empreintes des fichiers obtenus, puis conservent l’identifiant de l’arbre résultant. Les essais ont intégré 171 fichiers de référentiel, deux de surveillance et 135 de besoins publics. La conservation des propositions passe de 14 à 90 jours. [Trois reçus de contrôle](observations31/integrations.json).

L’intégration automatique s’arrête à l’arbre candidat. La publication sur la branche principale reste soumise à examen. Les empreintes ne remplacent ni les archives après expiration ni une conservation externe pérenne.

## P1.1.49 · Deux attributions historiques retrouvées et une divergence nouvelle

| Bourg-en-Bresse | Titulaire transcrit | Limites HT | Pièce |
|---|---|---|---|
| 10 février 2021 | Sonepar Sud-Est | 20 000 à 100 000 € par an | 21/011 |
| 30 décembre 2022 | Sonepar | 20 000 à 70 000 € par an | 22/161 |
| 4 mars 2026 | Sonepar France Distribution | 40 000 à 200 000 € sur l’accord | 25/165 |

[Comptes rendus originaux et pages PDF](attributions31.csv). Les deux premières mentions partagent l’adresse lyonnaise. Les marchés voisins de matériel électrique ont d’autres références. L’avis de 2019 reste sans attribution établie. Les identités juridiques historiques et l’exercice des options restent ouverts.

La [déclaration nationale](marches29.csv) 2026F00033 indique le 25 février, 24 mois et 100 000 €. La commune indique le 4 mars et un maximum global de 200 000 €. Le montant annuel de la consultation est compatible avec deux périodes de 100 000 €. L’écart de sept jours, les références distinctes et la différence de périmètre empêchent une fusion certaine. À Saint-Raphaël, les [attributions](liaisons30.csv) demeurent documentées sans preuve nouvelle de reconduction ou de commande.

## P1.1.50 · Le prix de la veille change la décision

638 fenêtres historiques évaluables, onze retours observés, gain hypothétique de 1 000 € par détection. La recherche est déclenchée si le gain espéré dépasse strictement le coût. Voici les soldes simulés en euros.

| Règle | Coût 10 € | Coût 20 € | Coût 30 € |
|---|---:|---:|---:|
| Aucune recherche | 0 | 0 | 0 |
| Toutes les recherches | 4 620 | −1 760 | −8 140 |
| Probabilité globale | 4 620 | −1 020 | −3 890 |
| Probabilité par groupe | 4 620 | −2 180 | −4 840 |

À 20 €, la règle par groupe engage 559 recherches et détecte neuf événements. Il faudrait 1 242,22 € par détection en moyenne pour équilibrer **ces mêmes décisions**, sans réoptimiser la règle. Les sept modèles actifs ont tous un solde négatif à ce coût. Cette évaluation historique porte sur un signal documentaire, sans revenu commercial observé. Les règles ont été définies après disponibilité des historiques. [Résultats par année, comparaison et sensibilité à un succès en moins](gains31.csv).

## P1.4.19 · Trésorerie et choix en cours d’exercice

Le [calculateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage31.html) compare un choix fixé avant la révision à une décision prise au même mois après observation du tarif. Les plafonds annuels et le solde de trésorerie doivent rester admissibles dans chaque éventualité de probabilité positive. Un montant initial exigible avant l’encaissement mensuel peut rendre la transition impossible. Une seule révision et deux niveaux de prix sont modélisés. Les encaissements sont constants et le recrutement, s’il réussit, est définitif dans ce module. Le retour au contrat reste étudié séparément.

## P0.1.30 · Dépense d’opération et règlement du fournisseur

Le conseil de Cournonterral a approuvé **4 037 000,54 € réalisés en 2024 et 7 918 355,02 € en 2025** pour l’opération 15021. Avec 127 185 € antérieurs et 422 429,44 € prévisionnels, le tableau rejoint exactement les 12 504 970 € autorisés. Ces crédits ne ventilent ni le mandat DARVER ni le recouvrement OSSABOIS. À Pernes-les-Fontaines, l’original municipal confirme les quatre variations du lot 04. Leur somme de 439 € HT laisse toujours 86,30 € inexpliqués sur l’avenant de 525,30 €. Aucun règlement individuel démontré. [Actes municipaux](actes31.csv) · [Détail du programme](operation31.csv).

## P0.3.23 · Pourquoi le coût par repas augmente-t-il ?

À Cordemais, six postes réconcilient exactement les deux comptes annuels. Sur les **67,66 centimes** de hausse par repas avant arrondi, la variation des dépenses représente 6,30 centimes et la baisse du volume 61,36 centimes. La décomposition symétrique partage l’interaction entre les deux termes. Il s’agit d’une identité comptable. Les travaux de 2024 et les variations de fréquentation empêchent une conclusion causale. Sur douze observations dans dix communes, seuls trois quotients sont entièrement recalculables avec les pièces réunies. [Postes et volumes](charges31.csv) · [Périmètres](perimetres31.csv).

## P0.5.22 · Le décret ne date pas la prise de poste

Pour huit des neuf croisements session et voie, le délai entre arrêté d’ouverture et décret collectif du cycle suivant va de **594 à 614 jours**. Le décret est daté de 7 à 23 jours après sa prise d’effet. Le rapprochement suppose que la voie de la session correspond à celle du décret suivant. L’examen professionnel 2023 demeure sans correspondance. Aucun délai individuel de prise de fonction ni taux de vacance ne peut être tiré de ces écarts. [Dates, décrets et hypothèses](delais31.csv).

## P1.3.19 · Quatre points de mesure ponctuels

À 10 h 44 UTC, le parcours Oilhi aboutit localement et retourne HTTP 403 sur deux machines Linux et une machine macOS. Les deux autres parcours réussissent aux quatre postes. Les trois machines programmées toutes les six heures dépendent de GitHub. Les localisations physiques ne sont pas attestées. Le contrôle réassemble les vagues antérieures disponibles sur la branche principale après vérification de leur empreinte. Les 90 jours de conservation constituent une fenêtre glissante. Aucun épisode de panne générale ni temps de rétablissement n’est démontré. [Comparaison](sondes31.csv).
