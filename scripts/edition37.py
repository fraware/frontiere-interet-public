"""Insérer le calculateur de réserve dans le comparateur publié."""

from scripts.echantillons import DOSSIER
import sys, shutil
from pathlib import Path

CHAMPS = [
    ("h", "Nombre de périodes (1 à 8)", 4, 8),
    ("stock", "Capacité initiale (j)", 2, 10),
    ("besoin", "Besoin si sollicitation (j)", 6, 10),
    ("risque", "Probabilité par période (%)", 40, 100),
    ("gain", "Apprentissage après usage (j)", 2, 10),
    ("usure", "Perte après inactivité (j)", 1, 10),
    ("prix", "Formation pour un jour de capacité (€)", 700, 1000000),
    ("perte", "Perte par jour manquant (€)", 1500, 1000000),
    ("credit", "Budget total de formation (€)", 3500, 80000000),
]


def page():
    champs = "".join(
        f'<label>{l}<input name="{k}" type="number" step="1" min="{int(k=="h")}" max="{m}" required value="{v}"></label>'
        for k, l, v, m in CHAMPS
    )
    section = f"""<form id="apprentissage37">
<fieldset><legend>Quand renforcer l’équipe ?</legend>
<p>Un service doit pouvoir absorber une demande imprévue. Combien de jours de travail autonome faut-il ajouter dès maintenant et combien conserver en réserve budgétaire ? Les valeurs de départ sont fictives.</p>
<div class="devis">{champs}</div>
<output aria-live="polite" style="display:block;white-space:pre-line;line-height:1.75"></output>
<p>La formation agit immédiatement, avant de connaître la demande. Chaque période comporte un tirage indépendant au même taux. L’équipe progresse si elle intervient au moins un jour. Sans demande, sa capacité diminue. Le modèle convient à un besoin positif et plafonne la capacité à dix jours par période.</p>
<p>La décision minimise le coût moyen des formations et jours manquants sur tout l’horizon. Le budget couvre uniquement les formations et reste contraignant dans chaque scénario. À égalité, la dépense immédiate la plus faible est privilégiée. Aucune valeur finale ni actualisation. Calcul local indépendant des autres sections.</p>
<button type="reset">Rétablir cet exemple</button></fieldset></form>
<script src="apprentissage37.js"></script>"""
    return (
        (DOSSIER / "arbitrage36.html")
        .read_text()
        .replace('<form id="reserve36">', section + '\n<form id="reserve36">')
    )


def produire(dest):
    (DOSSIER / "arbitrage37.html").write_text(page())
    for nom in ("arbitrage37.html", "apprentissage37.js"):
        shutil.copyfile(DOSSIER / nom, dest / nom)
    for nom in ("index.html", "comparaison21.html"):
        p = dest / nom
        s = p.read_text().replace("arbitrage36.html", "arbitrage37.html")
        if "arbitrage37.html" not in s:
            raise ValueError(nom)
        p.write_text(s)


if __name__ == "__main__":
    produire(Path(sys.argv[1]))
