"""Insérer le calculateur de réserve dans le comparateur publié."""

from scripts.echantillons import DOSSIER
import sys, shutil
from pathlib import Path

CHAMPS = [
    ("pa", "Risque A (%)", 40, 100),
    ("pb", "Risque B (%)", 30, 100),
    ("commun", "A et B simultanés (%)", 25, 100),
    ("ja", "Jours requis pour A", 8, 365),
    ("jb", "Jours requis pour B", 6, 365),
    ("la", "Perte par jour manquant A (€)", 2000, 1000000),
    ("lb", "Perte par jour manquant B (€)", 1500, 1000000),
    ("libres", "Jours déjà libres", 8, 730),
    ("plafond", "Jours réservables", 6, 730),
    ("prix", "Prix par jour réservé (€)", 300, 1000000),
    ("budget", "Budget de réserve (€)", 1800, 100000000),
]


def page():
    champs = "".join(
        f'<label>{l}<input name="{k}" type="number" step="1" min="0" max="{m}" required value="{v}"></label>'
        for k, l, v, m in CHAMPS
    )
    section = f"""<form id="reserve36">
<fieldset><legend>Combien de jours de spécialiste garder en réserve ?</legend>
<p>Deux projets risquent de mobiliser la même équipe pendant une période commune. Indiquez la probabilité de chaque incident et celle de leur survenue simultanée. Exemple fictif indépendant des autres calculs.</p>
<div class="devis">{champs}</div>
<p>Chaque jour réservé est payé même s’il reste inutilisé. Les jours disponibles vont en priorité au projet qui perd le plus par jour manquant. Le budget limite la réservation. Les pertes sont linéaires.</p>
<output aria-live="polite" style="display:block;white-space:pre-line;line-height:1.75"></output>
<p>Le coût total réunit les réservations et les pertes restantes. Chaque scénario compare sa meilleure décision à l’absence de réserve. Le dernier calcul protège contre la dépendance la plus coûteuse à risques individuels constants. Il ne garantit pas une économie dans chaque scénario.</p>
<button type="reset">Rétablir cet exemple</button></fieldset></form>
<script src="reserve36.js"></script>"""
    return (
        (DOSSIER / "arbitrage35.html")
        .read_text()
        .replace('<form id="capacite34">', section + '\n<form id="capacite34">')
    )


def produire(dest):
    (DOSSIER / "arbitrage36.html").write_text(page())
    for nom in ("arbitrage36.html", "reserve36.js"):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "comparaison21.html"):
        p = dest / nom
        s = p.read_text().replace("arbitrage35.html", "arbitrage36.html")
        if "arbitrage36.html" not in s:
            raise ValueError(nom)
        p.write_text(s)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
