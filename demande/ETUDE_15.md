# Quel lot a effectivement trouvé un titulaire ?

28 décembre 2026 · [Catalogue v4](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v4/index.json) · [Base SQLite](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v4/frontiere.sqlite)

## Avant de préparer une proposition

Le [SITIV](https://www.boamp.fr/telechargements/FILES/PDF/2026/11/26-109580.pdf), sections 5 et 6, distingue deux achats. La plateforme d’IA générative, lot 1, reste sans lauréat. HIMYDATA obtient le lot 2, accompagnement et pilotage des usages, contrat 2026m03 conclu le 9 novembre 2026. Pour un fournisseur de plateforme, rechercher une nouvelle consultation. Pour un service public, vérifier la solution que le prestataire accompagnera. L’avis ne démontre pas son déploiement.

Le [diagnostic des bornes du réseau Eborn](https://www.boamp.fr/telechargements/FILES/PDF/2026/10/26-104456.pdf) comporte onze lots territoriaux. Dix ont un titulaire. Le premier, SDE03, est clos sans lauréat. La borne du 19 janvier 2027 figurant dans la consultation initiale ne constitue donc pas une échéance de reconduction pour ce lot.

Le [Shom](https://www.boamp.fr/telechargements/FILES/PDF/2026/10/26-94850.pdf) a déclaré sans suite le traitement de données lidar en Nouvelle-Calédonie pour motif d’intérêt général. Compter les avis d’attribution comme des contrats aurait ajouté un achat fictif.

## Ce qui a été compté

Les trois exercices courent du 1er octobre au 30 septembre. La [qualification](lecture15.csv) conserve les 1 198 observations initiales et sépare 138 candidats rétrospectifs. Elle distingue le signal compatible avec une prestation, la prestation connexe, le marché mixte, l’exclusion et le doute. Les [règles](../scripts/registre15.py) ont été établies après examen des intitulés et de cas ambigus. Le classement par défaut reste un signal documentaire. Il ne valide pas chaque prestation et ne constitue pas une lecture extérieure.

| Exercice | Consultations initiales | Signaux | Groupes distincts parmi les signaux | Connexes | Mixtes | Écartées | À préciser |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–2024 | 261 | 190 | 182 | 38 | 4 | 29 | 0 |
| 2024–2025 | 254 | 182 | 173 | 35 | 15 | 21 | 1 |
| 2025–2026 | 243 | 190 | 180 | 30 | 6 | 15 | 2 |

Les 758 consultations donnent 562 signaux et 535 groupes documentaires d’après les renvois et identifiants de procédure du relevé initial. Un groupe peut comporter plusieurs lots ou relances. La couverture lexicale et les changements de publication empêchent d’en déduire une évolution de l’ensemble du marché.

Les 796 avis anciens comprennent 581 signaux, 111 objets connexes, 28 marchés mixtes, 74 exclusions et deux cas à préciser. Les exclusions incluent [le sable de Biscarrosse](https://www.boamp.fr/pages/avis/?q=idweb:23-148744) et [la station BioGNV de Guise](https://www.boamp.fr/pages/avis/?q=idweb:24-88201). Le complément de 138 titres donne 22 signaux, 104 marchés mixtes, six objets connexes et six cas à préciser. Garder cette extension hors de la série initiale.

## Rapprochements et limites

Les 454 identifiants de procédure structurés du corpus ont été recherchés dans le [catalogue DILA](https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/) jusqu’au 27 décembre 2026 inclus. Les 695 réponses comprennent les 675 enregistrements initiaux munis de ces identifiants et 20 autres avis. Avec les 44 renvois directs hors sélection, quatre en commun, on retrouve [60 avis supplémentaires](suites15.csv). Ces avis comprennent 37 antécédents avant octobre 2023 et 15 publications après septembre 2026. Les quatorze nouveaux résultats présentent 27 lignes, dont 23 avec titulaire et quatre sans lauréat. Les [extraits BOAMP](actes15.csv) ont été recoupés sur identifiant de procédure, lot, noms et dates quand ils sont présents. Un même producteur fournit les deux formats.

La base comporte 1 396 avis distincts. Elle inclut les exclusions et les achats connexes pour permettre la vérification. Ses 395 avis de résultat se répartissent en deux ensembles.

- Sur 284 avis européens structurés, 603 résultats de lots distincts par avis, lot et référence de résultat. Pour 553, les renvois explicites relient le lot au contrat, à l’offre et aux organisations. 43 sont clos sans lauréat. Sept restent incomplets. Les 652 lignes d’[attributions](attributions15.csv) tiennent compte de la multiplicité des contrats et offres. Certaines dates de conclusion manquent. Un contrat partagé peut recouvrir plusieurs lots.
- Les 111 autres avis donnent 179 lignes dans les [autres formulaires](formulaires15.csv). Les 67 textes au format FNSimple ont fait l’objet d’une lecture interne sur notice et d’un contrôle des noms ou issues dans le PDF. Dans [la transcription](noms15.csv), le tilde sépare les lots consécutifs et la barre verticale les noms. Les dénominations sont celles relevées dans les textes, parfois abrégées. Leur présence ne certifie pas la composition juridique exhaustive d’un groupement. Les dates d’attribution sont distinctes des dates de notification.

Le [calendrier](calendrier15.csv) conserve 101 lignes de 2027. Une correspondance exige la même procédure, le même identifiant de lot et une publication de résultat au plus tôt le jour de la consultation. Sur 42 lignes reliées à un résultat, 39 comportent un nom. Pour les 59 restantes, la recherche ne suffit pas pour conclure à une absence d’attribution. Les corrections sont signalées à l’échelle de la procédure. Toute date initiale reste indicative. Ni reconduction, ni montant payé, ni service fait ne sont déduits d’un avis.

## Reproduire et interroger

Lecture publique par GET. Résoudre chaque champ fichier depuis le répertoire v4. L’index fournit les empreintes SHA-256, les effectifs et les champs. Les onze tableaux JSON UTF-8 et les tables SQLite correspondent ligne à ligne. Les champs sont textuels et une valeur vide indique une information absente ou sans objet. Dans la table avis, le champ stade reprend le classement éditorial de la série initiale et le code de nature du BOAMP dans les autres séries. Le champ classe de l’avis porte sur l’objet global et ne s’étend pas automatiquement aux lots. La vue decisions regroupe les lignes européennes, la vue consultations dédoublonne les signaux de la série initiale. Les données antérieures des vingt paires sont incluses avec leurs [réserves économiques](ETUDE_14.md).

```sql
SELECT avis,lot,intitule,lecture,noms FROM decisions WHERE avis='26-109580';
SELECT id,lot,acheteur,borne_initiale,controle FROM calendrier15
WHERE controle LIKE 'sans attribution%' ORDER BY borne_initiale;
SELECT a.avis,a.lot,a.titulaires,b.objet FROM formulaires15 a
JOIN avis b ON b.id=a.avis WHERE a.avis='26-87420';
```

Construction depuis la racine du dépôt, Python 3.11 ou 3.12. La première commande utilise uniquement les registres versionnés. Pour la relecture des sources, prévoir curl, pdftotext, jsonschema 4 et SQLite 3.38 ou ultérieur avec JSON. Utiliser un dossier externe au dépôt pour le cache.

```sh
python -m scripts.edition15 SORTIE
python -m scripts.rejouer15 CACHE --collecter
python -m scripts.rejouer15 CACHE
```

Le contrôle repart des identifiants publiés et compare les versions reçues, les relations recalculées et les registres. Les 106 PDF contrôlés ici couvrent 14 résultats récents, 67 formulaires nationaux et les 25 pièces des vingt paires. Les 124 extraits historiques manquants de la série initiale restent indisponibles lors de cette reprise. Les notices structurées correspondantes sont conservées par référence et empreinte. Une mise à jour des sources peut empêcher la reconstruction exacte. Pour une nouvelle recherche prospective, utiliser scripts.registre15 avec --collecter dans une copie séparée, puis examiner les différences avant de changer de version.

Les [dix ressources techniques](technique15.csv) ont été relues à révision fixe, restaurées et recalculées par une deuxième méthode, neuf par interrogation SQLite et une par inspection des contraintes du schéma. Les données d’exemple et ces vérifications internes ne prouvent ni le transfert à une nouvelle équipe ni le maintien effectif d’une compétence. Aucun résultat de terrain ajouté. Aucun coût de personnel imputé.
