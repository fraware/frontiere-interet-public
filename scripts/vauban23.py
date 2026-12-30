"""Tester deux estimations publiées à volume constant, sans imputation comptable."""

from scripts.echantillons import lire, ecrire


def produire():
    def vauban(f):
        (r,) = [x for x in lire(f) if x["etablissement"] == "Collège Vauban, Belfort"]
        return r

    a = vauban("charges21.csv")
    b = vauban("collectivites23.csv")
    n = int(a["repas_tableau2"])
    if n != int(a["repas_annexe6"]) or a["etp_restauration"] != "5.0":
        raise ValueError(a)
    # Tableau 1 de la fiche du collège. Denrées, viabilisation, deux fonds, entretien, fournitures.
    base = sum([233, 45, 7, 72, 21, 18])
    if base + 564 != 960:
        raise ValueError(base)
    for page, total in [(108, 960), (122, int(b["cout_estime_centimes"]))]:
        residu = total - base
        yield dict(
            page=page,
            cout_centimes=total,
            postes_maintenus_centimes=base,
            reste_centimes=residu,
            repas=n,
            simulation_centimes=residu * n,
            plafond_par_etp_centimes=residu * n // 5,
            nature=(
                "poste mixte publié"
                if page == 108
                else "résidu simulé à structure constante"
            ),
            source=b["source"].split("#")[0] + f"#page={page}",
        )


if __name__ == "__main__":
    ecrire("vauban23.csv", list(produire()))
