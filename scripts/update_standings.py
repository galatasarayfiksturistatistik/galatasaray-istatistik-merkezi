#!/usr/bin/env python3
"""Collect live standings from federation pages for the GIM site."""
import json, re
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

S = requests.Session()
S.headers.update({
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/json,*/*",
    "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8",
    "Referer": "https://www.google.com/"
})
TABLES, ERRORS = [], []

def norm(s):
    return re.sub(r"\\s+", " ", str(s or "")).strip()

def row(rank, team, played="", wins="", draws="", losses="", scored="", conceded="", diff="", points=""):
    return {"rank":rank,"team":team,"played":played,"wins":wins,"draws":draws,"losses":losses,
            "for":scored,"against":conceded,"difference":diff,"points":points}

def table_from_html(url, branch, kind, name, group, source, header_aliases, team_hint="GALATASARAY"):
    r = S.get(url, timeout=35)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    found = []
    for table in soup.find_all("table"):
        trs = table.find_all("tr")
        matrix = [[norm(c.get_text(" ", strip=True)) for c in tr.find_all(["th","td"])] for tr in trs]
        matrix = [x for x in matrix if x]
        if len(matrix) < 2:
            continue
        joined = " ".join(matrix[0]).lower()
        if not any(k in joined for k in header_aliases):
            continue
        for raw in matrix[1:]:
            vals = [x for x in raw if x]
            if len(vals) < 5:
                continue
            if not re.match(r"^\\d+$", vals[0]):
                continue
            # Federation pages may include team logos as separate cells; preserve the team cell by locating a Galatasaray row.
            if any("GALATASARAY" in v.upper() for v in vals):
                idx = next(i for i,v in enumerate(vals) if "GALATASARAY" in v.upper())
                if idx + 1 < len(vals) and re.match(r"^\\d+$", vals[idx+1]):
                    vals.pop(idx+1)
            found.append(vals)
        if found:
            break
    if not found:
        print("HTML TABLE DEBUG", url, "table_count", len(soup.find_all("table")))
        for tb in soup.find_all("table")[:5]:
            trs=tb.find_all("tr")
            print("TABLE SAMPLE", [[norm(x.get_text(" ",strip=True)) for x in tr.find_all(["th","td"])] for tr in trs[:3]])
        print("GALATASARAY CONTEXT", norm(soup.get_text(" ",strip=True))[0:1800])
        raise RuntimeError("Federasyon sayfasında puan tablosu ayrıştırılamadı; HTTP {} / sayfa başlığı: {}".format(r.status_code, norm(soup.title.get_text() if soup.title else "")[:100]))
    rows = []
    for v in found:
        if kind == "volleyball":
            # S, Takım, O, G, M, P, A, V, SAV, ...
            rows.append(row(v[0],v[1],v[2],v[3],"",v[4],v[6] if len(v)>6 else "",v[7] if len(v)>7 else "",v[8] if len(v)>8 else "",v[5]))
        else:
            # TFF: sıra, takım, O, G, B, M, A, Y, AV, P
            rows.append(row(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8],v[9] if len(v)>9 else ""))
    return {"branch":branch,"kind":kind,"name":name,"group":group,
            "groups":[{"name":name,"rows":rows}],"source":source}

def add_table(*args, **kwargs):
    try:
        t = table_from_html(*args, **kwargs)
        TABLES.append(t)
        print("OK:", t["name"], "rows:", len(t["groups"][0]["rows"]), "source:", t["source"])
    except Exception as e:
        ERRORS.append({"name":args[3],"error":str(e)})
        print("ERROR:", args[3], str(e))

def sofascore(feed):
    base="https://www.sofascore.com/api/v1"
    url=f"{base}/unique-tournament/{feed['id']}/seasons"
    r=S.get(url,timeout=25)
    try: root=r.json()
    except Exception: root={}
    if r.status_code != 200 or not root.get("seasons"):
        raise RuntimeError("Sofascore HTTP {}: {}".format(r.status_code, norm(r.text)[:240]))
    seasons=root["seasons"]
    season=next((x for x in seasons if "2026" in str(x.get("year","")) or "2026/2027" in str(x.get("name",""))),seasons[0])
    rr=S.get(f"{base}/unique-tournament/{feed['id']}/season/{season['id']}/standings/total",timeout=25)
    data=rr.json()
    groups=[]
    for group in data.get("standings",[]):
        rows=[]
        for x in group.get("rows",[]):
            team=x.get("team") or {}
            rows.append(row(x.get("position",""),team.get("name","—"),x.get("matches",""),x.get("wins",""),x.get("draws",""),x.get("losses",""),x.get("scoresFor",""),x.get("scoresAgainst",""),x.get("scoreDiffFormatted",""),x.get("points","")))
        if rows: groups.append({"name":group.get("name") or feed["name"],"rows":rows})
    if not groups: raise RuntimeError("Sofascore boş tablo döndürdü: "+norm(rr.text)[:200])
    return {"branch":feed["branch"],"kind":feed["kind"],"name":feed["name"],"group":feed["group"],"groups":groups,"source":"Sofascore"}

def main():
    # Football: official TFF league table.
    add_table("https://www.tff.org/Default.aspx?pageId=198",0,"football","Trendyol Süper Lig","Lig","TFF",["takım","o","g","b","m","puan"])
    # Volleyball: official TVF league pages.
    add_table("https://tvf.org.tr/lig/efeler-ligi",4,"volleyball","SMS Grup Efeler Ligi","Lig","TVF",["takım adı","o","g","m","p"])
    add_table("https://tvf.org.tr/lig/sultanlar-ligi",5,"volleyball","Vodafone Sultanlar Ligi","Lig","TVF",["takım adı","o","g","m","p"])
    # Other domestic and European competitions remain on the public scoreboard feed until their federation pages are mapped.
    feeds=[
      (0,"football","UEFA Şampiyonlar Ligi",7,"Avrupa"),
      (1,"football","Suwen Kadın Futbol Süper Ligi",23427,"Lig"),
      (2,"basketball","Türkiye Sigorta Basketbol Süper Ligi",519,"Lig"),
      (3,"basketball","Halkbank Kadınlar Basketbol Süper Ligi",1532,"Lig"),
      (3,"basketball","EuroLeague Women",1167,"Avrupa"),
      (4,"volleyball","CEV Şampiyonlar Ligi",586,"Avrupa"),
      (5,"volleyball","CEV Şampiyonlar Ligi Kadınlar",587,"Avrupa"),
    ]
    for branch,kind,name,tournament,group in feeds:
        try:
            t=sofascore({"branch":branch,"kind":kind,"name":name,"id":tournament,"group":group})
            TABLES.append(t); print("OK:",name,"rows:",sum(len(g["rows"]) for g in t["groups"]))
        except Exception as e:
            ERRORS.append({"name":name,"error":str(e)}); print("ERROR:",name,str(e))
    # TBESF homepage is Vue-rendered. Capture the current API contract for the next source adapter;
    # do not publish fabricated or stale rows when its live payload is unavailable.
    try:
        html=S.get("https://www.tbesf.org.tr/tr/",timeout=30).text
        soup=BeautifulSoup(html,"html.parser")
        script_urls=[x.get("src") for x in soup.find_all("script") if x.get("src")]
        print("TBESF SCRIPTS", script_urls)
        for src in script_urls:
            full=src if src.startswith("http") else "https://www.tbesf.org.tr/"+src.lstrip("/")
            try:
                asset=S.get(full,timeout=15).text
                if "WSProvider" in asset or "postRequest" in asset:
                    print("TBESF PROVIDER ASSET",full,asset[:10000])
            except Exception: pass
        js=S.get("https://www.tbesf.org.tr/assets/js/takim.js?v=2.0.0",timeout=25).text
        lines=js.splitlines()
        for i,line in enumerate(lines):
            if "async ligDetayGetir" in line or "async anasayfaLigDetayGetir" in line:
                print("TBESF API FUNCTION:", "\\n".join(lines[max(0,i-3):min(len(lines),i+28)])[:7000])
        ERRORS.append({"name":"Tekerlekli Sandalye Basketbol Süper Ligi","error":"TBESF canlı tablo API'si henüz eşleştirilmedi; veri uydurulmadı."})
    except Exception as e:
        ERRORS.append({"name":"Tekerlekli Sandalye Basketbol Süper Ligi","error":"TBESF kaynak erişimi: "+str(e)})
    output={"updatedAt":datetime.now(timezone.utc).isoformat(),"tables":TABLES,"errors":ERRORS}
    Path("standings.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print("SAVED",len(TABLES),"tables;",len(ERRORS),"errors")

if __name__=="__main__":
    main()
