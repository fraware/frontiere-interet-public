"""Croiser trois traces et chercher un enregistrement public de déploiement réussi."""

from scripts.echantillons import ecrire, lire
import subprocess, hashlib, json


def produire():
    t = lire("traces20.csv")
    a = lire("archives21.csv")
    for x in lire("services22.csv"):
        if x["type"] != "site":
            continue
        i = x["id"]
        r = [z for z in t if i == z["id"]]
        u = r[0]["api"].split("/repository/commits")[0]
        h = code = preuve = ""
        if u:
            u += "/deployments?status=success&per_page=100"
            p = subprocess.run(
                ["curl", "-sSL", "--max-time", "30", "-w", "%{response_code}", u],
                capture_output=True,
            )
            code = p.stdout[-3:].decode()
            b = p.stdout[:-3]
            h = hashlib.sha256(b).hexdigest()
            if not p.returncode and code == "200":
                try:
                    for e in json.loads(b):
                        if (
                            e["status"] == "success"
                            and e["environment"].get("tier") == "production"
                        ):
                            preuve = str(e["id"]) + " " + e["created_at"]
                            break
                except (ValueError, TypeError, KeyError):
                    code = "illisible"
        yield dict(
            id=i,
            captures=sum(
                y["id"] == i and y["etat"] == "capture dans la fenêtre" for y in a
            ),
            revisions=sum(y["etat"] == "révision du dépôt lié" for y in r),
            partagees=sum(y["etat"].startswith("dépôt partagé") for y in r),
            site=x["code"],
            api=u,
            code=code,
            sha256=h,
            production=preuve,
            fonctionnement="non testé",
        )


if __name__ == "__main__":
    ecrire("deploiements22.csv", list(produire()))
