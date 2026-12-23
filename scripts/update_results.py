#!/usr/bin/env python3
"""Read public official club RSS; only apply unambiguous final scores to existing fixtures."""
import json, re, unicodedata, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from datetime import timezone, timedelta
TR = timezone(timedelta(hours=3))
URL = "https://www.galatasaray.org/xml/gs.rss"
def norm(s):
    s = unicodedata.normalize("NFKD", s.casefold().replace("ı","i"))
    return re.sub(r"[^a-z0-9]+"," ", "".join(c for c in s if not unicodedata.combining(c))).strip()
def main():
    path = Path("results.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    req = urllib.request.Request(URL, headers={"User-Agent":"GIM-results/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        root = ET.fromstring(response.read())
    # Fixture rows are stored as JSON-compatible arrays in the site.
    html = Path("index.html").read_text(encoding="utf-8")
    rows = []
    for line in html.splitlines():
        try:
            row = json.loads(line.strip().rstrip(","))
            if isinstance(row, list) and len(row)>=5 and isinstance(row[2],int) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(row[0])):
                rows.append(row)
        except (ValueError, TypeError):
            pass
    updates = data.setdefault("updates", {})
    changed = False
    for item in root.findall(".//item"):
        title = item.findtext("title","")
        link = item.findtext("link","")
        if not link.startswith("https://www.galatasaray.org/haber/"):
            continue
        try:
            date = parsedate_to_datetime(item.findtext("pubDate","")).astimezone(TR).date().isoformat()
        except (ValueError, TypeError, OverflowError):
            continue
        # Require a score in the headline and exactly one matching scheduled opponent.
        score = re.search(r"(?<!\d)(\d{1,3})\s*[-–:]\s*(\d{1,3})(?!\d)",title)
        if not score:
            continue
        left, right = title[:score.start()], title[score.end():]
        if "galatasaray" not in norm(left):
            continue
        opponent = norm(right)
        if not opponent or len(opponent)<3:
            continue
        matches = []
        for row in rows:
            if row[0] != date: continue
            raw = str(row[3])
            existing = re.search(r"\d+\s*[-–:]\s*\d+",raw)
            if existing: continue
            name = norm(raw)
            if "galatasaray" in name and (" "+opponent+" ") in (" "+name+" "):
                matches.append(row)
        if len(matches)!=1: continue
        row=matches[0]
        # Only home club fixtures; avoid reversing scores for away matches.
        if not norm(row[3]).startswith("galatasaray"): continue
        key="official-"+date+"-"+str(row[2])+"-"+opponent.replace(" ","-")
        record={"date":date,"branch":row[2],"status":"finished","home":"Galatasaray","away":right.strip(" -–"),"homeScore":int(score[1]),"awayScore":int(score[2]),"source":link}
        if updates.get(key)!=record:
            updates[key]=record
            changed=True
    if changed:
        from datetime import datetime
        data["updatedAt"]=datetime.now(TR).isoformat()
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Official RSS results updated:",changed)
if __name__=="__main__": main()
