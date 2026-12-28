# Que reste-t-il quand on retire les quatre principales pièces ?

27 décembre 2026 · [Programme](PROGRAMME_2027.md) · [Détail des 28 lectures](CONTRE_ENQUETE.md) · [Cinq décisions et leurs précédents](PROBLEMES.md)

Sur 50 tâches, 34 disposent de deux faits sur des périodes disjointes. En retirant simultanément P01, P44, P51 et P58, **20 conservent une telle paire**. Le calcul retire aussi toute observation qui cite la pièce comme complément ou la reprend par un lien connu. Les 145 observations d’origine sont conservées pour rendre ce scénario réfutable.

## P0.1.4 · Les réserves qui changent une décision

| Objet | Résultat et limite | Pièce décisive à obtenir |
|---|---|---|
| Eau de Paris | [BOAMP 24-144819](https://www.boamp.fr/telechargements/FILES/PDF/2024/12/24-144819.pdf), objet et § 6.1.2. Marché 2023a0225 conclu le 20 décembre 2024 avec SUEZ Smart Solutions. Réversibilité et transfert prévus. La continuité avec les contrats de 2011 reste inconnue. | Procès-verbal de reprise, anomalies restantes et exercice effectué par la régie. |
| SGDSN | [Avis 26-77392 et PLACE](AUDIT_P01.md). Recherche renouvelée sur SGDSN_BAM_2026_12, SEPIA et attribution dans les résultats publics indexés, y compris BOAMP, PLACE et données essentielles. Aucune suite identifiée. L’archive contrôlée de 17 084 notices finit le 1er octobre 2026. Aucune extraction exhaustive des attributions. | Historique des rectifications, dossier de consultation et décision de notification ou d’abandon. Ne retenir aucune recette. |
| P05 | DINUM, 2021-CMR-047, p. 2. Réception interne et retour sur Nubo à préciser. | PDF original contrôlable et procès-verbal de recette. |
| P06 | DGFiP, fonctionnement et résultats. Vérification humaine déclarée avant relance. Le nouvel accès au rendu a renvoyé une page de maintenance. | Original et traces agrégées du contrôle. |
| P54 | Actu Défense du 11 février 2021, p. 2. Annonce du 8 février. | Original et rapprochement du dernier cycle. |

Pour ces trois PDF, nouvelle lecture du texte indexé des [publications officielles](FILIATION.md). L’intégrité des originaux reste à contrôler. Les autres réserves de [l’audit initial](AUDIT_P01.md) restent applicables. Les 24 nouvelles références ont fait l’objet de lectures ciblées, sans dépôt de copies certifiées.

**Contre-vérifications.** R21 indique 2022 pour le service collectif 215058, avec données publiées sans vérification. R05 et R06 situent l’extension métropolitaine en 2023. Demander la convention et les périmètres avant rapprochement. R24 documente la création de l’opérateur en 2007, R12 la construction du logiciel en 2009. Le désaccord sur le lancement ONP en 2007 ou 2008 subsiste. R23 décrit un incident de 2017 différent de celui de R15 en 2016. R22 et l’annonce du GART ne suffisent pas à dater le premier jour d’exploitation par le repreneur.

## P0.1.5 · Qui a produit le renseignement ?

Les [18 observations](../capacites/contre_enquete/origines.csv) des 12 paires à producteurs disjoints couvrent FAC, LOU, MAN, PNJ, SCR et TRA. Pour chacune, distinguer éditeur, déclarant, registre primaire et reprise. Exiger deux chaînes de collecte identifiables et distinctes pour conclure à l’indépendance. **Aucune des 12 paires ne satisfait ce niveau de preuve à ce stade.** La dépendance n’est pas davantage établie dans chaque cas. Surtout, deux faits successifs ne corroborent pas automatiquement le même événement. Hors de ces paires, P20 reprend explicitement P19.

## P0.1.6 · Ce qu’on peut reconstruire

| Correspondance des deux repères | Tâches | Conséquence |
|---|---|---|
| Mêmes événements à la précision initiale | AVI, CAL, FAC, MUS | Quatre chronologies candidates. FAC repose sur P02 seul et AVI sur R18 seul. CAL et MUS mobilisent chacune deux publications. |
| Au moins un périmètre réduit | MAS, MPE, PNJ, SRH | Restreindre l’assertion avant tout rapprochement. |
| Autre chronologie | CAS, LOU, ONP, PAS, PAY, TEL | Conserver séparément. PAS-A date un bilan des tests. PAY repose sur un seul rapport. |

Le scénario élargi atteint **24 sur 50** en acceptant uniquement les quatre premières reconstructions. Il mesure la datation de deux événements. Il ne démontre ni autonomie ni indépendance. Avec une pièce de remplacement supplémentaire retirée parmi P02, R18, R19, R20, R07 et R08, trois de ces quatre reconstructions subsistent, à sélection fixe. Ce dernier calcul concerne uniquement les quatre paires proposées. Le récit de formation à Montpellier et les baromètres de satisfaction, par exemple, n’établissent pas la qualité du traitement écrit.

## Reproduction et suite

Depuis la racine, exécuter les contrôles ci-dessous. Le premier reconstruit les relations initiales. Le deuxième compare la vue au registre. Le troisième exporte les rapprochements, dont les qualifications de portée saisies manuellement. Les tests vérifient aussi les lots. Aucun programme ne certifie l’interprétation du texte distant.

```sh
python -m scripts.filiation --verifier
python -m scripts.contre_enquete --verifier
python -m scripts.contre_enquete
python -m pytest -q tests/test_contre_enquete.py
```

[P0.6.1 · Organisation de la reconstruction extérieure](../evaluation/contre_enquete/README.md). Aucun lecteur externe engagé, aucune validation extérieure acquise. Pour la prochaine collecte, demander d’abord les preuves de réception d’Eau de Paris et la décision sur SEPIA. Elles changeraient directement les arbitrages 01 et 03.
