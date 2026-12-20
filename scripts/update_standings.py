#!/usr/bin/env python3
"""Build same-page standings data for GIM from public league feeds."""
import json, re, time
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

BASE = "https://www.sofascore.com/api/v1"
# Sofascore unique tournament IDs. Domestic competitions are separated by branch.
FEEDS = [
    {"branch":0,"kind":"football","name":"Trendyol Süper Lig","id":52,"group":"Lig"},
    {"branch":0,"kind":"football","name":"UEFA Şampiyonlar Ligi","id":7,"group":"Avrupa"},
    {"branch":1,"kind":"football","name":"Suwen Kadın Futbol Süper Ligi","id":23427,"group":"Lig"},
    {"branch":2,"kind":"basketball","name":"Türkiye Sigorta Basketbol Süper Ligi","id":519,"group":"Lig"},
    {"branch":3,"kind":"basketball","name":"Halkbank Kadınlar Basketbol Süper Ligi","id":1532,"group":"Lig"},
    {"branch":3,"kind":"basketball","name":"EuroLeague Women","id":1167,"group":"Avrupa"},
    {"branch":4,"kind":"volleyball","name":"SMS Grup Efeler Ligi","id":967,"group":"Lig"},
    {"branch":4,"kind":"volleyball","name":"CEV Şampiyonlar Ligi","id":586,"group":"Avrupa"},
    {"branch":5,"kind":"volleyball","name":"Vodafone Sultanlar Ligi","id":969,"group":"Lig"},
    {"branch":5,"kind":"volleyball","name":"CEV Şampiyonlar Ligi Kadınlar","id":587,"group":"Avrupa"},
]
SESSION = requests.Session()
SESSION.headers.update({"User-Agent":"Mozilla/5.0 (compatible; GalatasarayIstatistikMerkezi/1.0)","Accept":"application/json,text/html,*/*","Referer":"https://www.sofascore.com/"})

def sofasc_table(feed):
    root = SESSION.get(f"{BASE}/unique-tournament/{feed['id']}/seasons", timeout=25).json()
    seasons = root.get("seasons", [])
    season = next((s for s in seasons if re.search(r"2026/2027|2026/27|26/27", str(s.get("name",""))+" "+str(s.get("year","")))), None)
    if not season:
        season = next((s for s in seasons if "2026" in str(s.get("year",""))), None)
    if not season:
        print("SOFASCORE SEASONS DEBUG", feed["id"], "root keys", list(root.keys()), "seasons sample", seasons[:3])
        raise RuntimeError("2026-27 season not listed")
    data = SESSION.get(f"{BASE}/unique-tournament/{feed['id']}/season/{season['id']}/standings/total", timeout=25).json()
    groups = []
    for group in data.get("standings", []):
        rows = []
        for r in group.get("rows", []):
            team = r.get("team") or {}
            rows.append({
                "rank": r.get("position") or r.get("positionInStandings") or "",
                "team": team.get("name") or r.get("teamName") or "—",
                "played": r.get("matches") if r.get("matches") is not None else r.get("played", ""),
                "wins": r.get("wins", ""),
                "draws": r.get("draws", ""),
                "losses": r.get("losses", ""),
                "for": r.get("scoresFor", r.get("pointsFor", "")),
                "against": r.get("scoresAgainst", r.get("pointsAgainst", "")),
                "difference": r.get("scoreDiffFormatted", r.get("pointsDiff", "")),
                "points": r.get("points", r.get("pointsTotal", "")),
            })
        if rows:
            groups.append({"name": group.get("name") or feed["name"], "rows": rows})
    if not groups:
        raise RuntimeError("empty standings response")
    return {"branch":feed["branch"],"kind":feed["kind"],"name":feed["name"],"group":feed["group"],"groups":groups,"source":"Sofascore"}

def wheelchair_table():
    url = "https://www.tbesf.org.tr/tr/"
    html = SESSION.get(url, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    for table in soup.find_all("table"):
        matrix = [[c.get_text(" ", strip=True) for c in row.find_all(["th","td"])] for row in table.find_all("tr")]
        matrix = [r for r in matrix if r]
        if not matrix:
            continue
        header = " ".join(matrix[0]).lower()
        if "kulüp" not in header or not all(k in header for k in ["o","g","m","p"]):
            continue
        rows = []
        for raw in matrix[1:]:
            if len(raw) < 8 or not raw[0].strip().isdigit():
                continue
            rows.append({"rank":raw[0],"team":raw[1],"played":raw[2],"wins":raw[3],"draws":"","losses":raw[4],"for":raw[5],"against":raw[6],"difference":raw[7],"points":raw[8] if len(raw)>8 else ""})
        if rows:
            return {"branch":6,"kind":"wheelchair","name":"Tekerlekli Sandalye Basketbol Süper Ligi","group":"Lig","groups":[{"name":"2026-27 Süper Lig","rows":rows}],"source":"Türkiye Bedensel Engelliler Spor Federasyonu"}
    script_sources = [tag.get("src") for tag in soup.find_all("script") if tag.get("src")]
    try:
        js_url = "https://www.tbesf.org.tr/assets/js/takim.js?v=2.0.0"
        js_text = SESSION.get(js_url, timeout=20).text
        print("TBESF TEAM JS HINTS:", [line.strip()[:500] for line in js_text.splitlines() if any(k in line.lower() for k in ["api", "lig", "puan", "takim"])][:30])
    except Exception as exc:
        print("TBESF JS ERROR:", str(exc))
    print("TBESF SCRIPT SOURCES:", script_sources)
    inline = [tag.get_text(" ", strip=True) for tag in soup.find_all("script") if tag.get_text(strip=True)]
    print("TBESF INLINE API HINTS:", [x[:500] for x in inline if "api" in x.lower() or "lig" in x.lower()][:8])
    raise RuntimeError("TBESF standings table not found")

def main():
    tables, errors = [], []
    for feed in FEEDS:
        try:
            tables.append(sofasc_table(feed))
        except Exception as exc:
            errors.append({"name":feed["name"],"error":str(exc)})
    try:
        tables.append(wheelchair_table())
    except Exception as exc:
        errors.append({"name":"Tekerlekli Sandalye Basketbol Süper Ligi","error":str(exc)})
    output = {"updatedAt":datetime.now(timezone.utc).isoformat(),"tables":tables,"errors":errors}
    Path("standings.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Saved {len(tables)} competition tables; {len(errors)} feed errors")
    for error in errors:
        print("FEED ERROR {}: {}".format(error["name"], error["error"]))

if __name__ == "__main__":
    main()
