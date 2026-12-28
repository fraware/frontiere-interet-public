"""Contrôles de filiation et mutations dans des copies temporaires."""
import gzip
import json
import shutil
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from scripts import correspondances as c


class Correspondances(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for fichier in ["capacites/taches.csv", "capacites/sources.csv",
                        "capacites/observations.csv", c.ARCHIVE / (c.JOUR + ".json"),
                        c.ARCHIVE / (c.JOUR + ".jsonl.gz")]:
            cible = self.root / fichier
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(c.RACINE / fichier, cible)
        self.obs = self.root / "capacites/observations.csv"
        self.archive = self.root / c.ARCHIVE / (c.JOUR + ".jsonl.gz")

    def remplacer(self, avant, apres):
        contenu = self.obs.read_text(encoding="utf-8")
        self.assertIn(avant, contenu)
        self.obs.write_text(contenu.replace(avant, apres, 1), encoding="utf-8")

    def test_vue_figee(self):
        donnees = c.construire(self.root)
        self.assertEqual((c.RACINE / c.VUE).read_text(encoding="utf-8"), c.vue(donnees))
        self.assertEqual(len(donnees["dossiers"]), 4)
        self.assertEqual(len(donnees["relations"]), 12)
        self.assertEqual(len(donnees["pieces"]), 7)
        self.assertNotIn("tache", donnees["dossiers"][c.AVIS])
        self.assertTrue(all(d["resultat"] is None for d in donnees["dossiers"].values()))

    def test_jours(self):
        calculs = c.construire(self.root)["calculs"]
        self.assertEqual(calculs["rive gauche"]["jours"], [546, 546])
        self.assertEqual(calculs["rive droite"]["jours"], [638, 638])
        self.assertEqual(calculs["difficulté déclarée"]["jours"], [154, 184])
        self.assertEqual(c.delai("2024-02", "2024-03-01"), [1, 29])
        with self.assertRaises(ValueError):
            c.delai("2024", "2024-02")

    def test_retrait_et_reprise(self):
        d = c.construire(self.root)
        self.assertEqual(d["retrait"]["P19"], ["FCR01", "FCR02", "FCR03"])
        self.assertEqual(d["relations"]["FCR01"]["origines"], ["P19"])
        self.assertEqual(d["retrait"]["P01"], ["FAC01", "FAC03", "FAC04", "TEL01", "TEL02"])
        self.assertEqual(d["relations"]["FCR03"]["horloge"], "document")

    def test_fausse_precision(self):
        self.remplacer("FCR01;FCR;2024-10;", "FCR01;FCR;2024-10-01;")
        self.assertNotEqual(c.vue(c.construire(self.root)), (c.RACINE / c.VUE).read_text(encoding="utf-8"))

    def test_doublon(self):
        self.remplacer("FAC02;", "FAC01;")
        with self.assertRaises(ValueError):
            c.construire(self.root)

    def test_source_inconnue(self):
        self.remplacer(";P02;P01;", ";P02;P99;")
        with self.assertRaises(ValueError):
            c.construire(self.root)

    def test_repere_manquant(self):
        self.remplacer("p. 43, calendrier UNIDIS;", ";")
        with self.assertRaises(ValueError):
            c.construire(self.root)

    def test_archive_alteree(self):
        self.archive.write_bytes(self.archive.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "Archive"):
            c.avis(self.root)

    def test_doublon_meme_si_empreintes_recalculees(self):
        lignes = gzip.decompress(self.archive.read_bytes()).splitlines()
        lignes[0] = lignes[1]
        donnees = b"\n".join(lignes)
        brut = gzip.compress(donnees)
        self.archive.write_bytes(brut)
        chemin = self.archive.parent / (c.JOUR + ".json")
        meta = json.loads(chemin.read_text(encoding="utf-8"))
        meta.update(octets_archive=len(brut), sha256_archive_gzip=sha256(brut).hexdigest(),
                    sha256_octets_decompresses=sha256(donnees).hexdigest())
        chemin.write_text(json.dumps(meta), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Journée"):
            c.avis(self.root)
