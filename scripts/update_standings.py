#!/usr/bin/env python3
"""Safe standings updater.

Automated reuse of federation/provider data is paused until each source's API
terms, written permission (where required), credentials, and competition scope
are verified. Existing published tables are preserved unchanged.
"""
import json
from pathlib import Path

BRANCHES = {
    0: "Erkek Futbol",
    1: "Kadın Futbol",
    2: "Erkek Basketbol",
    3: "Kadın Basketbol",
    4: "Erkek Voleybol",
    5: "Kadın Voleybol",
    6: "Tekerlekli Sandalye Basketbol",
}

def main():
    path = Path("standings.json")
    if not path.exists():
        raise SystemExit("standings.json bulunamadı; boş tablo oluşturulmadı.")
    try:
        previous = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit("Güvenlik nedeniyle bozuk standings.json üzerine yazılmadı: " + str(exc))

    # No source is assumed to grant automated redistribution rights merely
    # because its public page or undocumented endpoint is reachable.
    print("No source has a verified automated-reuse authorization; standings.json left unchanged.")
    for branch, name in BRANCHES.items():
        print(f"PENDING branch={branch} name={name} reason=API terms/permission not verified")
    print("Existing cached tables retained:", len(previous.get("tables", [])))

if __name__ == "__main__":
    main()
