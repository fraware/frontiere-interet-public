# Vérifier le cycle 29

[Interprétation](ETUDE_29.md) · [Données antérieures](REPRODUIRE_28.md) · [Tests](../tests/test_cycle29.py)

## Rejouer les calculs

Depuis la racine d’une copie propre, avec Python 3.12, les dépendances de développement, ijson 3.6.0 et Node. Les commandes de production remplacent les sorties correspondantes. Le contrôle final doit laisser les tableaux inchangés.

```sh
set -eu
python -m scripts.indicateurs29
python -m scripts.archives21 > /tmp/reseaux29
python -m scripts.entrainement29 /tmp/reseaux29
python -m scripts.contrecalcul29 /tmp/reseaux29
python -m pytest -q tests/test_cycle29.py tests/test_auditer_fraicheur_veille.py
for nom in sequence27 calendrier28 echeance29
do
  node "tests/$nom.cjs"
done
git diff --exit-code -- 'demande/*29.csv'
```

**Prévisions.** Les 57 754 lignes JSON de réseaux portent l’empreinte SHA-256 a8e21ce1b6ac0f5f667c7f4d89d4799aa100a8a5712a28ea64b6c95415d56723. La base complète comporte 689 fenêtres, dont 638 évaluables et 457 noms dans cette partie. Le programme contrôle les huit probabilités avant retrait contre [le cycle 27](rares27.csv). L’ouverture précède le centre de 90 jours. Pour chaque cible, retenir seulement les fenêtres ouvertes plus de 210 jours auparavant chez un autre acheteur. Supprimer le bloc des deux côtés, sans utiliser les observations ultérieures. Les effectifs globaux et du groupe, ainsi que les nombres de positifs, suffisent aux huit formules. La règle rare1 vaut (positifs + 1)/(effectif + 100). Un groupe vide exclut la fenêtre pour toutes les méthodes. Les différences de pertes comparent la nouvelle règle à zéro et à l’ancienne règle figée sur les mêmes cibles. Le second calcul refait les listes de lignes sans soustraction pour les six années, deux acheteurs et le témoin. Il vérifie rare1. Les autres méthodes partagent les mêmes effectifs.

**Bornes.** Le [flux national dynamique](https://proxy.transport.data.gouv.fr/resource/consolidation-nationale-irve-dynamique) évolue. Les deux extractions [initiale](observations29/irve.json) et [suivante](observations29/irve2.json) contiennent les empreintes des fichiers bruts, les fins de lecture UTC et le dictionnaire compressé du parc figé du cycle 28. Ces extraits permettent le recalcul sur le parc retenu. Ils ne reconstituent pas les fichiers nationaux intégraux. Pour deux lectures t et u, exiger un premier message daté au plus tard à t et un second dans ]t,u]. À chaque lecture, l’âge ne doit pas dépasser le seuil. Exclure les états autres que S (en service) ou H (hors service). M = SS + SH + HS + HH. Rapporter SS/M et SS/(SS + SH) avec M/N. Une division par zéro reste vide. Les bornes SS/N et (SS + N − M)/N attribuent les deux situations extrêmes aux inconnues. L’intervalle de plus de deux heures est marqué court=0. Aucun intervalle n’est interpolé.

## Commande publique et dépenses

Les liens, tailles et empreintes SHA-1 du [catalogue](https://www.data.gouv.fr/api/1/datasets/donnees-essentielles-de-la-commande-publique-fichiers-consolides/) sont consignés dans [editions29.csv](editions29.csv). Prévoir environ 4 Go pour les six éditions. L’index permet le rejeu même si le catalogue change. Un changement de taille ou d’empreinte arrête la lecture.

```sh
set -eu
d=$(mktemp -d)
python - "$d" <<'PY'
from scripts.echantillons import lire
import json,pathlib,subprocess,sys
d=pathlib.Path(sys.argv[1])
r=[]
for x in lire("editions29.csv"):
    subprocess.run(["curl","-fsSL","--retry","2",x["lien"],"-o",str(d/x["nom"])],check=True)
    r.append(dict(title=x["nom"],url=x["lien"],filesize=int(x["octets"]),checksum=dict(value=x["sha1"])))
(d/"catalogue.json").write_text(json.dumps(dict(resources=r)))
PY
python -m scripts.archives29 "$d/catalogue.json" "$d/decp-2022.json" "$d/decp-2024.json" "$d/decp-2025.json" "$d/decp-2026.json" "$d/decp-global.json" "$d/decp-2019.json" > "$d/objets"
python -m scripts.pieces29 "$d/objets"
git diff --exit-code -- 'demande/*29.csv'
```

Rechercher par SIREN, puis par objet normalisé. Examiner les candidats avant de sélectionner les trois identifiants de marché. Les rangs sont comptés à partir de un. L’année du nom de fichier ne borne pas les notifications. Les deux éditions citant le même marché de lampes proviennent de la même source Atexo. Le [répertoire public des entreprises](https://recherche-entreprises.api.gouv.fr/search?q=82448465300012) confirme le SIRET du siège. Le formulaire [25-141387](https://www.boamp.fr/pages/avis/?q=idweb:25-141387) relu via scripts.collecte12 possède la même empreinte que dans avis28.csv. Les avis 26-114547 et 26-2910 portent sur d’autres prestations. Les recherches par objet peuvent omettre des lots décrits en termes génériques.

**Avenants.** Les [PDF et leurs empreintes](actes29.csv) sont des copies d’actes municipaux diffusées par un tiers. À Pernes, comparer la décision et les pages 3 et 4 du PDF, lot 04, A.R.T. des Sols. À Cournonterral, délibération D2025_43, rapprocher les pages 2 à 4. La diminution de 189 820,64 € HT d’OSSABOIS est étayée par la colonne TTC négative et le bouclage des totaux. Les variations DARVER et JOULIE valent +673 186,68 et −309 386,09 € HT. La TVA de 1 917 745,56 € explique l’écart entre 9 588 727,81 € HT et 11 506 473,37 € TTC. Après modification, 11 715 249,31 € TTC. Aucun mandat n’est déduit. Tous les calculs de pièces et de repas sont en centimes.

**Repas.** [Chambre régionale des comptes, rapport 2026-229, p. 50, graphiques 29 et 30](https://www.ccomptes.fr/sites/default/files/2026-12/ROD%202026-229%20Cne%20Ch%C3%A2teau-Gontier-sur-Mayenne.pdf#page=50), données communiquées par la commune. La somme des composantes diffère au plus d’un centime du total. Les tableaux conservent le total publié. Soustraire les [quatre coûts ADEME](cantines28.csv) publiés, sans corriger leurs arrondis. Aucun redressement pour inflation. Les graphiques ne donnent pas accès au grand livre.

**Nominations.** Vérifier les listes du Journal officiel des [9 juillet 2024](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000049926872), [8 juillet 2025](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000051879582) et [24 juillet 2026](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000054487025), dates des décrets. La clé associe décret, voie et position dans la liste. Elle ne constitue pas un identifiant individuel stable. Les transcriptions manuelles sont séparées des calculs dans scripts.pieces29. Les tests arithmétiques ne remplacent pas la lecture des documents.

## Contrôles opérationnels

**Reprise.** [Exécution complète](https://github.com/fraware/frontiere-interet-public/actions/runs/53119465337). Les trois machines de destination vérifient le même condensat SHA-256 de l’archive transférée. Les chronomètres couvrent la fonction mesurer après extraction, avec installation, construction et contrôle local, hors création et transfert de l’archive. Le cache npm est déplacé dans une copie jetable. Un échec attendu du test sans cache valide le contrôle négatif, jamais la reprise de l’application.

**Parcours.** Comparer [le premier passage](https://github.com/fraware/frontiere-interet-public/actions/runs/53119560095) et [le second](https://github.com/fraware/frontiere-interet-public/actions/runs/53121124492) aux quatre séries locales conservées dans [observations29](observations29). Le premier code HTTP provient des journaux curl. Le second est enregistré dans le JSON. Les trois parcours vérifient des contenus, sans inscription ni écriture. Une réussite sur un autre poste dans les cinq minutes rend l’échec discordant. Deux échecs concordants appellent une enquête. Un refus 403 déclenche un avertissement explicite et reste indéterminé même si la tâche termine correctement. Les fichiers de contrôle programmés sont conservés 60 jours.

**Veille.** Exécuter python scripts/auditer_fraicheur_veille.py avec --resume-markdown suivi d’un chemin de sortie. Distinguer dates de collecte et dates du contenu. Lors de chaque proposition, vérifier le fichier controle par sha256sum -c controle dans le dossier reçu. Sur une copie propre de la révision indiquée dans base, vérifier git apply --check puis examiner le correctif avant application. Après application, vérifier les empreintes depuis la racine et les bilans d’erreurs. Refaire le contrôle de portée avec python -m scripts.prealable29 suivi du nom de source. L’intégration passe par une branche et une revue. Aucune fusion automatique.

**Décision.** Les hypothèses de fiabilité et de retard du [cycle 28](REPRODUIRE_28.md) sont conservées. La contrainte calendaire porte sur la durée maximale de probabilité strictement positive, conditionnelle au premier signal pour la seconde commande. La décision immédiate et chaque décision terminale incluent l’option d’abandon lorsqu’elle est active. Une perte par étude engagée s’ajoute au coût du temps. Les frais déjà engagés ne sont jamais remboursés. La décision sans étude est toujours réalisable.
