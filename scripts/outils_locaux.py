"""Générer le diagnostic autonome à partir du formulaire et des règles du dépôt."""

import json
from scripts.interface_releve import PAGE, ETAPES, corpus
from scripts.diagnostic import SUITES, DECISIONS

SITE = PAGE.parents[2] / "site_frontiere"


def page():
    texte = PAGE.read_text(encoding="utf-8")
    modele = json.dumps(
        dict(
            taches=corpus()["taches"], etapes=ETAPES, suites=SUITES, decisions=DECISIONS
        ),
        ensure_ascii=False,
    ).replace("<", "\\u003c")
    debut = texte.index("const rep=await fetch")
    fin = texte.index("zone.replaceChildren()", debut)
    texte = texte[:debut] + "const texte=rapportLocal(d);\n  " + texte[fin:]
    texte = texte.replace(
        '}catch{if(v===version)zone.textContent="Relancer le serveur local."}',
        "}catch(err){zone.textContent=err.message}",
    )
    texte = texte.replace("modele.date;", '"";').replace("__MODELE__", modele)
    texte = texte.replace(
        '<meta charset="utf-8">',
        """<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">""",
    )
    texte = texte.replace(
        "<main>",
        '<main><p><a href="releve.html">La relève</a> · '
        '<a href="couts.html">Comparer les coûts</a> · Version expérimentale</p>',
    )
    texte = texte.replace(
        '<button id="calculer">',
        '<button id="effacer">Effacer</button><button id="calculer">',
    )
    return texte.replace(
        "</script>",
        PAGE.with_name("local.js").read_text(encoding="utf-8") + "</script>",
    )


if __name__ == "__main__":
    (SITE / "diagnostic.html").write_text(page(), encoding="utf-8")
