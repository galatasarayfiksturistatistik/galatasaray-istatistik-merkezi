#!/usr/bin/env python3
"""Safe results updater.

No third-party results endpoint is queried until the club/site has an authorized
API contract, credentials, and documented reuse permission for that provider.
Existing verified archive data is left untouched while integrations are pending.
"""
import json
from pathlib import Path

# Deliberately empty. Add a provider adapter only after written permission,
# API documentation, credentials, and permitted competition coverage are verified.
AUTHORIZED_PROVIDERS = {}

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
    path = Path("results.json")
    previous = {}
    if path.exists():
        try:
            previous = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise SystemExit("Güvenlik nedeniyle bozuk results.json üzerine yazılmadı: " + str(exc))

    # No authorized provider is configured yet. Do not make unauthorized
    # requests and do not replace valid historical/live records with empty data.
    if not AUTHORIZED_PROVIDERS:
        print("No authorized provider integrations configured; results.json left unchanged.")
        for branch, name in BRANCHES.items():
            print(f"PENDING branch={branch} name={name} reason=provider permission/API access not verified")
        print("Existing completed records:", len(previous.get("updates", {})))
        print("Existing live records retained:", len(previous.get("live", {})))
        return

    # Provider adapters must be added below only after permission is verified.
    raise SystemExit("Provider adapter registry is non-empty but no approved adapter runner exists.")

if __name__ == "__main__":
    main()
