# Cycle 30 · Que peut-on engager sur les preuves disponibles ?

1er janvier 2027 · [Sources et contrôles](REPRODUIRE_30.md) · [Calculer un plan de financement](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage30.html)

**Trois décisions immédiates.** Écarter le taux de disponibilité du parc de tout classement de prestataires. Maintenir une veille sur les marchés de lampes et de curage sans annoncer une date certaine de renouvellement. Conserver une copie vérifiée des dépendances critiques avant tout transfert d’exploitation.

## P2.17 · Ce que la collecte laisse de côté

La collecte horaire a été réactivée sur le calendrier existant. Au 1er janvier à 10 h UTC, 9 des 40 heures closes ont un relevé valide. Le [journal](heures30.csv) laisse les 31 autres heures vides. Le relevé suivant, enregistré à 10 h 00 min 07 s, appartient à un créneau encore ouvert à cette date de coupe.

Sur les neuf lectures, 1 980 des 46 611 observations possibles présentent un message de moins d’une heure selon le code du flux, état inconnu inclus. Les groupes FRS77, FRSIP et FRY03, soit 2 586 des 5 179 identifiants, n’en fournissent aucun. Les préfixes regroupent des identifiants et ne suffisent pas à désigner le prestataire responsable.

Une seconde analyse exploite cinq instantanés horodatés. Les deux états doivent être connus et récents, et le second message doit être postérieur à la première lecture. La distance de variation totale vaut la moitié de la somme des écarts absolus entre parts des six groupes dans le parc et dans la sélection.

| Intervalle UTC | Admis à 30 / 60 / 120 min | Service vers hors service à 60 min | Inverse | Distance à 60 min |
|---|---:|---:|---:|---:|
| 09:28:40–09:35:36 | 11 / 13 / 14 | 0 | 3 | 65,09 % |
| 09:35:36–10:00:07 | 19 / 26 / 29 | 3 | 0 | 53,55 % |
| 10:00:07–10:03:43 | 8 / 10 / 10 | 0 | 0 | 78,34 % |
| 10:03:43–10:07:21 | 17 / 18 / 20 | 0 | 2 | 49,93 % |

Ces [variations déclarées](selection30.csv) ne prouvent ni panne physique ni intervention. Les mêmes points peuvent revenir, les intervalles sont inégaux et les trois groupes absents empêchent toute correction par simple pondération. La distance mesure un déséquilibre de composition. Le biais sur le taux physique reste inconnu.

## P0.7.4 · Contrôler les publications automatiques

Les trois procédures produisent un correctif rattaché à une révision précise, la liste des fichiers et leurs empreintes. Elles contrôlent les chemins, la réversibilité et les contenus puis déposent une archive temporaire. Elles n’écrivent pas dans la branche principale. Le référentiel inclut désormais les deux synthèses attendues hors du répertoire institutionnel. La surveillance conserve les alertes sur les sources, même quand sa propre exécution réussit.

Le fichier des offres dépassait la limite de 300 000 lignes. Avec une limite de 400 000, le contrôle local des 16 partitions retrouve 330 820 lignes, 957 doublons exacts, 329 863 enregistrements distincts et 327 400 références. Les 4 657 cellules tronquées interdisent de présenter cet extrait comme une copie intégrale. [Bilan et empreintes](observations30/offres.json).

## P1.1.47 · Deux chronologies d’achat

**Saint-Raphaël.** Les [deux avis d’attribution](avis30.csv) recoupent les dates, l’objet et les titulaires des [déclarations](marches29.csv), qui portent le même SIRET 34218829900073. Le 23 janvier 2020, l’attribution de 28 350 € rejoint la déclaration et reste inférieure de 16 650 € au minimum annoncé de 45 000 €. Il faut le détail de la base de prix pour interpréter cet écart.

Le 16 décembre 2022, l’avis indique 23 660 € HT. La [consultation de la commune](https://var.marches-publics.info/avis/index.cfm?fuseaction=marchesP.affPublication&refPub=MPI-pub-2022270230) prévoit 15 000 à 35 000 € HT pour la période initiale, des bons de commande et une reconduction possible. Les 140 000 € déclarés sur 48 mois correspondent arithmétiquement à quatre plafonds initiaux. Aucune commande datée, décision de reconduction ou facture ne permet ici de conclure à l’exercice des options.

**Bourg-en-Bresse.** Les [douze listes municipales de 2005 à 2016](listes30.csv) contiennent huit correspondances au libellé recherché, dont Sonepar Sud-Est en 2015 et Sonepar en 2016. Les quatre années sans correspondance ne valent pas absence d’achat. Les consultations publiées en 2019, 2020 et 2022 permettent respectivement une, une et deux années supplémentaires. Les attributaires restent inconnus dans cette série. L’avis de décembre 2025 indique 12 mois. Le marché 2026F00033 du 25 février 2026 déclare 24 mois et 100 000 € pour Sonepar France Distribution. Ce [rapprochement](liaisons30.csv) repose sur l’objet, l’acheteur et les dates. Il ne démontre ni l’identité juridique avec les dénominations anciennes ni une continuité sans interruption.

## P1.2.18 · La copie de secours fonctionne-t-elle ?

Sur chaque machine, les quatre essais partent de copies neuves, réseau limité à la boucle locale. On retire le plus gros objet du cache également présent dans celui d’une autre application. La reprise utilise cet autre exemplaire après contrôle SHA-512. Les temps incluent le rétablissement de l’objet et le parcours technique mesuré, hors préparation de la machine.

| Application | Objets communs / présents | Témoin | Retrait | Secours | Sans initdb |
|---|---:|---:|---|---:|---|
| Agréments | 103 / 308 | 9,855 s | échec | 9,212 s | échec |
| Estime | 119 / 1 230 | 54,216 s | échec | 52,260 s | réussite |
| Suite territoriale | 173 / 1 047 | 30,533 s | échec | 29,438 s | échec |

Les trois installations échouent avec ENOTCACHED. Deux objets distincts ont été éprouvés, zod 4.6.7 et source-map 0.6.1. Les [3 295 chemins des fichiers de verrouillage](verrous30.csv) comportent 2 832 empreintes distinctes non vides. 510 chemins ont un équivalent dans une autre application. Les 11 chemins associés aux objets éprouvés ne représentent pas 11 expériences. Une seule répétition par condition ne mesure aucun gain de vitesse. Cette [reprise](observations30/composants.json) dépend encore d’archives préparées et, pour deux applications, de l’outil d’initialisation PostgreSQL.

## P1.1.48 · Quand financer une vérification ?

Pour un gain hypothétique de 1 000 € si l’événement se produit, déclencher une recherche si la probabilité multipliée par ce gain dépasse strictement son coût. À 10 €, les deux modèles déclenchent 113 recherches. À 20 €, le modèle différencié en déclenche 67 contre 113 pour la référence, soit 1 340 € contre 2 260 € engagés. À 30 €, aucun ne déclenche. Une troisième règle ne dépense rien. Les 920 € d’écart à 20 € ne tiennent pas compte des occasions manquées.

Le [registre de décision](seuils30.csv) conserve les 113 unités et laisse les résultats vides. La première fenêtre ne sera évaluable que le 30 juillet 2027, la dernière le 28 janvier 2028, sous réserve d’archives complètes. Aucune performance prospective acquise.

## P1.4.18 · Financer une transition et pouvoir revenir au contrat

Le [calculateur](arbitrage30.html) examine un maintien du contrat ou une tentative de recrutement interne ou mixte au début d’un exercice. Après réussite et chevauchement, le retour au contrat peut intervenir au début d’une année ultérieure, avec coût de sortie. En cas d’échec, le contrat continue. Chaque année doit être finançable dans chaque branche possible. Le classement utilise le coût actualisé attendu. Les études et l’abandon restent dans le module distinct. Les valeurs par défaut sont illustratives.

## P0.1.29 · Deux écarts de nature différente

À Pernes-les-Fontaines, le [compte rendu](actes30.csv) reprend 525,30 € HT et 8 066,52 € HT. Le détail de l’[acte](actes29.csv) donne 439 € de variation. Les 86,30 € restent inexpliqués. À Cournonterral, le formulaire municipal confirme +173 979,95 € HT, soit 9 762 707,76 € HT après modification. Le titre de recettes et le mandat de même montant sont annoncés. Le document ne chiffre pas séparément le trop-perçu effectivement recouvré et ne prouve aucun règlement.

## P0.3.22 · Le dénominateur compte

[Douze observations dans dix communes](repas30.csv) distinguent repas, service et pause méridienne. Trois quotients sont recalculables. À Cordemais, les dépenses augmentent de 3 539,58 € et le volume baisse de 2 755 repas. Le coût unitaire passe de 12,19 € à 12,86 €. La commune signale six mois de travaux en 2024. À Plourhan, 215 145,86 € pour 20 763 repas donnent 10,36 € avant recettes. Les périmètres et les années interdisent un classement. À Château-Gontier-sur-Mayenne, les 3,73 € séparant maternelle et élémentaire proviennent du poste de service et d’encadrement.

## P0.5.21 · Nomination et vacance

Pour les ingénieurs des mines, les [neuf cellules session × voie](flux30.csv) rapprochent 11 ouvertures en 2023–2025 de 10 nominations hors élèves au 1er juillet suivant. L’écart concerne l’examen professionnel 2023. Ce rapprochement de flux ne relie pas les personnes aux postes. Les [sept références](offres30.csv) des quatre relations de republication portent la mention « Vacant » dans l’extrait. Aucun identifiant commun ne permet d’attribuer une nomination, de dater une prise de fonction ou de calculer un taux d’échec.

## P1.3.18 · Une erreur d’accès peut dépendre du point de mesure

[Deux machines distantes et deux lectures locales](sondes30.csv) réussissent les parcours ANCT et data.etat. Pour Oilhi, les deux machines reçoivent HTTP 403 et les lectures locales réussissent. Les comparaisons réutilisent la même vague distante. Le contrôle récurrent toutes les six heures repose sur deux machines du même hébergeur. La diversité géographique durable n’est pas établie. Aucun incident général confirmé ni délai réel de rétablissement mesurable.
