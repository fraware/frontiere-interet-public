# Quand préparer une remise en concurrence ou une reprise ?

29 décembre 2026 · [Générer une note par destinataire](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/comparaison21.html) · [Étude précédente](ETUDE_20.md)

## Décision économique · P0.5.12 et P1.4.9

Dans le cas illustratif, conserver la prestation à 110 000 € par an. Avec un taux d’abandon de 4,9 %, la reprise coûte en espérance 14 126,23 € supplémentaires sur cinq ans. Le prix évitable devrait dépasser 113 856,65 € par an pour inverser l’arbitrage. Le risque ne décide pas tout. Même après une embauche réussie, les frais de transition et le double fonctionnement absorbent les économies.

Le comparateur adapte son texte aux responsabilités du lecteur. La direction voit le seuil et les conditions d’engagement. L’administration voit la réserve initiale, la date de bascule et les contrôles de continuité. L’entreprise voit les postes à chiffrer et les limites de l’information économique. Les avis servent à situer l’achat. Leur montant ne détermine aucun des coûts simulés. Calcul local, impression et export JSON avec sources.

[France Travail, enquête 2025 publiée le 21 avril 2026](https://statistiques.francetravail.org/offres/offrespub/228438) · [Étude intégrale, p. 2 et 7](https://images.pr-rooms.com/Handlers/HTFile.ashx?FZD=fmKKT8%2FJrwYpgQdvkX6t%2Fg%3D%3D#page=7)

Les offres clôturées portant sur des contrats d’au moins un mois se répartissent entre recrutement réalisé (85,8 %), abandon faute de candidat (4,9 %), annulation (4,1 %) et recherche en cours (5,2 %). Le simulateur retient uniquement l’abandon faute de candidat. Les taux des services (4,7 %) et des agents de maîtrise, techniciens et cadres (6,3 %) sont deux ventilations distinctes. Les cumuler créerait une estimation injustifiée. L’enquête ne mesure pas directement l’échec d’une équipe publique à une échéance déterminée. Le scénario de tension à 20 % reste accessible.

## Quand le même besoin revient-il ? · P1.1.24 et P1.1.25

[50 premières paires](retours21.csv) · [82 acheteurs](retours_bruts21.csv) · [63 cas de réseaux](reseaux21.csv) · [54 périmètres filtrés](perimetres21.csv) · [Résultats](scores21.csv) · [Prévisions individuelles](durees21.csv)

Les archives quotidiennes du BOAMP du 1er octobre 2019 au 30 septembre 2026 fournissent 57 754 lignes initiales après le premier filtre lexical. Le second filtre exige une date limite postérieure à la publication, une fonction de réseau et un objet suffisamment long. Il exclut les mentions explicites de relance, d’infructuosité, de rectification et d’annulation. Le premier avis doit précéder avril 2022. Sur 3 653 couples acheteur et objet normalisés, 89 reviennent à l’identique après 270 à 1 643 jours. Les regroupements par libellé peuvent masquer des homonymes et les changements de rédaction.

Un couple par acheteur dans l’ordre alphabétique donne 82 paires. Les 164 notices complètes ont été relues pour vérifier la nature de l’appel et les dates. Parmi les 63 paires liées à l’eau, à l’assainissement ou à l’éclairage, 54 ont aussi le même département déclaré et la même catégorie de marché, dont 37 pour l’eau et l’assainissement et 17 pour l’éclairage. Onze de ces 54 paires présentent deux références de marché explicites distinctes. Une conserve la même référence. Les autres sont incomplètes. Le département déclaré ne suffit pas à établir un même parc physique, un même lot ou une succession de titulaires.

| Règle de publication | À ±90 jours sur 50 | À ±90 jours sur 82 | Erreur absolue médiane sur 82 |
|---|---:|---:|---:|
| Un an | 11 | 15 | 681 jours |
| Deux ans | 7 | 9 | 384,5 jours |
| Trois ans | 10 | 18 | 373 jours |
| Quatre ans | 9 | 16 | 415 jours |
| Durée structurée, sinon trois ans | 12 | 22 | 369 jours |

La dernière règle privilégie la durée maximale de 12 à 48 mois parmi les champs DUREE_AN et DUREE_MOIS de l’avis initial. Elle dispose de ces champs dans 48 cas. Une durée de lot peut s’y glisser. Sur les 50 premiers, son erreur absolue médiane atteint 469 jours contre 372 à trois ans. Le gain de couverture dans une fenêtre étroite ne garantit donc pas une meilleure date centrale.

Ces règles ont été explorées après lecture du corpus. Les 32 cas supplémentaires ne constituent pas une validation indépendante. Le calcul est conditionné à un retour observé. Il ne mesure ni les fausses alertes sur les milliers de séries sans retour identique, ni la probabilité d’exercice d’une option. Pour la veille, une date anniversaire justifie une vérification des pièces, jamais l’annonce d’un futur marché.

## Quel acheteur a contracté ? · P1.1.23

[189 mentions](acheteurs21.csv) · [111 libellés, réponses et empreintes](sources_acheteurs21.csv)

Les 189 mentions correspondent à 91 avis. Les organisations sont extraites par les identifiants internes des parties acheteuses. Les sigles et noms normalisés sont recherchés dans l’Annuaire des entreprises. Une seconde voie interroge directement les identifiants documentés, dont le [SDMIS](https://annuaire-entreprises.data.gouv.fr/entreprise/286912001), le [SYANE](https://annuaire-entreprises.data.gouv.fr/entreprise/257400085) et la [communauté d’agglomération d’Arles](https://www.banatic.interieur.gouv.fr/intercommunalite/241300417). Les résultats de recherche sont limités à dix. Le statut actuel et le contrôle arithmétique ne garantissent pas la situation historique.

167 mentions ont un candidat unique parmi les correspondances retenues, pour 69 SIREN distincts. Vingt lignes multi-organismes restent sans attribution univoque. Pour les deux autres, Hôpitaux de Provence et NEOMA Reims, il faut distinguer le porteur juridique, les bénéficiaires et les entités domiciliées à la même adresse. Aucun siège n’est automatiquement imputé comme établissement signataire.

La [cour d’appel de Toulouse, 13 décembre 2022, RG 21/01015](https://www.courdecassation.fr/decision/639c1ddf78b63d05df130e71) établit le changement de dénomination de Total Marketing France en TotalEnergies Marketing France sous le même numéro 531 680 445. Cette pièce lève la réserve de nom des avis 24-51839 et 26-32336 du [cycle 20](recoupement20.csv). Elle ne remplace pas l’acte d’engagement.

## Paiements et coûts · P0.1.20 et P0.3.13

[Clôtures québécoises](clotures21.csv) · [Sept fichiers mensuels](quebec21.csv) · [Documentation du SEAO](https://donneesquebec.ca/recherche/dataset/systeme-electronique-dappel-doffres-seao)

Faute de dix décomptes français comparables à Furiani, une série étrangère distincte teste le rapprochement. Les avis d’octobre 2023 à avril 2024 sont rapprochés des contrats dont la fin a été publiée en avril 2024. Les deux références, le nom du titulaire et le numéro d’entreprise du Québec doivent coïncider. Les clés multiples, révisions repérées, montants non positifs et dates incohérentes sont exclus. Parmi 642 rapprochements admissibles, 194 commencent et se terminent en 2024. Les dix premiers par numéro présentent six montants finaux identiques au montant initial, deux hausses et deux baisses, en dollars canadiens.

Le champ montantfinal vient du fichier Contrats. Le champ montanttotalcontrat de l’avis initial, nul ici, reste distinct. La clôture publiée ne documente ni les virements individuels, ni la réception sans réserve, ni le motif de fin. Ne pas additionner ces montants aux paiements français.

[Contrôle des cinq divergences](ecarts21.csv) · [Charges et personnel des onze établissements](charges21.csv) · [Rapport de la chambre régionale des comptes, tableaux 2 et 8 et annexe 6](https://www.ccomptes.fr/sites/default/files/2026-06/BFR2026-18.pdf#page=122)

Le tableau 2 confirme les cinq volumes litigieux. Aucun ne donne la moyenne publiée par simple arrondi au centime. À Autun, 192 835,12 € pour 68 082 repas donnent 2,83 €. Pour retrouver 2,79 € à achats inchangés, il faudrait entre 68 993 et 69 240 repas. L’écart entre les achats et le produit du tarif moyen publié par le volume atteint 2 886,34 €. Il ne représente pas une perte comptable. Des consommations de stocks ou des périmètres différents restent à établir.

Les équivalents temps plein de restauration sont documentés séparément. Les deux désaccords de volume à Mancy et Quetigny suspendent le calcul du résidu pour ces sites. Les charges de personnel, d’énergie et d’amortissement non ventilées restent vides. Les cinq causes comptables demeurent ouvertes.

## Traces d’activité · P1.3.9 et P2.8

[Captures historiques](archives21.csv) · [Six relevés du réseau](charge21.csv) · [Messages par point](etats21.csv) · [Schéma dynamique national](https://doc.transport.data.gouv.fr/type-donnees/infrastructures-de-recharge-de-vehicules-electriques-irve/donnees-dynamiques)

Pour chaque fenêtre de 90 jours, le service de disponibilité de la Wayback Machine a été interrogé au milieu de la fenêtre lorsque le catalogue indiquait un site. Sur 108 fenêtres, 22 ont une adresse concordante et une capture de statut 200 pour onze services, 37 présentent une autre adresse ou une date extérieure, neuf ne renvoient rien et 40 manquent d’adresse. Une capture de la page liée, parfois institutionnelle, ne prouve ni le fonctionnement du produit ni la version déployée. Une absence de résultat n’établit pas une interruption.

Les six fichiers nationaux du 29 décembre, entre 22 h 31 et 22 h 44 UTC, couvrent les 1 122 identifiants du Calvados. Le journal conserve le premier état puis tout changement de message, y compris d’occupation ou d’horodatage. Les 98 points initialement hors service passent à 99. Le point FRS14EZID3034CP1 apparaît libre et en service dans le premier fichier puis hors service avec un message daté de 22 h 39 min 12 s UTC. Le dernier relevé ne montre aucun rétablissement. Les heures de collecte proviennent de la fin d’écriture locale des fichiers et les heures de message de l’opérateur. Certains messages sont anciens. L’état hors service peut correspondre à une maintenance. L’observation ne couvre pas la période antérieure au changement de prestataire. Aucune durée moyenne ni causalité n’est estimée.

## Reconstructions à cache npm vide · P1.2.9

[Mesures sur stockage temporaire en mémoire](mesures21.csv) · [Autre série sur le volume de travail](chronometre21.csv) · [Empreintes des journaux de la série en mémoire](journaux21.csv)

| Composant | Extraction | Installation | Construction et base | Contrôle | Total |
|---|---:|---:|---:|---:|---:|
| Agréments | 0,11 s | 55,25 s | sans compilation séparée | 24,25 s | 79,61 s |
| Estime | 1,19 s | 102,47 s | 205,37 s | 0,63 s | 309,65 s |
| Suite territoriale | 2,10 s | 80,47 s | 164,61 s | 3,84 s | 251,02 s |

Les intervalles sont arrondis indépendamment. Agréments inclut les migrations dans le contrôle des 44 tests. Estime compile en production avec des avertissements de taille de feuilles de style et passe dix contrôles ciblés. La Suite charge des données d’exemple, démarre et répond sur la page partenaires après une première tentative de connexion infructueuse. Seule cette dernière mesure inclut une réponse HTTP de l’application démarrée.

La série sur le volume de travail a été lancée en premier avec dix connexions npm au maximum. Agréments et la Suite aboutissent en 364,84 et 125,53 secondes. La compilation d’Estime se termine par le signal 9 après 487,78 secondes au total. Le contrôle n’a pas eu lieu et sa durée nulle ne signifie pas une exécution instantanée. La cause du signal reste inconnue. La série en mémoire utilise 35 connexions. Les deux séries et d’autres traitements ont partagé des ressources. Les différences ne permettent pas d’isoler l’effet du cache. Les archives, Node et PostgreSQL sont préinstallés. Aucune mesure n’inclut le temps humain d’appropriation.

## Reproduire les calculs

Depuis la racine, avec Python 3.12, curl, pdftotext et Node. Utiliser un répertoire cache distinct pour les tests applicatifs, en environnement jetable, avec les [prérequis du cycle 19](ETUDE_19.md). Les fichiers zip du [manifeste](quebec21.csv) doivent garder les noms locaux indiqués. Le rapport CRC est enregistré sous crc2. Les données BOAMP complètes sont obtenues par scripts.collecte12 avec les identifiants de recoupement20.csv pour les lignes sans acheteur. Les scripts de recherche consultent des services dont les réponses évoluent. Conserver les anciens fichiers de mesure avant toute nouvelle collecte. L’édition du site suppose la version 20 dans dist.

```sh
mkdir -p cache/bo
python -m scripts.archives21 > cache/reseaux
python -m scripts.retours21 cache
python -m scripts.previsions21 cache/bo
python -m scripts.durees21 cache/bo
python -m scripts.acheteurs21 cache
python -m scripts.finances21 cache/avril.zip
python -m scripts.charges21 cache/crc2
python -m scripts.archives_services21 cache
python -m scripts.chronometre21 cache
python -m scripts.edition21 dist
python -m pytest tests/test_cycle21.py
node tests/publics21.cjs
node tests/decision20.cjs
```

Pour une nouvelle observation, utiliser scripts.charge21 avec des chemins successifs de fichiers nationaux conservés dans l’ordre de collecte. Chaque chemin absent déclenche une requête immédiate. La source courante ne permet pas de récupérer ses versions antérieures. Le journal et les tests permettent de reconstituer les six états publiés sans télécharger les fichiers nationaux.

Les vérifications reposent sur les empreintes des fichiers, le rapprochement des lignes sources et la reprise des calculs par des tests distincts. Aucune lecture professionnelle extérieure n’a été réalisée.
