"""Lecture publique unique. Conserver l'heure de fin et l'origine du contrôle."""

import json
from datetime import datetime, timezone
from scripts.parcours24 import produire

if __name__ == "__main__":
    print(
        json.dumps(
            [dict(x, fin=datetime.now(timezone.utc).isoformat()) for x in produire()],
            ensure_ascii=False,
        )
    )
