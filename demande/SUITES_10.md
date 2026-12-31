# Une reconduction déclarée et deux identifiants trompeurs

[États mensuels](trajectoires.csv) · [Pistes de correspondance](candidats_decp.csv) · [Fichiers sources et empreintes](decp.json) · [Dossiers précédents](EXECUTION.md)

## Var · Une commande en quatre étapes

L’affaire 2024-16 porte sur la fourniture et la pose de bornes de recharge. La consultation et son résultat partagent la procédure 6023d3f3-baa8-4a4a-b67c-6ea9a29f1ce9 et le lot 1. Les deux déclarations de marché portent sur le même acheteur 25830274400044 et le même titulaire 43408539500938. Le libellé et la référence interne assurent le rapprochement avec les avis.

| Étape | Observation | Portée |
|---|---|---|
| [24-129086](https://www.boamp.fr/telechargements/FILES/PDF/2024/11/24-129086.pdf) | § 2 et 5, 48 mois et valeur estimée de 13 333 333 € HT | Projet de l’acheteur |
| [25-28641](https://www.boamp.fr/telechargements/FILES/PDF/2025/03/25-28641.pdf) | § 6 et 8, SPIE CityNetworks, conclusion le 12 février 2025, quatre offres et plafond de 13 333 333 € | Attribution, plafond distinct des commandes |
| Déclaration 2025000000542T | Juin 2025, rang 27 349. Notification du 22 avril 2025. Douze mois et 3 333 333 €. Une modification dans l’édition de mars 2026 puis trois dans celle de mai | Date de conclusion et date de notification distinctes |
| Déclaration 2026000000612T | Juin 2026, rang 33 330. Libellé de première reconduction. Même montant, durée et date de notification. Puis une, trois et cinq modifications cumulées en août, septembre et octobre | Reconduction déclarée par l’acheteur. La dernière modification porte la date du 1er octobre 2026. Aucune date d’effet propre à la deuxième période établie |

Le produit de quatre montants de 3 333 333 € est inférieur d’un euro au plafond. Cette proximité arithmétique ne démontre ni quatre commandes ni quatre paiements. Pour établir une première livraison, obtenir la décision ou la clause de reconduction applicable, un bon daté de la seconde période et un procès-verbal de réception comportant la référence de ce bon. Rapprocher ensuite le mandat du prix effectivement accepté. Aucun de ces trois actes n’a été obtenu.

Contrôle des deux fichiers BOAMP après extraction du texte et des identifiants. SHA-256 du premier `7383fd28f6077b77d9f536faa9015daa2847ffa1a598fa1a17a1dc293f72af20`, du second `201d2ee2f0c90ca6487c37c879c4192c2708cd9978bef814a7cb1f64022dc53b`. Recherche du résultat dans les 139 journées du 12 février au 30 juin 2025 par nom de l’acheteur et référence. Ces données supplémentaires restent hors de l’observatoire annuel.

## Paris · Deux marchés différents chez le même acheteur

La paire formée du SIRET 51061105600233 et de la référence 202423A02 apparaît deux fois en décembre 2024. Rang 7 569, un centre de contact multicanal, 96 mois, 1 065 000 € et titulaire 43390677300018. Rang 87 155, la connectivité de télérelève, 48 mois, 4 M€ et titulaire 50956139500013. Seule la deuxième ligne porte le lien attendu avec 2023A0225. Conserver les deux lignes, sans déduire une évolution de prix. Ce contrôle motive le test des identifiants sur les vingt paires.

## Sarthe · Décision de prix suspendue

La dernière édition consultée ne fournit pas de correction du prix du marché 202626123. Le libellé du [résultat](https://www.boamp.fr/telechargements/FILES/PDF/2026/09/26-87420.pdf) annonce 145 403,70 € HT. La déclaration affiche 120 593,50 €. Même en appliquant mécaniquement un facteur hypothétique de 1,20 à la seconde valeur, on obtient 144 712,20 €, soit 691,50 € de moins. Ce calcul ne permet aucune conclusion fiscale. Le [service itinérant existait déjà en 2024](https://www.sarthe.fr/actualites/le-medibus-arrive-prochainement-la-chartre-sur-le-loir). Son activité ne démontre pas la livraison de l’utilitaire de septembre 2026.

## Rapprochements et limites

Sur 25 éditions mensuelles contrôlées par empreinte, le [programme](../scripts/longitudinal.py) cherche dans les résultats annuels des identifiants à 14 chiffres et un second identifiant à racine distincte correspondant à un titulaire. Il filtre les objets par mots et références. Les rôles, dates et lots restent à relire. Le formatage des identifiants, les variantes de titre et les renvois hors fenêtre produisent des omissions possibles.

Les 137 rapprochements portent sur 20 avis de résultat. Ils correspondent à 43 triplets avis, acheteur et identifiant de marché, dont 30 avec au moins une date concordante. L’égalité d’une date de conclusion ou d’attribution et d’une notification renforce une piste. Une différence ne la réfute pas. À Versailles, 26-60916 rencontre la même entreprise dans un déploiement de 2025 et une exploitation de 2026. Seule cette dernière présente la date et l’objet attendus. À Concarneau, 26-9622 indique une conclusion le 30 décembre 2025 et la déclaration une notification le lendemain.

Répétitions mensuelles, numéros de modification et montants ne doivent jamais être additionnés par défaut. Les fiches de rapprochement sont des pistes à vérifier. Les originaux P06 et P54 et les actes de réception restent en attente.
