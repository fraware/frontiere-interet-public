# Cycle 33 · Que peut-on vérifier avant de décider ?

1er janvier 2027 · [Sources et reproduction](REPRODUIRE_33.md) · [Calculateur](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage33.html#financement33)

**Pour une administration**, tester une reconstruction privée d’accès au registre et vérifier les ressources réellement nécessaires. **Pour une entreprise**, attendre la confirmation des crédits peut être préférable à l’achat immédiat d’une étude. **Pour le suivi des services**, distinguer la date d’un message, l’énergie délivrée et la disponibilité instantanée.

## P0.1.32 · Vingt marchés individualisés

Le [registre](justice33.csv) rassemble vingt décisions concernant vingt marchés ou lots distincts, dont le cas parisien du cycle 32. Sur treize [éditions mensuelles](editions33.csv), le filtre a signalé 409 documents. La sélection finale privilégie les montants documentés et la diversité des cas. Elle ne sert pas à calculer un taux de retard.

Huit dossiers ont une date de paiement précise dans le tableau. La colonne « montant » n’a pas le même périmètre d’un dossier à l’autre.

| Acheteur | Entreprise | Nature | Montant | Paiement |
|---|---|---|---:|---|
| Ville de Paris | Sogethec | Facture actualisée | 17 824,00 € | 27 mai 2024 |
| Hôpital Alès-Cévennes | Com Network | Règlement partiel | 174 253,13 € | 13 octobre 2023 |
| Romans-sur-Isère | Stop amiante | Acompte | 29 347,67 € | 9 juillet 2021 |
| Mobilités de Touraine | Tokheim Services France | Solde | 42 394,34 € | 2 juin 2025 |
| Châteaudun | Guintoli SAS | Indemnité de résiliation | 19 019,77 € | 29 juillet 2024 |
| Busigny | BFM Construction | Décompte et garantie après pénalités | 18 825,60 € | 19 avril 2022 |
| Département de Mayotte | Bureau Veritas Construction | Facture 20692955 | 5 380,00 € | 18 décembre 2025 |
| Hôpital de Bastia | Bureau Veritas Exploitation | Facture de mesures de rejets | 6 606,00 € | 29 janvier 2026 |

**Deux contrôles de rapprochement à retenir.** À Châteaudun, la société qui présente la requête est Guintoli. L’autre membre du groupement, VRD 78, correspond à une part de 9 000 € dans la demande. À Romans, [deux déclarations nationales](romans33.csv) de 75 611,18 € ont des références différentes. Elles partagent les mêmes SIRET, le même objet, la notification du 6 mai 2021 et le numéro 203166. Les compter une seule fois est la convention retenue. L’engagement du 5 mai et la notification du lendemain sont deux événements distincts.

Les montants des vingt cas sont documentés par les motifs des décisions, avec des degrés de preuve différents. Le tribunal peut notamment rapporter une déclaration non contestée. Pour Acoua, l’entreprise reste anonymisée. Le dossier Syctom date le mandat. Il n’établit pas le jour du crédit bancaire. Les deux rapprochements externes les plus avancés sont Paris et Romans. Vingt chaînes comportant chacune une facture originale, une pièce comptable et une preuve bancaire restent à établir.

## P1.1.53 · Les achats de lampes à Bourg-en-Bresse

Les [douze listes municipales](municipalite33.csv) de 2005 à 2016 apportent [huit références](lampes33.csv). La liste 2015 nomme Sonepar Sud-Est pour le marché 14/124, la liste 2016 Sonepar pour le marché 16/149. Les travaux de remplacement des lampes restent exclus. Ces antécédents et les [attributions ultérieures](attributions31.csv) ne permettent pas d’identifier le titulaire de 2019. Les libellés historiques ne garantissent pas la permanence d’une personne morale. La divergence de sept jours en 2026 et la portée du plafond de 100 000 € demandent toujours l’acte d’engagement et ses annexes.

## P1.1.54 · Combien consacrer à l’instruction d’un signal ?

Les coûts analytiques rapportés par la mission Ravignon sont de 3 476 € à Mulhouse et de 6 750 € à Ardenne Métropole pour une procédure adaptée. À Mulhouse, les deux références formalisées sont de 11 100 € et 12 385 €. Ces montants couvrent des procédures entières, sur des périmètres hétérogènes. Le coût marginal de lecture d’une alerte n’est pas observé.

La [sensibilité sur les 638 dossiers](budgets33.csv) suppose qu’une instruction coûte 1 %, 2 % ou 5 % du coût de référence. Sur la base adaptée de Mulhouse, la valeur simulée passe de +32 857,88 € à +2 320,16 € puis −6 297 €. Le gain hypothétique reste de 5 000 € par retour détecté. Avant tout déploiement, mesurer le temps effectivement consacré à chaque alerte, y compris les abandons, puis le rapprocher du coût horaire chargé.

## P1.2.22 et P1.2.23 · Reprise sans registre

Les [quinze essais](observations33/essais.json) se déroulent sur des machines isolées du réseau après transfert. Les trois installations échouent sans cache applicatif. Avec le cache complet, les trois témoins passent. Les neuf reprises avec remplacement réussissent aussi. Le premier remplacement utilise la bibliothèque native de Node via un adaptateur local. Le second utilise fast-stable-stringify 1.0.0, d’un autre projet. Le troisième combine les deux.

| Application | Témoin complet | Fonction native | Autre bibliothèque | Ensemble |
|---|---:|---:|---:|---:|
| Agréments | 8,25 s | 9,28 s | 7,77 s | 7,89 s |
| Estime | 63,45 s | 62,61 s | 62,44 s | 63,71 s |
| Suite territoriale | 29,94 s | 29,48 s | 31,22 s | 30,75 s |

Une mesure par cellule ne classe pas la performance. **Une différence fonctionnelle subsiste**. Le comparateur natif distingue −0 de +0, le composant initial les considère égaux. Les parcours couverts réussissent, sans équivalence générale. Un seul registre a servi à la préparation. L’essai couvre sa disparition au moment de la restauration et suppose les outils et archives déjà disponibles. Il ne démontre pas l’autonomie d’une machine vierge.

## P2.21 et P2.22 · Ce que les bornes permettent de mesurer

[Huit couples de relevés](visibilite33.csv) du 1er janvier entre 12 h 53 et 13 h 06 UTC montrent zéro progression sur les 2 823 points franciliens observés. Dans le flux national, le témoin FRS49 compte 23 avancées entre lectures successives, avec répétition possible d’un même point. Les nouvelles observations occupent [deux quarts d’heure](couverture33.csv). La campagne ne couvre aucune journée complète. Impossible d’en déduire une heure quotidienne de publication. Les lectures antérieures et la collecte horaire en pause ne sont pas assimilées à cette série.

Les [sessions Avere-France](energie33.csv) apportent un contrôle de cohérence distinct. Parmi 59 233 lignes franciliennes de la catégorie entreprise ouverte au public, 59 189 commencent en novembre 2026. Après retrait des lignes exactement identiques, 57 868 restent exploitables. Parmi elles, 56 351 indiquent une énergie positive et 55 402 déclarent un succès. Les 949 écarts correspondent tous à une énergie positive sans succès déclaré. Une quantité positive ne suffit donc pas à établir une session réussie.

La source ne comporte aucun identifiant permettant un rapprochement par borne. Les deux périodes diffèrent et la provenance technique indépendante n’est pas démontrée. Les [bornes du cycle 32](estimation32.csv) restent inchangées.

## P1.3.21 · Mesures sur deux réseaux de sortie

Le service de contrôle d’origine a vu [AS13335](https://ipinfo.io/AS13335) et [AS8075](https://ipinfo.io/AS8075) avant et après chaque série. [Deux parcours](postes33.csv) réussissent des deux côtés. Oilhi fournit neuf publications au premier poste et un refus HTTP 403 au second. Aucun échec simultané sur les trois parcours. Cette coupe ne mesure pas un taux de panne. Les réseaux de sortie observés diffèrent, sans preuve de l’indépendance de chaque route jusqu’aux services.

## P1.4.21 · Attendre avant de commander une étude

Dans [l’exemple interactif](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/arbitrage33.html#financement33), avec 80 % de chances de recevoir chaque encaissement et 50 % de probabilité de répétition du premier diagnostic, la décision initiale devient **attendre**. Si les fonds arrivent, acheter l’étude. Après un signal favorable, engager seulement si les moyens le permettent. La valeur nette attendue atteint 4 152 €, contre 8 580 € dans l’exemple avec versements certains et indépendance conditionnelle. Dans la stratégie retenue, une seule étude suffit. L’écart ne mesure donc pas isolément le coût de la corrélation. Les [1 215 configurations](../tests/decisions33.cjs) recoupent la valeur optimale par une seconde méthode de calcul.

## P0.7.7 · Conservation

Les réponses originales de recharge sont conservées dans le dépôt et dans une copie distincte avec les pièces documentaires. Le [manifeste](pieces33.csv) permet une vérification hors connexion. La [procédure](REPRODUIRE_33.md) distingue les copies restaurables des sources nécessitant un nouveau téléchargement.
