"""Essai facultatif avec Playwright et Chromium, depuis la racine du dépôt."""

import json, sys, copy, itertools, os
from datetime import date, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, ".")
from scripts.capacites import qualifier

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), headless=True)
    page = b.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    calls = []
    page.on("request", lambda r: calls.append(r.url))
    page.set_default_timeout(4000)
    url = Path("site_frontiere/diagnostic.html").resolve().as_uri()
    page.goto(url)
    assert page.locator("#tache option").count() == 9
    d = json.load(open("capacites/decision/exemple_fictif.json"))
    page.select_option("#tache", "FAC")
    for k in ["debut", "arret", "protocole"]:
        page.fill("#" + k, d[k])

    def calc(t):
        page.click("#calculer")
        page.locator("#decision").get_by_text(t, exact=False).first.wait_for()

    calc("Conserver le dispositif")
    for r in d["essais"]:
        e = r["etape"]
        page.check("#" + e)
        for k, v in r.items():
            if k == "etape":
                continue
            if type(v) == bool:
                page.select_option("#" + e + k, "Oui" if v else "Non")
            else:
                page.fill("#" + e + k, v)
    calc("Suspendre la reprise")
    with page.expect_download() as ev:
        page.click("#export")
    assert json.load(open(ev.value.path())) == d
    for w in [380, 1150]:
        page.set_viewport_size(dict(width=w, height=820))
        print(w, page.evaluate("document.documentElement.scrollWidth"))
        assert page.evaluate("document.documentElement.scrollWidth") <= w
    page.fill("#incidentlot", "L0")
    assert page.is_disabled("#export")
    calc("Contrôler les dates")
    page.select_option("#tache", "TEL")
    assert not page.is_checked("#incident") and page.input_value("#protocole") == ""
    assert not errors, errors
    assert set(calls) == {url}
    ds = []
    d["arret"] = "2027-07-04"
    d["essais"][1]["sans_appui"] = True
    for i, (e, j) in enumerate([("releve", 90), ("maintien", 180)], 2):
        d["essais"].append(
            dict(
                d["essais"][0],
                etape=e,
                date=str(date.fromisoformat(d["debut"]) + timedelta(days=j)),
                lot="L" + str(i),
                piece="P" + str(i),
                pilote="B",
            )
        )
    for t in page.locator("#tache option").evaluate_all("nodes=>nodes.map(x=>x.value)"):
        for i, key, value in itertools.product(
            range(4),
            [
                "controle",
                "temoin",
                "execution",
                "qualite",
                "delai",
                "sans_appui",
                "usage_reel",
            ],
            [None, False, True],
        ):
            x = copy.deepcopy(d)
            x["tache"] = t
            x["essais"][i][key] = value
            ds.append(x)
    for i in range(4):
        for j in [0, 1, 30, 31, 74, 75, 105, 106, 149, 150, 210, 211]:
            x = copy.deepcopy(d)
            x["arret"] = "2028-01-01"
            x["essais"][i]["date"] = str(
                date.fromisoformat(x["debut"]) + timedelta(days=j)
            )
            ds.append(x)
    for i in range(16):
        x = copy.deepcopy(d)
        x["essais"] = [a for j, a in enumerate(x["essais"]) if i & (1 << j)]
        ds.append(x)
    for x, y in zip(ds, page.evaluate("ds=>ds.map(examiner)", ds)):
        q = qualifier(x)
        assert q["verdict"] == y["verdict"] and q["etapes"] == y["etats"]
    print(len(ds), "accords")
    page.click("#effacer")
    assert not page.input_value("#arret")
    url2 = Path("site_frontiere/couts.html").resolve().as_uri()
    page.goto(url2)
    page.click("#calcul")
    assert page.is_disabled("#papier")
    page.click("#exemple")
    assert not page.is_disabled("#papier")
    print(page.inner_text("#bilan"))
    assert page.evaluate("complet([20000,36000,3000,10000,1000,5,20000])") == [
        30000,
        38000,
        3000,
    ]
    assert page.evaluate("complet([0,5,10,1,7,100,12])") == [1, 24, 10]
    assert "147000,00" in "".join(page.inner_text("#bilan").split())
    page.fill("#B5", "101")
    page.click("#calcul")
    assert page.is_disabled("#papier")
    page.click("#exemple")
    for n, t in itertools.product([1, 3, 40], [0, 2.5, 100]):
        z = page.evaluate(
            "([n,t])=>simuler(n,t,20,[0,50000,0],[30000,38000,3000])", [n, t]
        )
        f = sum((1 + t / 100) ** (-i) for i in range(1, n + 1))
        assert (
            abs(z["A"] - 50000 * f) < 1e-6
            and abs(z["B"] - (30000 + 38000 * f + 3000 * (1 + t / 100) ** -n)) < 1e-6
        )
        assert abs(z["bas"] - (z["B"] - z["A"] - 7600 * f)) < 1e-6
    page.fill("#n", "0")
    page.click("#calcul")
    assert page.is_disabled("#papier")
    page.click("#reset")
    assert not page.input_value("#A0")
    for w in [380, 1150]:
        page.set_viewport_size(dict(width=w, height=820))
        assert page.evaluate("document.documentElement.scrollWidth") <= w
    assert not errors, errors
    assert calls == [url, url2], calls
    print("Aucune requête additionnelle")
