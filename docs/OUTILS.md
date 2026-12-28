# Instruments de décision · Édition expérimentale

[Édition suivante](../demande/ETUDE_10.md) · [Protocole des trois services](PILOTES_10.md)

[Programme](PROGRAMME_2027.md) · [Observatoire annuel](../demande/ANNEE.md) · [Grille de séance](SEANCE.md)

## Essayer la relève

Ouvrir [la page de relève](../site_frontiere/releve.html) depuis une copie du dépôt et suivre « Diagnostic local ». Le [formulaire autonome](../site_frontiere/diagnostic.html) fonctionne également directement depuis un fichier. Ne saisir que des codes. Le calcul porte sur les essais cochés, sous la responsabilité du service. L’export JSON est volontaire. Le bouton Effacer réinitialise la page. Les exports, les impressions, les fonctions de mémorisation du navigateur et les extensions restent sous le contrôle de l’utilisateur. Pour un essai confidentiel, travailler hors connexion avec un navigateur dédié.

Le formulaire contrôle le calendrier, le pilote de relève, les lots, les pièces, le témoin et les critères de réussite. Il applique les mêmes priorités que le calcul Python, y compris le remplacement du résultat de relève par une réserve sur le pilote si nécessaire. Examiner les critères en défaut avant toute décision, même lorsque le verdict est indéterminé. Un résultat favorable ne vaut que pour la tâche et les lots étudiés.

## Chiffrer une option

[Simulateur](../site_frontiere/couts.html) · [Repères économiques et sources](ARBITRAGES_VERIFIES.md)

Les cinq décisions utilisent un calcul commun. Saisir des coûts complets en euros constants et une durée entière. L’alternative qui économise des charges au prix d’un investissement doit rester soutenable pendant la transition. Comparer les coûts actualisés, puis examiner le seuil de charges et la sensibilité. Ne pas appliquer ce modèle si les volumes, la qualité ou les profils de flux divergent sensiblement. Les références historiques éclairent le périmètre, elles ne remplissent aucune case.

Dans l’exemple fictif, le maintien coûte 150 000 € sur trois ans au taux nul. L’option B coûte 147 000 €. À 39 000 € de charges annuelles, les deux options s’équilibrent. Une variation de 20 % autour de 38 000 € fait passer l’écart de −25 800 à +19 800 €. La question décisive devient la crédibilité du devis annuel.

## Identifier une équipe à interroger

[Répertoire de douze réalisations](../demande/competences.csv). Filtrer par mission, puis lire la période, le passage, la nature de la preuve et l’épreuve proposée. La mission est formulée par le corpus. Une attestation de conformité, une mise en service et un essai de laboratoire ont des portées différentes. Les dates de document sont distinguées des dates de fait. Toutes les disponibilités restent inconnues. Pour la simulation, commencer par INE01 et demander une démonstration sur un nouveau barème. Pour l’apprentissage d’un outil, MAN03 informe sur la formation et laisse la reprise de la maintenance ouverte. Aucune personne n’est classée. L’utilité par rapport à la recherche habituelle reste à mesurer sur des demandes réservées.

## Contrôles

Depuis la racine, régénérer le diagnostic par `python -m scripts.outils_locaux` après toute modification du formulaire ou des règles. Exécuter `python -m pytest tests/test_programme_annuel.py`. Avec Playwright Python et Chromium installés, lancer `python -m scripts.verifier_outils_locaux`. La variable CHROMIUM accepte le chemin d’un exécutable local. Le test compare 820 entrées synthétiques au moteur Python, vérifie l’export, l’effacement, les deux largeurs d’écran, les requêtes observées et neuf scénarios économiques. L’ouverture manuelle de liens de sources quitte la page.

Ces pages sont intégrées aux fichiers statiques de la branche. La mise en production et l’essai par un professionnel sont deux étapes distinctes à confirmer.

### Décomposer le risque de transition

Le simulateur sépare désormais l’investissement direct, la transition et la sortie. Les charges annuelles complètes ajoutent aux charges courantes l’appui indispensable et la probabilité annuelle de perte de compétence multipliée par le coût de reconstitution. Dans le même exemple, l’écart direct de −4 000 €, la transition de +10 000 €, l’appui de −6 000 € et la perte attendue de −3 000 € produisent l’écart total de −3 000 €. Sans incident, les options sont à égalité. Ne pas compter deux fois une formation déjà comprise dans la transition ni une prestation incluse au devis. Les risques durables ou corrélés nécessitent des scénarios distincts.
