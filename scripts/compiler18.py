"""Rejouer les composants npm étudiés, dans un espace jetable réservé à ces essais."""

from scripts.echantillons import lire, ecrire
from pathlib import Path
import tempfile, hashlib, tarfile, os, subprocess, sys, json, signal
from concurrent.futures import ThreadPoolExecutor


def executer(p, cmd, log, env):
    with log.open("wb") as out:
        proc = subprocess.Popen(
            cmd,
            cwd=p,
            env=env,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            return proc.wait(timeout=300)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            return 124


def essai(r):
    i = r["id"]
    archive = cache / (i + ".tgz")
    org, repo, rev, *sub = r["base"].split("/")[3:]
    url = f"https://codeload.github.com/{org}/{repo}/tar.gz/{rev}"
    if not archive.exists():
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "180", url, "-o", str(archive)], check=True
        )
    with archive.open("rb") as f:
        h = hashlib.file_digest(f, "sha256").hexdigest()
    row = dict(
        id=i,
        source=url,
        sha256=h,
        composant="/".join(sub) or ".",
        installation="",
        commande="",
        compilation="",
        essai="",
        resultat="",
    )
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        root = Path(tmp)
        with tarfile.open(archive) as tf:
            tf.extractall(
                root, members=(x for x in tf if x.isfile() or x.isdir()), filter="data"
            )
        p = next(root.iterdir()).joinpath(*sub)
        for k, key in [("package.json", "manifeste"), ("package-lock.json", "verrou")]:
            if hashlib.sha256((p / k).read_bytes()).hexdigest() != r[key]:
                raise ValueError(i)
        env = dict(
            PATH=os.environ["PATH"],
            HOME=tmp,
            CI="true",
            NEXT_TELEMETRY_DISABLED="1",
            ASTRO_TELEMETRY_DISABLED="1",
            NG_CLI_ANALYTICS="false",
            NODE_EXTRA_CA_CERTS=os.getenv("SSL_CERT_FILE", ""),
            npm_config_cache=str(cache / "npm"),
            npm_config_audit="false",
            npm_config_fund="false",
            npm_config_ignore_scripts="true",
            NG_BUILD_MAX_WORKERS="2",
        )
        env.update(
            {
                k: v
                for k, v in os.environ.items()
                if k.lower()
                in (
                    "npm_config_proxy",
                    "npm_config_https_proxy",
                    "https_proxy",
                    "http_proxy",
                )
            }
        )
        if i.startswith("agrements-") and os.getenv("NODE26_BIN"):
            env["PATH"] = os.environ["NODE26_BIN"] + os.pathsep + env["PATH"]
        if i == "monprojetsup":
            env.update(
                VITE_ENV="test",
                VITE_TEST_MODE="true",
                VITE_KEYCLOAK_ROYAUME="test",
                VITE_KEYCLOAK_CLIENT_ID="test",
            )
            env.update(
                {
                    "VITE_" + k + "_URL": "https://example.invalid"
                    for k in (
                        "APP",
                        "API",
                        "PUBLIC_WEBSITE",
                        "AVENIRS",
                        "MATOMO",
                        "KEYCLOAK",
                    )
                }
            )

        def run(args, k):
            return executer(p, args, cache / (i + "." + k), env)

        row["installation"] = run(
            [
                "npm",
                "ci",
                "--ignore-scripts",
                "--no-audit",
                "--no-fund",
                "--fetch-retries=1",
                "--maxsockets=8",
            ],
            "install",
        )
        scripts = json.loads((p / "package.json").read_text()).get("scripts", {})
        build = ["npm", "run", "build"] if "build" in scripts else []
        if i == "estime":
            build = ["node_modules/.bin/ng", "build", "--configuration", "production"]
        if i == "ami":
            build = ["npm", "run", "build", "--prefix", "public/mobile-app"]
        test = {
            "monprojetsup": [
                "node_modules/.bin/vitest",
                "run",
                "src",
                "--minWorkers=1",
                "--maxWorkers=2",
            ],
            "suite.territoriale": ["node_modules/.bin/vitest", "run", "--maxWorkers=2"],
            "reglementation-nitrates": ["npm", "run", "test-nitrates-js"],
            "agrements-assistants-maternels-et-familiaux": ["npm", "test"],
            "estime": [
                "node_modules/.bin/ng",
                "test",
                "--watch=false",
                "--browsers=ChromeHeadless",
            ],
        }.get(i, [])
        if not row["installation"]:
            if i == "ami":
                row["installation"] = run(
                    [
                        "npm",
                        "ci",
                        "--ignore-scripts",
                        "--prefix",
                        "public/mobile-app",
                        "--include=dev",
                    ],
                    "mobile",
                )
            env = {k: v for k, v in env.items() if "proxy" not in k.lower()}
            env["npm_config_offline"] = "true"
            if not row["installation"]:
                for args, k, res in [
                    (test, "essai", "resultat"),
                    (build, "commande", "compilation"),
                ]:
                    if args:
                        row[k] = " ".join(args)
                        row[res] = run(args, k)
        (cache / (i + ".bilan")).write_text(json.dumps(row))
        print(i, row["installation"], row["compilation"], row["resultat"], flush=True)
        return row


if __name__ == "__main__":
    cache = Path(sys.argv[1]).resolve()
    cache.mkdir(exist_ok=True, parents=True)
    t = [r for r in lire("environnements17.csv") if r["etat"] == "concordant"]
    with ThreadPoolExecutor(2) as pool:
        ecrire("compilations18.csv", list(pool.map(essai, t)))
