# Reconstruction extérieure · protocole 1

**En attente de deux lectures.** Cette enquête porte sur l’extraction libre à partir de 94 adresses (70 initiales et 24 supplémentaires). Elle complète la [vérification guidée de 45 événements](../PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md). Conduire la reconstruction en premier avec des personnes n’ayant pas lu les conclusions. Le dossier d’achat SEPIA suit une recherche séparée.

## Organisation

Un dépositaire extérieur enregistre la révision Git, les empreintes des fichiers, le calendrier, le budget de lecture et les règles de jugement avant distribution. Il recrute deux lecteurs distincts, l’un ayant une expérience de l’analyse d’archives et l’autre de la gestion publique. Documenter séparément rémunération, intérêts, exposition antérieure et refus. En cas d’exposition préalable, conserver la lecture comme informée et remplacer le lecteur pour l’analyse principale. Aucun nom ni retour individuel dans Git.

Remettre seulement [lot_A.csv](lot_A.csv) à l’un et [lot_B.csv](lot_B.csv) à l’autre avec la consigne ci-dessous. Les adresses révèlent parfois un titre ou une date. L’ordre et les codes varient, la sélection est commune. L’empreinte d’édition porte sur la correspondance identifiant–URL, jamais sur le contenu distant. Noter date d’accès, édition et empreinte des fichiers effectivement lus dans un journal privé indexé par code. Si les versions diffèrent, examiner les deux avant attribution d’un désaccord.

## Consigne à transmettre seule avec le lot

Travaillez séparément, sans consulter le dépôt ni ses synthèses. Relevez les événements concernant la production, la transmission, la reprise ou l’arrêt d’une tâche publique, y compris les résultats contraires. Conservez les quatre premières colonnes. Dupliquez une ligne par constat distinct. Utilisez du texte UTF-8 séparé par des points-virgules et conservez les dates comme texte.

- Pour une pièce lue, saisir **lu**, période exacte disponible (AAAA, AAAA-MM, AAAA-MM-JJ, ou **inconnue**, coupe au 22 décembre 2026), nature (**fait** exécuté, **jalon** annoncé, **document** publié, **indetermine**), constat (organisme, tâche, action, périmètre), repère précis, informateur initial ou **inconnu**, puis réserve éventuelle. Distinguer récit rapporté et constat direct. Relever les reprises. Si aucun passage pertinent, indiquer **inconnue**, **indetermine**, « aucun élément pertinent », étendue examinée et **inconnu**.
- Si l’accès échoue, inscrire **inaccessible**, laisser vides les cinq champs suivants et décrire la difficulté dans la réserve. Conserver toute la liste. Rendre le fichier et le journal au dépositaire avant toute discussion.

## Rapprochement après gel

Faire dater et conserver séparément les originaux et leurs empreintes auprès du dépositaire. Exécuter depuis la racine dans un environnement privé avec Python 3.11 ou ultérieur.

```sh
python -m scripts.contre_enquete --rapprocher /prive/A.csv /prive/B.csv > /prive/comparaison.json
```

Le programme contrôle la couverture, les codes, les URL et le format. Deux textes identiques, même indisponibles, restent une égalité littérale. Vérifier le champ deux_lectures puis procéder à l’adjudication humaine. Un troisième lecteur apparie d’abord les constats par tâche, action et périmètre, avant de consulter les dates ou le registre. Il conserve les événements isolés et les informations nouvelles. Pour chaque observation initiale et chaque ligne de remplacement, noter séparément pour A et B le soutien, la contradiction, l’omission ou l’indétermination, la précision de date et la source première. Refaire le calcul des paires et le retrait sur les relevés de chacun. Conserver les deux résultats avant arbitrage.

Publier les nombres de pièces effectivement lues par chacun et ensemble sur 94, puis les doubles soutiens à précision égale, contradictions, omissions et indéterminations sur 145 et sur 28 séparément. Exiger aussi un décompte des ajouts hors registre. Suspendre les décisions affectées par un désaccord sur l’existence du fait, le périmètre ou le sens temporel. Documenter l’arbitrage motivé et les cas irrésolus. L’étude reste conditionnelle à la sélection des sources. Une recherche libre de pièces manquantes constitue une étape distincte.

## P0.6.2 · Session extérieure

État du 27 décembre 2026 · Aucun retour attesté disponible. Les deux lectures, l’arbitrage et les résultats sont en attente. Aucun zéro à imputer aux constats. Le contrôle automatique des adresses reste séparé.

Le dépositaire utilise un répertoire privé neuf et transmet seulement l’archive de chaque personne après vérification de son indépendance. Les deux empreintes du bilan sont celles des retours gelés, distinctes de celles des archives vierges. Les conserver auprès du tiers avant rapprochement.

```sh
python -m scripts.lecture_exterieure --preparer ../session-privee
python -m scripts.lecture_exterieure --bilan ../A.csv ../B.csv "$SHA_A" "$SHA_B"
```

Le bilan calcule la couverture commune, isolée et absente. Il ne valide ni les personnes ni leurs conclusions. Enregistrer hors dépôt pour chaque lecteur son code, sa déclaration d’intérêts et d’exposition, son accord, les dates de remise et de restitution, le temps consacré, l’empreinte attestée et le journal des versions. Pour chaque arbitrage conserver les deux constats originaux, le motif de rapprochement, la qualification du tiers, les désaccords persistants et leur effet sur les décisions. Publier uniquement les agrégats autorisés.
