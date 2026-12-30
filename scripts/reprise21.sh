#!/usr/bin/env bash
# Lancer uniquement dans un environnement jetable sans données privées.
# Le répertoire de travail doit contenir les trois composants déjà installés.
set -euo pipefail
root=$PWD
export PATH="$root/pg/node_modules/@embedded-postgres/linux-x64/native/bin:$PATH"
port=${1:?Indiquer 54551 pour Agréments ou 54552 pour Suite territoriale}
case "$port" in 54551|54552) ;; *) exit 2 ;; esac
export DATABASE_URL="postgresql://bench@127.0.0.1:$port/postgres" HOME="$root/home$port" CI=true NEXT_TELEMETRY_DISABLED=1 npm_config_offline=true
mkdir -p "$HOME"
# Ne jamais réutiliser une base existante.
base=$(mktemp -d "$root/db.XXXXXXXX")
initdb -D "$base" -U bench --no-locale -E UTF8
pg_ctl -D "$base" -o "-h 127.0.0.1 -p $port -k ''" -l "$base/log" start
stop_local(){
 if [ -n "${process:-}" ];then kill "$process" 2>/dev/null || true;wait "$process" || true;fi
 pg_ctl -D "$base" stop
}
trap stop_local EXIT
if [ "$port" = 54551 ]; then
 cd agrements-assistants-maternels-et-familiaux
 export PATH="$root/tool/node_modules/node-linux-x64/bin:$PATH" API_LISTENING_PORT=3100 FAKE_PAJEMPLOI_API_LISTENING_PORT=3101 FAKE_RNIPP_API_LISTENING_PORT=3102 RNIPP_BASE_URL=http://127.0.0.1:3102 PAJEMPLOI_BASE_URL=http://127.0.0.1:3101 RNIPP_TIMEOUT_MILLISECONDS=500 PAJEMPLOI_TIMEOUT_MILLISECONDS=500
 npm run database:migrate
 npm run fake:database:migrate
 npm test
else
 cd suite.territoriale
 node_modules/.bin/drizzle-kit push --force
 node --import tsx scripts/prebuild.ts
 npm run only-include-used-icons
 node_modules/.bin/next build
 python -c "import time;print(time.monotonic())" > "$root/fin_build"
 node --import tsx scripts/db-seed.ts ./data/dumps-sample
 node_modules/.bin/next start -H 127.0.0.1 -p 3267 >"$base/site.log" 2>&1 &
 process=$!
 curl -fsS --retry "${2:-5}" --retry-max-time 120 --retry-connrefused --retry-delay 2 --max-time 60 http://127.0.0.1:3267/partenaires -o "$base/partenaires.html"
 grep -qi 'partenaires' "$base/partenaires.html"
 if grep -Eq 'Failed query|Error fetching' "$base/site.log";then exit 1;fi
fi
