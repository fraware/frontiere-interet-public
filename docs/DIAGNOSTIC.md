# Décider si une équipe est prête à reprendre une tâche

Fiche locale · [Protocole de référence](../capacites/PROTOCOLE.md) · [Critères des neuf tâches](../capacites/taches.csv) · [Notes d’arbitrage](ARBITRAGES.md)

**À imprimer et remplir avant l’essai.** Le responsable désigne une tâche et un appui précis. Si la tâche n’est plus comparable, clore la série avec son motif. Aucune interruption en production. Conserver un secours et toutes les validations métier. Deux évaluateurs distincts jugent séparément les résultats anonymisés. Un tiers motive toute résolution de désaccord.

| À fixer avant le tirage | Réponse locale |
|---|---|
| Code du plan daté, service, responsable, destinataire, J0 | |
| Produit attendu et version, système de référence, lots réservés | |
| Appui retiré, moyens admis, droits et secours disponibles | |
| Tolérance numérique, erreur éliminatoire, délai et plafond d’heures | |
| Exécution témoin, source du résultat attendu et règle de comparaison | |
| Deux évaluateurs, tiers, lieu des justificatifs, règle d’arrêt | |

## Feuille de séance

Inscrire oui, non ou inconnu pour chaque critère. Identifier chaque lot et pièce par un code distinct. Garder les identités hors du dépôt. Un rejeu convient pour l’incident. Les autres étapes exigent un usage réel daté par le destinataire.

| Contrôle | Routine J0 | Incident J0–30 | Relève J75–105 | Maintien J150–210 |
|---|---|---|---|---|
| Date, pilote, lot, pièce | | | | |
| Exécution complète | | | | |
| Qualité conforme | | | | |
| Délai respecté | | | | |
| Absence d’appui établie par le journal | | | | |
| Arbitrage recevable | | | | |
| Témoin comparable et réussi | | | | |
| Usage réel établi | | Facultatif | | |
| Heures, coût, écarts et corrections | | | | |

**Décision à signer.** Un échec recevable suspend la reprise. Un témoin défaillant invalide la comparaison. Une pièce manquante laisse le point ouvert. La relève requiert un pilote différent de ceux des deux premières étapes. Quatre succès recevables permettent de soumettre la reprise au responsable pour la seule tâche éprouvée. Distinguer une difficulté partagée par les deux circuits d’une dépendance à l’appui retiré.

Responsable ______ Décision et motifs ______ Mesure de secours ______ Prochaine vérification ______

## Calcul hors ligne

Depuis la racine avec Python 3.11 ou ultérieur. Conserver les fichiers dans un répertoire privé hors du dépôt. Utiliser un nouveau nom à chaque version. Les commandes suivantes illustrent un démarrage fictif.

```sh
python -m scripts.diagnostic --preparer FAC 2027-01-04 PLAN01 > ../depart-FAC.json
python -m scripts.diagnostic --lire ../depart-FAC.json
python -m scripts.diagnostic --lire capacites/decision/exemple_fictif.json
```

Dupliquer le fichier de départ, actualiser arret à la date d’observation et copier dans essais uniquement les lignes effectivement renseignées du [modèle](../capacites/fiche_vierge.json). Dates AAAA-MM-JJ, codes alphanumériques majuscules, booléens true, false ou null pour l’inconnu. Le champ controle vaut true après arbitrage recevable. Une fuite préalable ou un témoin non comparable interdit de renseigner temoin à true. Le programme réutilise la qualification existante sur FAC, TEL, PAY, FON, OCS, INE, ESP, ARO et FCR. Il ne consulte aucun justificatif, ne vérifie aucune signature et ne confère aucune autorisation. Réexaminer après tout changement de version ou de périmètre.

Dans [l’exemple fictif](../capacites/decision/exemple_fictif.json), le lot courant réussit, puis l’incident exige une aide. La décision proposée est de suspendre la reprise. L’exemple ne décrit aucune régie réelle.

## Interface locale interactive

Depuis la racine du dépôt, avec Python 3.11 ou ultérieur, lancer la commande suivante.

```sh
python -m scripts.interface_releve
```

Le navigateur ouvre une adresse locale temporaire. Avec `--sans-navigateur`, ouvrir manuellement l’adresse affichée sur le même poste. La page communique uniquement avec le processus local. Arrêter le serveur avec Ctrl+C. Le service ne conserve pas les saisies. Les téléchargements, impressions, historique et réglages du navigateur relèvent du poste utilisé.

Choisir la tâche avant la saisie. Tout changement de tâche efface les essais et la référence du plan. Indiquer le jour de début, la date d’arrêté et le plan. Cocher uniquement les étapes réalisées. Cliquer sur « Examiner la décision ». Corriger toute incohérence, puis exporter le relevé pour le recalcul en ligne de commande ou imprimer le résultat. Toute modification invalide le calcul. Ne pas ouvrir directement le modèle HTML qui attend les données du serveur.

**Essai guidé.** Choisir FAC, plan DEMO, début le 4 janvier 2027 et arrêté le 14 janvier. Saisir la routine du 4, lot L1, pilote A, pièce `R1`, tous critères à oui. Ajouter l’incident du 14, lot L2, pilote A, pièce `R2`, tous critères à oui sauf absence d’appui et usage réel à non. Attendre une suspension. Passer le témoin de l’incident à non, recalculer et vérifier que la comparaison devient invalide. Ce second cas laisse l’issue indéterminée.
