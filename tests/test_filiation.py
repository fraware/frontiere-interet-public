"""Contrôle SQL sur les CSV originaux et mutations des liens documentaires."""
import csv
import gzip
import json
import re
from itertools import permutations
import sqlite3
import unittest

from scripts import filiation as f
from scripts.suivi_sepia import BASE, bilan, indices


def lire(nom):
    with (f.RACINE / "capacites" / (nom + ".csv")).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src, delimiter=";"))


class TestFiliation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = f.construire()

    def test_vue(self):
        self.assertEqual(f.vue(self.d), f.VUE.read_text(encoding="utf-8"))
        self.assertEqual([len(self.d[k]) for k in ("taches", "observations", "pieces", "paires")],
                         [50, 145, 70, 77])
        self.assertEqual(sum(len(o["pieces"]) for o in self.d["observations"].values()), 164)

    def test_sql(self):
        # Fenêtres fermées. Pour le dernier millésime le plafonnement à la date
        # de coupe ne change aucune disjonction entre événements déjà admis.
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
        create table source(id text primary key, producteur text);
        create table obs(id text primary key, periode text, nature text, p text, c text);
        create view faits as select id, substr(id,1,3) as t, p, c,
          date(periode || substr('-01-01',1,10-length(periode))) as debut,
          case length(periode)
            when 4 then periode || '-12-31'
            when 7 then date(periode || '-01','+1 month','-1 day')
            else periode end as fin from obs where nature='fait';
        create view refs as select id, p as piece from obs
          union select id, c from obs where c!=''
          union select id, 'P19' from obs where p='P20' or c='P20';
        create view liens as select refs.id as observation, piece, producteur
          from refs join source on piece=source.id;
        """)
        for prefixe in ("", "panel/"):
            for p in lire(prefixe + "sources"):
                db.execute("insert into source values(?,?)", (p["id"], p["producteur"]))
                for champ in ("titre", "producteur", "url"):
                    self.assertEqual(p[champ], self.d["pieces"][p["id"]][champ])
            for o in lire(prefixe + "observations"):
                db.execute("insert into obs values(:id,:date,:horloge,:source,:complement)", o)
                v = self.d["observations"][o["id"]]
                for champ in ("source", "complement", "date", "horloge", "repere", "fait"):
                    self.assertEqual(o[champ], v[champ])
        paires = db.execute("""
        select a.id,b.id, x.producteur!=y.producteur,
          not exists(select 1 from liens u join liens v using(piece)
                     where u.observation=a.id and v.observation=b.id),
          not exists(select 1 from liens u join liens v using(producteur)
                     where u.observation=a.id and v.observation=b.id)
        from faits a join faits b on a.t=b.t and a.fin<b.debut
        join source x on x.id=a.p join source y on y.id=b.p
        """).fetchall()
        self.assertEqual(sorted(paires), sorted((p["avant"], p["apres"], p["principaux_distincts"],
                         not p["communes"], not p["producteurs_communs"]) for p in self.d["paires"]))
        for p, effet in self.d["retrait"].items():
            touches = {r[0] for r in db.execute("select observation from liens where piece=?", (p,))}
            self.assertEqual(sorted(touches), effet["observations"])
            for colonne, strict in (("perte_faits", False), ("perte_producteurs_disjoints", True)):
                admissibles = [(a, b) for a, b, _, _, ok in paires if ok or not strict]
                avant = {a[:3] for a, b in admissibles}
                apres = {a[:3] for a, b in admissibles if not {a, b} & touches}
                self.assertEqual(sorted(avant - apres), effet[colonne])

    def test_prefixes(self):
        # Année, mois ou jour ISO. Deux périodes sont disjointes exactement
        # quand leurs préfixes à la précision la plus grossière diffèrent.
        faits = [o for o in lire("observations") + lire("panel/observations") if o["horloge"] == "fait"]
        attendues = set()
        for a, b in permutations(faits, 2):
            taille = min(len(a["date"]), len(b["date"]))
            if a["id"][:3] == b["id"][:3] and a["date"][:taille] < b["date"][:taille]:
                attendues.add((a["id"], b["id"]))
        self.assertEqual(attendues, {(p["avant"], p["apres"]) for p in self.d["paires"]})

    def test_partage(self):
        n = self.d["niveaux"]
        self.assertEqual(set(n["producteurs"]) - set(n["producteurs_disjoints"]), {"INE", "ONP"})
        self.assertEqual(set(n["pieces"]) - set(n["supports_disjoints"]), {"INE", "ONP", "TEL"})
        self.assertEqual(self.d["retrait"]["P19"]["observations"], ["FCR01", "FCR02", "FCR03"])
        self.assertNotIn("DEV02", self.d["retrait"]["P27"]["observations"])

    def test_transitivite(self):
        arcs = [("C", "B"), ("B", "A")]
        self.assertEqual(f.fermeture("ABC", arcs)["C"], set("ABC"))
        for ajout in [("A", "C"), ("C", "C"), ("B", "A"), ("A", "D")]:
            with self.assertRaises(ValueError):
                f.fermeture("ABC", arcs + [ajout])

    def test_integrite(self):
        lectures = list(f.table("lectures.csv", "piece mode controle"))
        liens = self.d["liens"]
        for lots, arcs in [(lectures[:-1], liens), (lectures * 2, liens), (lectures, liens * 2),
                           (lectures, [{**liens[0], "amont": "P99"}])]:
            with self.assertRaises(ValueError):
                f.analyser(f.panel(), lots, arcs)

    def test_alias_et_reprise_simulee(self):
        data = f.panel()
        data["sources"]["P02"]["url"] = data["sources"]["P01"]["url"].replace("www.", "")
        liens = self.d["liens"] + [dict(aval="P02", amont="P01", relation="reprise", motif="simulation")]
        d = f.analyser(data, list(f.table("lectures.csv", "piece mode controle")), liens)
        self.assertEqual(d["alias_a_examiner"], [["P01", "P02"]])
        self.assertNotIn("FAC", d["niveaux"]["producteurs_disjoints"])
        self.assertIn("FAC02", d["retrait"]["P01"]["observations"])


class TestSepia(unittest.TestCase):
    def test_avis(self):
        b = bilan()
        self.assertEqual((len(b["archives"]), b["total"]), (60, 17084))
        self.assertEqual(b["etats"], dict(INITIAL=15383, RECTIFICATIF=1678, MODIFICATION=19, ANNULATION=4))
        self.assertEqual(set(b["candidats"]), {"26-77392", "26-87786"})
        self.assertIsNone(b["attribution"])
        self.assertEqual(b["archive_heure_paris"], "2026-09-15T14:00:00+02:00")
        self.assertEqual([x["utc"] for x in b["place"]],
                         ["2026-09-15T10:00:00+00:00", "2026-09-22T10:00:00+00:00"])

    def test_recherche_brute(self):
        # Contre-épreuve sur tous les champs, sans normaliseur ni filtre de production.
        motif = re.compile(r"SGDSN|SEPIA|26-77392|11000201100044|secr.tariat g.n.ral de la d.fense"
                           r"|exp.rimenter une d.marche d..valuation", re.I)
        retenus = set()
        for chemin in BASE.glob("2026/*/*.jsonl.gz"):
            if not "2026-08-03" <= chemin.name[:10] <= "2026-10-01":
                continue
            with gzip.open(chemin, "rt", encoding="utf-8") as lignes:
                retenus.update(json.loads(ligne)["id"] for ligne in lignes if motif.search(ligne))
        self.assertEqual(retenus, {"26-77392", "26-87786"})

    def test_variantes(self):
        self.assertIn("sepia", indices({"objet": "Démarche SÉPIA"}))
        self.assertIn("26 77392", indices({"objet": "Rectificatif 26–77392"}))
        self.assertEqual(indices({"objet": None}), [])
