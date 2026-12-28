# Quand un titulaire reste, que reste-t-il du marché ?

28 décembre 2026 · [Explorer les lots et leurs échéances](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/lots16.html) · [Sources BOAMP et empreintes](pieces16.csv)

## Continuité du fournisseur et dépendance

SDEC Énergie a publié deux générations de marchés pour les bornes, 2024–2025 puis 2026–2027. Les résultats du [31 mai 2024](https://www.boamp.fr/telechargements/FILES/PDF/2024/05/24-62652.pdf) et du [26 février 2026](https://www.boamp.fr/telechargements/FILES/PDF/2026/02/26-19514.pdf), sections 5, 6 et 8, permettent de retrouver les lots par puissance, courant et connectique. Le rapprochement par numéro seul attribuerait au lot 2 une continuité erronée.

| Prestation | Lot 2024 | Lot 2026 | Noms publiés dans les deux avis |
|---|---|---|---|
| 7 kVA AC, un ou deux points | 1 | 1 | SGA Industries |
| 22 kVA AC, deux points | 2 | Aucun équivalent isolé | Indéterminé |
| 20 à 30 kVA DC et 22 kVA AC | 3 | 2 | SGA Industries |
| 90 à 180 kVA DC | 4 | 3 | SGA Industries, mention AC absente en 2026 |

Sur chacun des deux rapprochements stricts, trois noms deviennent un. Un tiers des noms antérieurs subsiste et la totalité des noms ultérieurs était déjà présente. Ces deux fractions répondent à des questions différentes. Le nombre d’autres titulaires publiés par lot passe de deux à zéro. La ligne partielle donne le même résultat en sensibilité. [Calcul par lot](continuite16.csv).

La même adresse à Rouen et le même nom soutiennent le rapprochement. L’enregistrement vaut 0 dans le premier avis et les références ultérieures ne donnent pas un SIREN commun. La taille déclarée change. Identité juridique à confirmer. Les avis ne donnent ni la répartition des commandes ni les possibilités de substitution, ni les compétences conservées en régie. Pour l’acheteur, vérifier les commandes par titulaire, l’accès aux pièces et la reprise de la maintenance avant de conclure à une dépendance.

À Dreux, le [premier résultat](https://www.boamp.fr/telechargements/FILES/PDF/2025/10/25-115516.pdf) clôt la procédure sans lauréat. Une nouvelle consultation de même objet publiée le 19 octobre 2025 aboutit à [SUEZ Smart Solutions](https://www.boamp.fr/telechargements/FILES/PDF/2026/03/26-21146.pdf) le 26 février 2026. C’est une attribution après une probable relance. Aucun changement de titulaire ne se déduit de ces deux avis.

Le [dépistage sectoriel](successions16.csv) examine séparément 84 transitions adjacentes des 45 séries de [retours](retours.csv). On rassemble les libellés de titulaires des résultats du corpus initial par groupe documentaire, à l’identique, groupements compris. Sur 18 transitions renseignées des deux côtés, 17 n’ont aucun libellé commun. La seule répétition, à Grenoble, relie fourniture et installation à exploitation et supervision (24-138346 et 26-15810). Les 66 autres transitions sont incomplètes. Le critère sectoriel mélange les fonctions et manque les deux générations du SDEC séparées par d’autres achats. Aucun taux de rotation général n’est publié.

## Quelle confiance accorder aux échéances ?

[Retour sur le calendrier](historique16.csv). Simulation rétrospective, décidée après constitution du corpus. Sur les consultations publiées plus de 180 jours avant la borne initiale et suivies au moins 90 jours jusqu’au 30 septembre 2026, 106 lignes de lots donnent 26 événements par acheteur normalisé, secteur et date. La cible observable est une autre consultation du même acheteur et secteur dans la série initiale, hors avis de départ et identifiant de procédure commun connu. Les variantes de nom et les lacunes du corpus réduisent le repérage.

| Fenêtre relative à la borne | Événements avec nouvelle publication |
|---|---:|
| J−180 à J−91 | 3 sur 26 |
| J−90 à J−1 | 1 sur 26 |
| J à J+89 | 0 sur 26 |

Sur 14 échéances avec mention de renouvellement, aucune publication détectée de J−90 à J+89. Sur les 12 autres, une seule échéance génère des candidats. Les deux avis du SDEC (25-124204 et 25-126771) concernent la fourniture de bornes et des contrôles, tandis que les avis initiaux portent sur des travaux de réseaux. Aucune succession fonctionnelle confirmée dans cette fenêtre. Une veille limitée aux trois derniers mois aurait également manqué les signaux plus précoces à Bordeaux et Strasbourg. Ces derniers portent eux aussi sur des objets différents.

Une reconduction interne peut rester silencieuse. Les dates initiales ne suffisent donc pas à prévoir le retour en concurrence. Aucun taux de précision sur les reconductions effectives n’est identifiable en l’absence de décisions d’exécution. Conserver les alertes comme dates de revue. Les données ont été reconstituées après coup et ne simulent pas les corrections disponibles à chaque date.

## Prix et temps de travail

[Seuils des vingt paires](sensibilite16.csv). Pour des montants M et des quantités Q hypothétiquement comparables, l’égalité des prix unitaires intervient à Qₐ/Qᵦ = Mₐ/Mᵦ. On fait varier indépendamment chaque volume autour d’une même base fictive, à montants constants. Les deux classements sont possibles lorsque |Mₐ−Mᵦ| < δ(Mₐ+Mᵦ). Aux bornes de ±5, 10, 20, 30 et 50 %, cela concerne respectivement 14, 16, 18, 19 et 20 paires. Ces scénarios ne sont pas des intervalles de confiance. À ±20 %, seules les paires 12 et 15 conservent leur ordre. Leurs volumes restent inconnus. Les [réserves de périmètre, durée et fiscalité](ETUDE_14.md) subsistent, y compris les incompatibilités de prestation. Aucune économie réalisée n’est estimée.

[Douze références budgétaires](couts16.csv) transcrivent les coûts moyens chargés à l’entrée, globaux et à la sortie du [rapport annuel de performances Économie 2025](https://www.budget.gouv.fr/documentation/file-download/32488), programmes 134, 220 et 305, tableaux « Coûts entrée-sortie ». Les charges patronales sont incluses hors CAS Pensions et prestations sociales. Ce sont des moyennes de gestion par catégorie, pas des devis de recrutement. Ne pas additionner les trois colonnes.

Pour valoriser six mois à mi-temps d’un agent de catégorie A, appliquer 0,25 au coût global annuel. On obtient respectivement 18 324 €, 18 484,50 € et 24 720,50 €. La durée et la quotité sont des hypothèses. Mesurer séparément le temps du tuteur, les prestations et les retards. Exclure les heures déjà valorisées ailleurs. Le coût d’une reconstitution achevée reste inconnu.

## Vérification de l’exécution

- Var. [TE83](https://www.te83.fr/actualite/1-million-de-recharges-sur-le-reseau-eborn/) rapporte 242 756 charges en 2025 sur 272 bornes en service. Cette activité du réseau ne permet pas de rattacher une pose à 612T. Le PDF annuel du syndicat n’a pas pu être exploité. La [déclaration de reconduction](etats13.csv) ne prouve aucune réception.
- Sarthe. La [présentation du Médibus](https://www.sarthe.fr/actualites/le-medibus-nouvelle-offre-dacces-aux-soins-en-sarthe) date du 23 mai 2025, avant le [marché de septembre 2026](https://www.boamp.fr/telechargements/FILES/PDF/2026/09/26-87420.pdf). Elle est écartée pour ce véhicule. L’écart de 24 810,20 € demeure.
- Paris. Le [rapport sur l’eau 2025](https://cdn.paris.fr/paris/2026/11/20/rpqs-eau-2025-19-11-26-web-Nq5T.pdf#page=22), page PDF 22, décrit le traitement quotidien de plus d’un million de données de plusieurs origines. Imputer ce total à la télérelève seule ou à un titulaire serait injustifié. Maintenir les [distinctions contractuelles](EXECUTION.md).

## Reprise et persistance

[Contrôle technique](reprise16.csv). Sur 69 liens, 52 arbres récursifs permettent de comparer un fichier téléchargé à l’identifiant Git de son contenu, avec 52 concordances. Priorité aux fichiers de dépendances selon la liste du script. Six racines seules, cinq arbres non obtenus et six liens non spécifiques complètent le registre. Les 51 guides munis d’une adresse et d’une empreinte concordent avec la collecte antérieure. Les noms de chemins indiquent des pistes de tests et de licence, avec couverture réduite à la racine pour six cas. Une case vide signifie non contrôlé. Aucun logiciel tiers installé ni exécuté. La présence d’un fichier n’établit ni sa suffisance ni la capacité de reprise.

[Neuf trajectoires](traces16.csv). Cinq dépôts liés directement par les fiches et le composant Docs de LaSuite présentent une révision après le seuil d’un an. Certaines révisions concernent la documentation ou une publication automatisée. Une communication préfectorale atteste la diffusion d’OILHI en juillet 2025. Pour PINUM, l’extension de janvier 2025 précède le seuil. Pour OPICloud, le rattachement à une même organisation ne suffit pas. Les sept traces datées ne renseignent pas la continuité d’usage sur toute la période. Les neuf jalons formels restent inconnus.

## Reconstruction

Depuis la racine sous Python 3.12, exécuter `python -m scripts.mesures16` puis `python -m pytest tests/test_mesures16.py`. Pour répéter le contrôle technique, utiliser `python -m scripts.reprise16 /chemin/cache-vide` avec curl dans une copie de travail. Cette commande remplace le registre. Les branches mobiles, les limites des services et les réponses des forges peuvent changer. Comparer les révisions et les empreintes avant toute mise à jour. Pour l’explorateur, reconstruire le répertoire v4 avec `python -m scripts.edition15 SORTIE`, copier [lots16.html](lots16.html) dans SORTIE puis servir SORTIE en HTTP. Les liens de navigation renvoient aux autres pages de l’observatoire.
