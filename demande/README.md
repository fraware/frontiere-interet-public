# Observatoire de la demande technologique publique

[Cycle 12 · Achats récurrents, prix et transmissions](ETUDE_12.md) · [Veille](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/#veille) · [API v2](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v2/index.json)

[Explorer les trois exercices](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site) · [Résultats et limites du cycle 11](ETUDE_11.md) · [API](https://frontiere-achats-publics.infinitemarshmallow8.chatgpt.site/v1/index.json)

[Cycle 10 · Résultats et réserves](ETUDE_10.md) · [Suites contractuelles](SUITES_10.md) · [Base et veille](UTILISATION.md)

[Douze mois et contrôles](ANNEE.md) · [Chaînes contractuelles](EXECUTION.md) · [Comparaisons](PAIRES.md) · [Répertoire](competences.csv)

[Consulter les avis](OBSERVATOIRE.md) · [Résultats par lot](resultats.csv) · [Rapprochements avec les déclarations](CONTRATS.md) · [Arbitrages](../docs/ARBITRAGES_VERIFIES.md)

## Décisions visées

- **Acheteur public.** Identifier des achats voisins puis vérifier l’objet exact et le périmètre des lots avant de solliciter un retour d’expérience.
- **Responsable de politique publique.** Séparer consultation, correction et résultat. Examiner la part de l’objet réellement imputable à la technologie avant toute comparaison budgétaire.
- **Entreprise.** Repérer les acheteurs, les titulaires et les suites. Vérifier la date limite et le statut chez l’acheteur. Les observations sont historiques. Aucune commande future garantie.

## Ce que mesure la première édition

Du 3 août au 1er octobre 2026 inclus, 60 journées de l’archive du dépôt. Les 17 084 notices normalisées sont le dénominateur de cette fenêtre, sans prétention de couverture nationale. La recherche porte sur le titre normalisé, accents et ponctuation retirés. Cinq domaines choisis pour le pilote, avec des règles exploratoires versionnées dans [le programme](../scripts/demande_technologique.py). Les motifs visent l’intelligence artificielle, l’imagerie médicale et la télémédecine, la télérelève, la recharge électrique, le LiDAR et la photogrammétrie. Les deux dernières techniques forment le domaine géomatique.

Les 49 titres sélectionnés ont été rapprochés de leur extrait PDF BOAMP, dont [la revue](revue.csv) conserve l’empreinte. Un extrait peut omettre des informations. Chaque fiche renvoie aussi à l’avis officiel. Le stade est relu dans l’en-tête et le corps du PDF. Il se substitue uniquement pour cette analyse à la catégorie de l’archive. Certains avis de résultat figurent dans les notices initiales. Aucun statut historique n’est écrasé.

**Unité.** Trois faux positifs de ponctuation et un sigle IA ambigu écartés du décompte principal. Sur les 45 autres avis, quatre liens documentés réunissent des publications dans un même groupe. Trois corrections et un résultat rattaché à sa consultation. Les résultats dont l’amont est absent restent des groupes autonomes. On obtient 41 groupes dont un appel à manifestation d’intérêt. Ce nombre ne mesure ni les achats indépendants ni les besoins non satisfaits. Retenir le sigle ambigu porterait ce décompte à 42. Aucune mesure de rappel sur les titres non sélectionnés.

**Rapprochements contrôlés.** 26-84008 corrige la pondération de 26-83282. 26-90868 renvoie par la version d’avis à 26-83977 malgré deux identifiants de procédure différents. 26-91957 nomme 26-77548. Le résultat 26-90724 nomme 26-81432. Les dates s’appliquent aux publications, y compris si l’attribution les précède de plusieurs semaines.

**Lots et montants.** Les 13 résultats donnent 18 lignes de lot ou d’attribution. Le libellé « non précisé » indique que la granularité est incertaine. Une consultation non allotie compte comme une unité. Le nombre de lots d’une procédure mixte inclut les travaux connexes. Dans 26-90724, le relevé photogrammétrique représente 3 295 € HT et la coordination de sécurité 1 500 € HT. Seul le premier poste est pertinent pour rechercher le coût d’un relevé. Les libellés de titulaires sont ceux des publications, sans déduction de groupes économiques. Ne jamais agréger valeurs d’offres, plafonds, estimations, déclarations et paiements.

## Reproduire

Python 3.11 ou ultérieur depuis la racine. Le premier contrôle relit les 60 archives avec leurs empreintes. Le second contrôle aussi les 49 extraits nommés par numéro d’avis, par exemple 26-77392.pdf. La dernière commande vérifie les fichiers mensuels d’origine, conservés séparément. Chaque URL figure dans [le manifeste DECP](decp.json). Prévoir 2,81 Go de disque et la mémoire nécessaire à la décompression logique d’un mois JSON à la fois. Les tableaux ne se mettent pas à jour automatiquement.

```sh
python -m scripts.demande_technologique --verifier
python -m scripts.demande_technologique --verifier --pdf /chemin/boamp
python -m scripts.rapprocher_contrats /chemin/decp
```

La qualification humaine et le choix des analogies ne sont pas prouvés par ces contrôles. L’édition suivante devra évaluer les omissions sur des titres hors sélection et rapprocher les titulaires à partir de leurs identifiants officiels avant toute mesure de concentration.
