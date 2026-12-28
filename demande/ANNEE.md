# Une année de demande technologique publique

Du 1er octobre 2025 au 30 septembre 2026 inclus · [Registre des avis, références et extraits BOAMP](avis_annuels.csv) · [Suites et exécution](EXECUTION.md) · [Comparaisons](PAIRES.md) · [Compétences](competences.csv)

**Unité de décision.** Pour un entrepreneur, commencer par les consultations et vérifier la date de clôture sur le profil d’acheteur. Pour une direction, partir du résultat par lot puis obtenir les pièces d’exécution. Pour une analyse de politique publique, comparer les procédures à recul identique. Un acheteur qui publie un rectificatif n’exprime pas nécessairement un besoin supplémentaire.

## Périmètre et erreurs

Les 365 journées archivées passent les contrôles de date, de pagination, de compte et d’empreintes des deux flux avant et après décompression. Les 123 808 identifiants sont distincts. Ces contrôles concernent les fichiers disponibles. Ni la couverture de toutes les commandes publiques ni l’intégralité du texte de chaque avis ne sont acquises. Certains acheteurs annoncent un service, un accompagnement ou des travaux autour d’une technologie. Un signal dans le titre ne mesure pas un budget technologique.

| Domaine | Avis retenus | Groupes documentaires | Consultations initiales | Avec résultat relié | Apport des variantes en avis |
|---|---:|---:|---:|---:|---:|
| Recharge | 161 | 119 | 87 | 22 | 18 |
| IA | 97 | 71 | 58 | 16 | 1 |
| Télérelève | 59 | 47 | 34 | 9 | 18 |
| Santé | 41 | 26 | 22 | 7 | 12 |
| Géomatique | 15 | 13 | 10 | 2 | 1 |
| Total | 373 | 276 | 211 | 56 | 50 |

Les 344 signaux de la règle initiale comprennent 323 retenus, 19 faux positifs identifiés (5,52 %) et deux indécis. Les variantes apportent 58 candidats dont 50 retenus, six groupements abrégés GPT et deux agents conversationnels de technologie incertaine. Les 50 omissions de la règle initiale représentent 13,40 % des 373 avis retenus par l’union des règles. Ce taux conditionnel ne mesure pas le rappel national. Les titres écartés par les deux filtres et les descriptions non indexées restent à échantillonner indépendamment. Les quatre indécis sont exclus des totaux. La sélection suit l’ordre des motifs de chaque dictionnaire et attribue le premier secteur rencontré.

**Pourquoi 97 avis supplémentaires ?** Les 373 avis comprennent 211 consultations, 42 corrections, 115 résultats et cinq autres signaux. Le regroupement utilise le même identifiant européen de procédure ou un renvoi explicite vers une annonce BOAMP. Il reste 276 groupes dont 211 avec une consultation, 57 avec seulement des résultats, deux avec seulement une correction, un avec correction et résultat et cinq avec un autre signal. L’écart de 97 compte des étapes supplémentaires, pas 97 erreurs de publication. Les dix modifications identifiées par la section 10 parmi les avis retenus portant un en-tête de marché sont traitées comme corrections. Le groupe prend comme clé la première consultation disponible, sinon le premier avis retenu.

**Lecture des suites.** 56 consultations sur 211 ont au moins un résultat relié, dont des lots sans lauréat. Sur les 155 restantes, l’issue est inconnue dans la fenêtre. La recherche ne suit pas les changements de titre hors des deux filtres. Les consultations de septembre ont moins de recul. Le taux de liaison de 26,54 % ne mesure donc ni l’attribution ni la réussite. Les noms figurent dans la ligne résultat. Utiliser avis_resultats pour retrouver ces lignes depuis la consultation. Les groupes et cotraitants restent dans le texte source. Un résultat commun à plusieurs lots ne qualifie pas chaque entreprise sur chaque technologie.

**Renouvellements.** Sur 211 consultations, 39 donnent un maximum strictement positif, 26 donnent zéro et 146 n’ont pas de maximum extrait. La colonne maxima_renouvellements réunit les valeurs distinctes de tous les lots. La mention lexicale de reconduction inclut les formulations négatives. Aucune reconduction effective validée. Examiner la décision de reconduction, la période du bon et la continuité du titulaire avant de compter une récurrence.

## Trois contrôles de lecture

- [26-25713](https://www.boamp.fr/pages/avis/?q=idweb:26-25713) mène aux résultats [26-66769](https://www.boamp.fr/pages/avis/?q=idweb:26-66769) et [26-72066](https://www.boamp.fr/pages/avis/?q=idweb:26-72066). Phoenix Education est nommée au lot 1 d’évaluation assistée par IA. Isograd intervient au lot 2 de tests linguistiques.
- [26-22357](https://www.boamp.fr/pages/avis/?q=idweb:26-22357) désigne NICOMAK pour le lot 1. Le lot 4 annonce un lauréat mais laisse le paragraphe 6.1.2 vide. Le nom figurant sous 6.1.3 correspond à un soumissionnaire écarté.
- [25-128274](https://www.boamp.fr/pages/avis/?q=idweb:25-128274) et [26-13695](https://www.boamp.fr/pages/avis/?q=idweb:26-13695) partagent l’acheteur, les identifiants internes PREST202504_1 et PREST202504_2 et l’objet. Les identifiants européens divergent. MINERIS figure sur les deux lots du résultat. Conserver cette liaison probable hors du total strict. Le même risque concerne 25-132116 et 25-132316, tous deux associés à la référence 2025-021.

## Reproduction

Depuis la racine, avec Python 3.11 ou ultérieur et pdftotext de Poppler, placer les extraits référencés par la colonne pdf dans un répertoire sous leur nom d’origine. Vérifier leurs SHA-256. Les données mensuelles DECP sont référencées dans [le manifeste](decp.json). Certaines éditions en ligne changent. Exiger les mêmes octets. L’extraction textuelle peut varier selon la version de Poppler. Les annotations manuelles de résultats dans [le fichier de lecture](lectures_annuelles.csv) sont des entrées à relire, y compris l’exception 26-22357. Les tests ne certifient pas l’interprétation du contenu.

```sh
python -m scripts.annee /chemin/pdf --verifier
python -m scripts.paires_achats /chemin/decp > /tmp/paires.csv
diff demande/paires.csv /tmp/paires.csv
python -m scripts.suites_decp /chemin/decp > /tmp/suites.csv
diff demande/suites.csv /tmp/suites.csv
python -m scripts.repertoire > /tmp/competences.csv
diff demande/competences.csv /tmp/competences.csv
```

[Édition antérieure de 60 jours](OBSERVATOIRE.md). Les fenêtres se chevauchent et le 1er octobre 2026 appartient seulement à la première édition courte. Ne pas les additionner.
