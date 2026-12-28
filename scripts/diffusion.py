"""Exports hors ligne et veille sur deux éditions d'avis BOAMP."""

import argparse
import csv
from datetime import date
import json
from hashlib import sha256
from pathlib import Path
import sqlite3
from xml.etree import ElementTree as ET
from scripts.echantillons import DOSSIER, lire
from scripts.suivi_sepia import normaliser

TABLES = "avis_annuels competences metiers epreuves fonctions controle_paires lancements cohorte sondage candidats_decp trajectoires".split()
ENTIERS = set(
    "duree rang nombre paire ecart_jours offres variantes_a variantes_b ecart".split()
)


def publier(sortie, parquet=False):
    """Le dossier cible doit être nouveau. Les identifiants restent du texte."""
    if parquet:
        import pyarrow as pa
        import pyarrow.parquet as pq
    sortie.mkdir(parents=True, exist_ok=False)
    con = sqlite3.connect(sortie / "frontiere.sqlite")
    try:
        for nom in TABLES:
            source = DOSSIER / (nom + ".csv")
            rows = lire(source.name)
            if not rows or not all(k.isidentifier() for k in rows[0]):
                raise ValueError(nom)
            (sortie / source.name).write_bytes(source.read_bytes())
            cols = list(rows[0])
            for r in rows:
                for k, v in r.items():
                    r[k] = None if v == "" else int(v) if k in ENTIERS else v
            # Les montants nominaux restent en texte décimal pour éviter les arrondis.
            valeurs = [list(r.values()) for r in rows]
            champs = ", ".join(
                '"' + k + '" ' + ("INTEGER" if k in ENTIERS else "TEXT") for k in cols
            )
            con.execute(f"CREATE TABLE {nom} ({champs})")
            con.executemany(
                f'INSERT INTO {nom} VALUES ({",".join("?" for _ in cols)})', valeurs
            )
            if [
                list(r) for r in con.execute(f"SELECT * FROM {nom} ORDER BY rowid")
            ] != valeurs:
                raise ValueError(nom)
            fichier = sortie / (nom + ".json")
            fichier.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
            if json.loads(fichier.read_bytes()) != rows:
                raise ValueError(nom)
            if parquet:
                p = sortie / (nom + ".parquet")
                pq.write_table(pa.Table.from_pylist(rows), p)
                if pq.read_table(p).to_pylist() != rows:
                    raise ValueError(nom)
        con.executescript((DOSSIER / "questions.sql").read_text(encoding="utf-8"))
        con.commit()
        if con.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("SQLite")
    finally:
        con.close()
    (sortie / "questions.sql").write_bytes((DOSSIER / "questions.sql").read_bytes())
    manifeste = {
        p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(sortie.iterdir())
    }
    (sortie / "sha256.json").write_text(
        json.dumps(manifeste, indent=2), encoding="utf-8"
    )


def profil_valide(profil):
    if set(profil) != {"secteurs", "acheteurs", "termes", "stades"}:
        raise ValueError("Champs du profil")
    if any(
        not isinstance(v, list)
        or any(not isinstance(x, str) or not normaliser(x) for x in v)
        for v in profil.values()
    ):
        raise ValueError("Critère vide ou invalide")
    if set(profil["stades"]) - {"consultation", "correction", "résultat", "signal"}:
        raise ValueError("Stade inconnu")


def selectionner(rows, profil):
    """Faire suivre les résultats d’un groupe même si son libellé évolue."""
    profil_valide(profil)
    valides = [r for r in rows if r["classement"] == "retenu"]

    def match(cle, texte):
        return not profil[cle] or any(
            " " + normaliser(x) + " " in " " + normaliser(texte) + " "
            for x in profil[cle]
        )

    groupes = {
        r["groupe"]
        for r in valides
        if r["groupe"]
        and (not profil["secteurs"] or r["secteur"] in profil["secteurs"])
        and match("acheteurs", r["acheteur"])
        and match("termes", r["objet"])
    }
    return [
        r
        for r in valides
        if r["groupe"] in groupes
        and (not profil["stades"] or r["stade"] in profil["stades"])
    ]


def empreinte(r):
    # Ne pas réémettre une consultation uniquement parce qu’un résultat a été relié.
    return sha256(
        json.dumps(
            {k: v for k, v in r.items() if k != "avis_resultats"}, sort_keys=True
        ).encode()
    ).hexdigest()


def veille(rows, profil, ancien=None):
    if len(set(r["id"] for r in rows)) != len(rows):
        raise ValueError("Avis dupliqué")
    if ancien is not None and ancien["profil"] != profil:
        raise ValueError("Repartir d’un état neuf après changement de profil")
    precedents = ancien["avis"] if ancien else {}
    courant = {r["id"]: empreinte(r) for r in selectionner(rows, profil)}
    racine = ET.Element("rss", version="2.0")
    canal = ET.SubElement(racine, "channel")
    for cle, texte in [
        ("title", "Frontière · Veille locale"),
        ("link", "https://www.boamp.fr/"),
        (
            "description",
            "Différences de la sélection. Vérifier les échéances et pièces originales.",
        ),
    ]:
        ET.SubElement(canal, cle).text = texte
    for r in sorted(rows, key=lambda x: (x["date"], x["id"]), reverse=True):
        k = r["id"]
        if k not in courant or courant[k] == precedents.get(k):
            continue
        if not r["pdf"].startswith("https://www.boamp.fr/telechargements/FILES/PDF/"):
            raise ValueError(k)
        item = ET.SubElement(canal, "item")
        prefixe = "Révisé · " if k in precedents else ""
        ET.SubElement(item, "title").text = (
            prefixe + r["stade"] + " · " + k + " · " + r["objet"]
        )
        ET.SubElement(item, "link").text = r["pdf"]
        ET.SubElement(item, "guid", isPermaLink="false").text = k + "-" + courant[k]
        ET.SubElement(item, "description").text = " · ".join(
            [
                r["date"],
                r["acheteur"],
                r["secteur"],
                r["resultat"] or "Vérifier le dossier sur le profil acheteur",
            ]
        )
    return ET.tostring(racine, encoding="utf-8", xml_declaration=True), dict(
        profil=profil,
        avis=courant,
        sorties_de_selection=sorted(set(precedents) - set(courant)),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sortie", type=Path)
    p.add_argument("--parquet", action="store_true")
    p.add_argument("--profil", type=Path)
    p.add_argument("--precedent", type=Path)
    p.add_argument("--jusquau", type=date.fromisoformat)
    p.add_argument("--avis", type=Path, default=DOSSIER / "avis_annuels.csv")
    a = p.parse_args()
    if not a.profil:
        if a.precedent or a.jusquau:
            p.error("Profil absent")
        publier(a.sortie, a.parquet)
        return
    with a.avis.open(encoding="utf-8-sig") as f:
        rows = [
            r
            for r in csv.DictReader(f, delimiter=";")
            if not a.jusquau or date.fromisoformat(r["date"]) <= a.jusquau
        ]
    ancien = json.loads(a.precedent.read_bytes()) if a.precedent else None
    rss, etat = veille(rows, json.loads(a.profil.read_bytes()), ancien)
    a.sortie.mkdir(parents=True, exist_ok=False)
    (a.sortie / "veille.xml").write_bytes(rss)
    (a.sortie / "etat.json").write_text(
        json.dumps(etat, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
