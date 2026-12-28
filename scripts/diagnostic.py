"""Diagnostic local de relève. Aucun transfert réseau ni stockage des retours."""
import argparse
import json
from datetime import timedelta
from pathlib import Path

from scripts.capacites import ETAPES, corpus, jour, qualifier

SUITES = {
    "succes": "Conserver le constat et ses conditions.",
    "echec": "Maintenir le secours, instruire la cause et ouvrir un nouvel essai distinct.",
    "non_arbitre": "Obtenir une décision indépendante sur les pièces.",
    "comparaison_invalide": "Vérifier le témoin et rechercher une panne commune.",
    "incomplet": "Documenter les critères inconnus.",
    "usage_non_etabli": "Demander la trace datée d’utilisation par le destinataire.",
    "pilote_non_remplace": "Prévoir un autre pilote sans aide des précédents.",
    "pilote_initial_inconnu": "Retrouver l’identité codée du pilote initial.",
    "hors_fenetre": "Conserver la déviation et planifier une nouvelle série.",
}
DECISIONS = {
    "indetermine": "Conserver le dispositif actuel et compléter les preuves.",
    "critere_non_satisfait": "Suspendre la reprise sur ce périmètre et maintenir le secours.",
    "autonomie_demontree_sur_le_perimetre": "Soumettre la reprise limitée au périmètre testé au responsable.",
}


def unique(paires):
    objet = {}
    for k, v in paires:
        if k in objet:
            raise ValueError(f"Clé répétée dans le fichier JSON ({k})")
        objet[k] = v
    return objet


def rapport(dossier):
    """Traduire la qualification historique en actions, sans modifier le protocole."""
    bilan = qualifier(dossier)
    t = corpus()["taches"][bilan["tache"]]
    origine, fin = jour(dossier["debut"]), jour(dossier["arret"])
    essais = {x["etape"]: x for x in dossier["essais"]}
    if any(jour(x["date"]) < origine for x in essais.values()):
        raise ValueError("Essai antérieur au début du protocole")
    lignes = [f"# {t['id']} · {t['nom']}", "", DECISIONS[bilan["verdict"]], "",
              f"Observation du {origine} au {fin} · {bilan['verdict']}", "",
              f"Périmètre de référence · {t['perimetre']}", f"Appui étudié · {t['appui']}",
              f"Critère à rapprocher du plan signé · {t['critere']}", "",
              "| Épreuve | Fenêtre | Résultat | Suite |", "|---|---|---|---|"]
    for e, (a, b) in ETAPES.items():
        debut, terme = origine + timedelta(days=a), origine + timedelta(days=b)
        etat = bilan["etapes"][e]
        if e not in essais:
            suite = ("Fenêtre passée, ouvrir une nouvelle série." if terme < fin else
                     "Programmer le lot réservé." if debut > fin else "Réaliser ou documenter l’essai.")
        else:
            suite = SUITES[etat]
            if etat == "echec":
                suite += " Critères en défaut · " + ", ".join(
                    k for k in ("execution", "qualite", "delai", "sans_appui") if essais[e][k] is False)
        lignes.append(f"| {e} | {debut} au {terme} | {etat} | {suite} |")
    lignes.extend(["", "Vérifier localement le plan, les interventions et les pièces originales. "
                   "Toute rupture de périmètre impose une nouvelle série. Aucun retrait automatique.",
                   "", "Responsable ______  Décision motivée ______  Réexamen ______"])
    return "\n".join(lignes)


def preparer(tache, debut, protocole):
    """Créer un relevé de départ sans préremplir de réussite."""
    d = dict(tache=tache, debut=debut, arret=debut, protocole=protocole, essais=[])
    qualifier(d)
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    groupe = p.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--preparer", nargs=3, metavar=("TACHE", "J0", "PLAN"))
    groupe.add_argument("--lire", type=Path)
    args = p.parse_args()
    try:
        if args.preparer:
            print(json.dumps(preparer(*args.preparer), ensure_ascii=False, indent=2))
        else:
            print(rapport(json.loads(args.lire.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)))
    except (ValueError, OSError, OverflowError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
