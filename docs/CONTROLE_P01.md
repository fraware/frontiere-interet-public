# Comment vérifier les quatre dossiers

[Vue des observations](CORRESPONDANCES.md) · [Programme](PROGRAMME_2027.md) · [Modèle existant](MODELE_DONNEES_V0.2.md)

Première lecture du 27 décembre 2026. Base du dépôt `5b87b4845fd6f29e124e3bf47b2f475dc137b42d`. Trois tâches et un avis, soit onze observations historiques et une notice. Ces objets ne forment pas un échantillon de quatre besoins confirmés.

## Correspondance avec le modèle

| Objet du modèle | Source de référence | Traitement |
|---|---|---|
| Cas et capacité | [Tâches](../capacites/taches.csv) | FAC, TEL et FCR gardent unité, périmètre, appui, épreuve et critère. FAC et TEL partagent une régie. |
| Source et chronologie | [Pièces](../capacites/sources.csv) et [observations](../capacites/observations.csv) | Chaque relation va du dossier au constat, puis aux pièces ordonnées. Conserver la précision du fait ou du document et le repère initial. Date de collecte inconnue pour ces six pièces. |
| Besoin possible | [Métadonnées de la journée](../institutionnel/besoins_publics/historique_boamp/2026/08/2026-08-03.json) et [archive](../institutionnel/besoins_publics/historique_boamp/2026/08/2026-08-03.jsonl.gz) | L’acheteur publie une consultation. Son intention au-delà de l’objet et les compétences disponibles restent inconnues. |
| Décision et résultat | [Lectures](../capacites/releve/lectures.csv) et [cas pilotes](SIX_CAS_PILOTES_BOAMP_2026-10.md) | Questions proposées pour l’enquête. Résultat d’épreuve nul au sens JSON (inconnu). Aucune entrée créée dans la base opérationnelle. |

## Contrôle des passages

Pagination à partir de 1. Les repères corrigés sont propres à cette vue. Les fichiers d’origine restent intacts.

| Pièce | Passage relu et portée | Limite ou correction |
|---|---|---|
| [P01](https://www.ccomptes.fr/sites/default/files/EzPublish/Rapport-d-observations-d--finitives-et-sa-r--ponse_7.pdf#page=22) | Pages 22–23, note 14 et sections 3.1.1.2 et 3.1.2. Facturation pour la régie, déploiement par rive et deux marchés de supervision sur trois ans. | La note 14 figure p. 22. Le contrôle date les bascules au mois. Les deux marchés transitoires couvrent quatre domaines. |
| [P02](https://www.eaudeparis.fr/sites/default/files/2022-05/LivreRemunicipalisation.pdf#page=43) | Calendrier p. 43 relu visuellement. Formation en mars 2011, bascules les 1er juillet et 1er octobre. | Les 400 utilisateurs et plus concernent le système entier. La fin de couverture par rive et la mise en service sont deux événements distincts. |
| [P03](https://cdn.paris.fr/paris/2022/06/15/7f18483d9217a3cfb67d99be0658fd92.pdf#page=19) | § 2.2, p. 18 imprimée, PDF 19. Quatre factures par an, largement fondées sur la télérelève. | Décembre 2013 date le rapport. La fréquence ne mesure pas l’autonomie. |
| [P04](https://www.ccomptes.fr/sites/default/files/2017-09/IDR2017-41.pdf#page=27) | § 4.1.2, p. 25/65 imprimée, PDF 27. Systèmes et personnels historiques indispensables aux équipements hérités. | Le 1er janvier 2010 est le repère de reprise de P01. Aucun essai daté ce jour dans P04. Le texte ne décrit pas l’état actuel. |
| [P19](https://www.senat.fr/rap/r24-807-2/r24-807-2_mono.html) | Audition du 3 avril 2025, intervention de Stéphane Lardy sur les simulations en R. | Début déclaré au mois. Ni jour exact ni date de résolution. |
| [P20](https://www.senat.fr/rap/r24-807-1/r24-807-121.html) | Encadré sur France compétences, octobre 2024 et mention explicite de l’audition. [Dépôt du tome I](https://www.senat.fr/rap/r24-807-1/r24-807-1.html) le 1er juillet 2025. | Le détail sur les simulations figure dans P19. P20 reprend la même déclaration. Le retrait de P19 impose de revoir les trois lignes FCR. |
| [26-77392](https://www.boamp.fr/pages/avis/?q=idweb:26-77392) | Archive normalisée collectée le 9 octobre 2026. [Reproduction France Marchés](https://www.francemarches.com/files/BOAMP/26-77392.html), sections 1, 2 et 4, référence SGDSN_BAM_2026_12. | Original en ligne non relu directement. La reproduction ajoute « issue » avant « du groupe ». Le 3 août est la parution dans l’archive et l’envoi dans la reproduction. La copie dérive du même avis. |

L’avis ne suffit pas à engager un investissement. Rechercher la consultation complète, son éventuelle attribution et la répétition de la demande auprès d’autres acheteurs. Le contrôle des deux empreintes et des 161 identifiants distincts établit la cohérence interne de cette archive. Il ne prouve ni son exhaustivité historique ni l’authenticité des documents distants.

## Reproduction locale

Depuis la racine, Python 3.12 testé, bibliothèque standard. La dernière commande produit une vue candidate à comparer avant toute mise à jour.

```sh
python -m unittest discover -s tests -p test_correspondances.py
python -m scripts.correspondances --verifier
python -m scripts.correspondances > dossiers.json
python -m scripts.correspondances --markdown > proposition.md
```

Le contrôle compare la vue et l’empreinte de tous les champs à l’édition enregistrée. Examiner la différence avant de remplacer cette édition. La liste de retrait signale les observations à réexaminer, y compris les compléments. Elle ne modélise aucune indépendance statistique. Le rapprochement P19–P20 est explicite et limité à cette édition.

Les trois écarts calendaires ont aussi été recalculés avec SQLite par différence de jours juliens, en énumérant les 31 départs possibles d’octobre 2024. Cette vérification arithmétique partage les dates d’entrée. La lecture des pièces reste distincte de la reproduction logicielle et d’une double lecture humaine indépendante, encore à organiser.
