# Du titre de l’avis à la déclaration du marché

28 décembre 2026 · [Observatoire](OBSERVATOIRE.md) · [Fichiers, rangs et champs extraits](decp.json) · [État antérieur](../docs/PREUVES.md)

## Eau de Paris · Accord-cadre retrouvé

Dans le fichier consolidé de décembre 2024, la déclaration de rang 87 155 de la liste des marchés porte l’identifiant **202423A02** et le champ **idAccordCadre 2023A0225**. Ce second champ correspond à la référence figurant au § 6.1.2 de [24-144819](https://www.boamp.fr/telechargements/FILES/PDF/2024/12/24-144819.pdf). L’[acheteur](https://annuaire-entreprises.data.gouv.fr/entreprise/eau-de-paris-510611056) est identifié par 51061105600233, le titulaire par 50956139500013.

L’objet porte sur le renouvellement de la connectivité du réseau de télérelève. La date de notification du 20 décembre 2024 coïncide avec la date de conclusion de l’avis. Une offre reçue, durée de 48 mois, 4 M€ déclarés, prix mixte et exécution par bons de commande. La publication des données est datée du 24 décembre. Aucune preuve du montant des commandes, du versement d’une avance ni de la réception d’un transfert. Les deux publications peuvent dériver du même enregistrement acheteur.

**Contrôle négatif.** La référence 2023A0225L00 rencontrée en janvier 2025 et janvier 2026 concerne un abonnement à des données de presse. Acheteur différent et objet incompatible. Une recherche par préfixe seule aurait fusionné deux marchés.

**Pièces manquantes.** Demander au service achats cité dans l’avis l’acte d’engagement et les annexes de réversibilité de 2023A0225, le relevé des bons émis, les livrables de transmission et les éventuels procès-verbaux de réception. Ne pas traiter la déclaration comme le contrat signé.

## Trois contrôles de comparabilité

| Avis | Entrée de contrôle dans le fichier d’août 2026 | Lecture |
|---|---|---|
| [26-77254](https://www.boamp.fr/telechargements/FILES/PDF/2026/08/26-77254.pdf) · imagerie médicale | Rang 44 692, 2026S06064. Même acheteur, référence, date et SIREN du titulaire. | 2,4 M€ déclarés, également plafond dans le descriptif. Le résultat présente 157 932 € comme offre et comme maximum. Écart à clarifier avant comparaison. |
| [26-80227](https://www.boamp.fr/telechargements/FILES/PDF/2026/08/26-80227.pdf) · Paris | Rangs 50 270 et 50 271. Acheteur 21750001600019, notification le 4 août et SIREN concordants. Les formes longues apparaissent aussi en octobre, rangs 99 534 et 99 615. | Les 560 000 et 540 000 € déclarés coïncident avec les plafonds. Le lot 2 indique une offre de 334 000 €. Ne pas additionner les formes courtes et longues, ni les mois successifs. |
| [26-77653](https://www.boamp.fr/telechargements/FILES/PDF/2026/08/26-77653.pdf) · Vichy | Rang 35 685. Référence proche et objet voisin. Rapprochement provisoire. | L’avis donne 2,6 M€ et une conclusion en juin. La ligne donne 650 000 € et une notification en août. Le facteur quatre est compatible avec quatre périodes de douze mois. Cette interprétation reste à vérifier. |

## SEPIA et réserves d’accès

[26-77392](https://www.boamp.fr/telechargements/FILES/PDF/2026/08/26-77392.pdf) · Aucun résultat attribuable au SGDSN dans cette recherche ciblée. Les occurrences de « Sépia » dans des travaux à Langueux concernent une maison. La référence SGDSN_BAM_2026_12, le nom du projet et le filtrage de l’acheteur sur des termes de l’objet ne suffisent pas à exclure une publication sous un autre libellé. La procédure, son règlement final et son issue restent à obtenir de l’acheteur.

Accès direct renouvelé aux originaux P06 et P54 le 28 décembre. Réponses HTTP 403 et 503 respectivement dans l’environnement de collecte. Les textes indexés restent exploitables avec la réserve indiquée dans [le relevé précédent](../docs/PREUVES.md). Aucune nouvelle copie du fichier original.

## Méthode de rapprochement

[Catalogue national des fichiers consolidés](https://www.data.gouv.fr/datasets/donnees-essentielles-de-la-commande-publique-fichiers-consolides). Les 25 éditions mensuelles de décembre 2024 à décembre 2026 contiennent 1 269 977 entrées dans le tableau marche, hors concessions. Il s’agit de lignes avec répétitions. La ressource de décembre 2026 est celle du 14 décembre. Le mois est incomplet. Les fichiers annuels ne sont pas cumulés avec les mensuels.

Le [filtre](../scripts/rapprocher_contrats.py) combine identifiants de marché et d’accord-cadre, objet et, pour deux acheteurs, recherches ciblées dans les libellés. Il produit 47 lignes candidates incluant les répétitions. La recherche ne prétend pas couvrir toutes les variantes et n’interroge pas les systèmes de paiement. Rangs comptés à partir de 1. Le manifeste reproduit une sélection de champs. Les empreintes de catalogue et SHA-256 permettent de vérifier chaque copie mensuelle avant de contrôler l’extraction.
