# Vérifier les sources et mesurer l’effet de leur retrait

27 décembre 2026 · [Registre des 50 tâches](FILIATION.md) · [Programme](PROGRAMME_2027.md) · [Quatre dossiers initiaux](CORRESPONDANCES.md)

## 1. Que sait-on de la consultation du SGDSN ?

**Décision à instruire.** Avant d’investir dans une offre récurrente, retrouver le résultat de la procédure et un second achat comparable. Une consultation expérimentale et son changement de calendrier ne constituent qu’une demande observée.

| Source consultée | Élément établi | Portée |
| --- | --- | --- |
| [BOAMP 26-77392](https://www.boamp.fr/pages/avis/?q=idweb:26-77392), annonce complète | Envoi et publication le 3 août 2026, référence SGDSN_BAM_2026_12, CPV 72222300. Estimation de 60 000 à 110 000 € HT. | Le titre court omet le mot « issue » présent dans l’objet détaillé du même avis. Aucune divergence de fond avec la reproduction sur ce point. |
| [PLACE, première vue de la consultation 3049459](https://www.marches-publics.gouv.fr/app.php/entreprise/consultation/3049459?orgAcronyme=d2v) | Expérimentation SEPIA, procédure adaptée de services sans allotissement. Échéance au 15 septembre 2026 à midi, heure de Paris. | La référence, l’entité et l’objet concordent avec le BOAMP. |
| [PLACE, vue de téléchargement](https://www.marches-publics.gouv.fr/index.php?id=3049459&orgAcronyme=d2v&page=Entreprise.EntrepriseDemandeTelechargementDce) | Même référence, date limite affichée au 22 septembre 2026 à midi, heure de Paris, indiquée comme dépassée. | Écart de sept jours. Le jour et la cause du changement ainsi que l’acte rectificatif restent inconnus. Les pages dynamiques évoluent. |
| [Archive DILA normalisée](../institutionnel/besoins_publics/historique_boamp/2026/08/2026-08-03.json) | Le champ archivé indique le 15 septembre à 12 h UTC, soit 14 h à Paris. | Deux heures de décalage avec la première vue PLACE. Conserver la valeur brute et retenir 10 h UTC pour le midi parisien constaté. Le stade d’introduction de l’écart reste inconnu. |

Les deux états ont été lus dans des rendus de dates de collecte différentes. Ils ne constituent pas deux procédures. Les données de PLACE sont transcrites dans le programme, qui recalcule les heures. Il ne consulte pas PLACE en direct. Les pièces techniques du dossier de consultation et l’éventuel contrat signé ne font pas partie des pièces vérifiées.

### Recherche des suites

Le [programme](../scripts/suivi_sepia.py) contrôle les 60 journées consécutives du 3 août au 1er octobre inclus. Vérification des deux empreintes par journée, de la taille compressée, des dates, des effectifs et de l’unicité des identifiants. Les 17 084 notices comprennent 15 383 avis initiaux, 1 678 rectificatifs, 19 modifications et 4 annulations. La journée initiale en contient 161. Les 59 suivantes en contiennent 16 923.

Sur l’identifiant, l’acheteur et l’objet, rechercher le numéro de l’avis, le sigle ou le nom du SGDSN, le SIRET 11000201100044, SEPIA, la référence interne et un fragment distinctif de l’objet. Une seconde recherche porte sur les lignes brutes. Les deux méthodes retrouvent l’avis initial et [26-87786](../institutionnel/besoins_publics/historique_boamp/2026/09/2026-09-11.json), un achat de bancs d’injection de fautes du 11 septembre, écarté pour objet différent.

Les notices ne comprennent pas tout le texte ni tous les identifiants. L’archive s’arrête neuf jours après la seconde échéance et ne constitue pas un registre d’attribution. La recherche publique complémentaire sur la référence exacte et sur le couple SEPIA–SIRET avec les termes attribution, titulaire et notification n’a pas permis d’identifier une décision d’attribution. Un intitulé modifié ou une publication ultérieure peut échapper à ces recherches. **Attribution, montant payé, renouvellement et besoin de capacité interne demeurent inconnus.**

## 2. Que couvrent les 145 observations ?

Le [registre](FILIATION.md) reprend les neuf tâches initiales et les 41 de l’extension. Les 102 faits, 23 dates documentaires et 20 jalons produisent 145 liens principaux et 19 complémentaires vers 70 pièces. Le marché SGDSN est traité séparément. La date de relecture ne remplace jamais celle d’un événement.

Les [notes de lecture](../capacites/filiation/lectures.csv) décrivent le passage ou le point examiné pour chaque pièce. 66 pièces ont été examinées sur le rendu de leur document ou page, trois via des passages indexés des originaux (P05, P06, P54) et une à la révision Git citée (P67). Les trois accès indexés sont à renouveler sur les originaux avant archivage. Les extraits consultés ne prouvent pas l’intégrité du fichier distant. Les contrôles portent sur les passages pertinents et les dates, pas sur l’intégralité de chaque publication. La relecture reste celle d’un seul processus de recherche.

| Réserve | Traitement |
| --- | --- |
| PAY04 | La réponse de la régie, PDF 72, indique un délai global de 24 jours à fin juin 2014. Attribuer ce nombre à la régie, distinctement du constat de la chambre. |
| OCS01 | [La notice de presse de l’IGN](https://www.ign.fr/espace-presse/grace-lia-lign-vigie-du-territoire) situe le dossier en septembre 2024. C’est une date éditoriale. |
| ESP01 et ESP02 | Les deux publications mentionnent les deux événements. Les bulletins P17 et P18 datent la météo, pas le calcul. |
| INE03 | L’Insee explique l’absence d’exercice en 2025. Le codage historique « fait » est conservé avec la trace « sans_objet ». Aucune exécution supplémentaire ne doit en être déduite. |
| BAN02 et DOS02 | Les mois d’arrêt divergent dans chaque fiche. Conserver l’année et les formulations concurrentes. |
| URV02 et URV03 | Le suivi de projets est décrit. La conservation intégrale de l’historique n’a pas été éprouvée. |
| ONP01 | 2007 selon la Cour, 2008 selon le Sénat. P53 est une contradiction sur l’année, pas une confirmation. |
| SCR04 à SCR06 | Abandon, suspension temporaire et succession par XPN sont des qualifications attribuées à leurs auteurs. La continuité du périmètre reste à démontrer. |
| RAD01 et RAD04 | P58 documente l’année, P63 précise le mois et les dommages, P64 parle de destruction. Nouméa et Tiébaghi restent distincts. |

## 3. Que change la prise en compte des compléments ?

Le calcul conserve les 77 paires de faits dont les intervalles sont disjoints. Une année ne devient pas un jour précis. Le décompte porte sur les tâches ayant au moins une paire admissible, jamais sur une combinaison de critères obtenus sur des paires différentes.

| Critère | Pièces principales seules | Avec les compléments et reprises consignées |
| --- | ---: | ---: |
| Pièces distinctes, puis ensembles de pièces disjoints | 13 | 10 |
| Producteurs distincts, puis ensembles de producteurs disjoints | 8 | 6 |

Les trois tâches exclues au critère des pièces sont TEL, INE et ONP. Pour les producteurs, INE01 et INE03 partagent P09, ONP01 et ONP02 partagent P53. Sur les 17 paires à producteurs principaux distincts, 12 subsistent. FAC et MAN conservent une autre paire. Pour FAC, la paire restante compare délégation et formation. Elle ne démontre pas deux facturations réussies.

L’inventaire des [liens documentaires](../capacites/filiation/liens.csv) sépare les reprises attestées des notices, formulations proches, divergences et changements de périmètre. Seules les reprises attestées propagent le retrait de l’amont vers l’aval. P20 renvoie à P19. P26 et P27 partagent une formulation sur la fermeture du 9 février 2024. La proximité justifie une vérification, pas une fusion. P56 conserve sa propre date éditoriale. Les liens sémantiques sont renseignés après lecture, pas inférés automatiquement.

Le contrôle automatique examine les citations communes, les chemins de reprise, les libellés de producteurs et les adresses proches. Les libellés suivent le corpus, sans résolution systématique des tutelles, auteurs ou informateurs communs. Les résultats constituent un test de sensibilité documentaire. Ils ne mesurent ni l’autonomie réelle ni l’indépendance statistique.

**Priorité de collecte.** Retirer P51 ferait perdre leur dernière paire de faits à six tâches et leur dernière paire à producteurs disjoints à LOU et PNJ. Rechercher d’abord des pièces d’exécution propres aux projets concernés. Retirer P44 affecterait trois tâches de Montpellier. Un retrait suspend toutes les lignes touchées, même lorsqu’un complément apporte seulement du contexte. Il s’agit d’une hypothèse conservatrice.

## Reproduire et contester

Depuis la racine, Python 3.12 testé, base de fuseaux IANA disponible pour Europe/Paris. Le contrôle local ne télécharge aucun document. Le JSON contient les 145 relations, les motifs des liens, les 77 paires, les 70 retraits et les éventuels doublons d’adresse à examiner.

```sh
python -m scripts.filiation --verifier
python -m scripts.filiation > filiation.json
python -m scripts.suivi_sepia > suivi-sepia.json
python -m unittest discover -s tests -p test_filiation.py
python -m pytest tests/test_capacites.py tests/test_panel.py tests/test_releve.py tests/test_correspondances.py tests/test_filiation.py
```

Trois calculs examinent les mêmes dates. La première méthode réemploie le panel et ses intervalles, la seconde reconstruit les périodes en SQL à partir des CSV, la troisième compare les préfixes ISO à la précision commune. Le contrôle SQL compare aussi les pièces, les producteurs et les effets de chaque retrait. Ces calculs partagent les mêmes fichiers et les mêmes choix documentaires. Une erreur commune de transcription reste possible.

Après correction, produire une vue candidate avec `python -m scripts.filiation --markdown`, examiner le changement de chaque paire et conserver la justification dans le registre. La double lecture humaine et les épreuves opérationnelles restent à conduire.
