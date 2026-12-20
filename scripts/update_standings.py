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
    return re.sub(r"\s+", " ", str(s or "")).strip()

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
        if kind == "volleyball":
            header = next((i for i, rr in enumerate(matrix) if {"S","TAKIM ADI","O","G","M","P","A","V","SAV"}.issubset({x.upper() for x in rr})), None)
        elif kind == "basketball":
            header = next((i for i, rr in enumerate(matrix) if {"O","G","M","A","Y","AV","P"}.issubset({x.upper() for x in rr})), None)
        else:
            header = next((i for i, rr in enumerate(matrix) if {"O","G","B","M","A","Y","AV","P"}.issubset({x.upper() for x in rr})), None)
        if header is None:
            continue
        for raw in matrix[header+1:]:
            vals = [x for x in raw if x]
            if len(vals) < 5:
                continue
            if kind == "football" and re.match(r"^\d+\.\s*", vals[0]):
                m = re.match(r"^(\d+)\.\s*(.+)$", vals[0])
                if m:
                    vals = [m.group(1), m.group(2)] + vals[1:]
            if not re.match(r"^\d+$", vals[0]):
                continue
            # TFF'nin "Devre" ara başlıklarını, takım adı hangi hücreye
            # kaymış olursa olsun puan cetveline alma.
            if any(re.search(r"devre", cell, re.IGNORECASE) for cell in vals):
                continue
            if kind == "volleyball" and len(vals) > 3:
                # TVF tables often have a logo cell and then the actual club name.
                if vals[1].lower().startswith("image:") and len(vals) > 2:
                    vals.pop(1)
            found.append(vals)
        if found:
            break
    if not found:
        print("HTML TABLE DEBUG", url, "table_count", len(soup.find_all("table")))
        for tb in [tb for tb in soup.find_all("table") if "GALATASARAY" in norm(tb.get_text(" ",strip=True)).upper()][:5]:
            trs=tb.find_all("tr")
            print("TABLE SAMPLE", [[norm(x.get_text(" ",strip=True)) for x in tr.find_all(["th","td"])] for tr in trs[:3]])
        print("GALATASARAY CONTEXT", norm(soup.get_text(" ",strip=True))[0:1800])
        raise RuntimeError("Federasyon sayfasında puan tablosu ayrıştırılamadı; HTTP {} / sayfa başlığı: {}".format(r.status_code, norm(soup.title.get_text() if soup.title else "")[:100]))
    rows = []
    for index, v in enumerate(found, 1):
        v = v + [""] * max(0, 10-len(v))
        # Futbol cetvellerinde "Devre" ara satırları takım değildir;
        # ayıklandıktan sonra gerçek takımlar 1'den başlayarak sıralanır.
        if kind == "football":
            v[0] = str(index)
        if kind == "volleyball":
            # S, Takım, O, G, M, P, A, V, SAV
            rows.append(row(v[0],v[1],v[2],v[3],"",v[4],v[6],v[7],v[8],v[5]))
        elif kind == "basketball":
            # S, Takım, O, G, M, A, Y, AV, P
            rows.append(row(v[0],v[1],v[2],v[3],"",v[4],v[5],v[6],v[7],v[8]))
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
    # Keep the last verified tables available if a source temporarily fails.
    previous = {}
    previous_path = Path("standings.json")
    if previous_path.exists():
        try:
            previous = json.loads(previous_path.read_text(encoding="utf-8"))
        except Exception as exc:
            print("WARNING: previous standings.json could not be read:", str(exc)[:180])

    # Football: official TFF league table.
    add_table("https://www.tff.org/Default.aspx?hafta=16&pageId=198",0,"football","Trendyol Süper Lig","Lig","TFF",["takım","o","g","b","m","puan"])
    add_table("https://www.tff.org/Default.aspx?pageId=1000",1,"football","Suwen Kadın Futbol Süper Ligi","Lig","TFF",["takım","o","g","b","m","puan"])
    # Basketball: official TBF league pages.
    add_table("https://www.tbf.org.tr/ligler/bsl-2026-2027",2,"basketball","Türkiye Sigorta Basketbol Süper Ligi","Lig","TBF",["o","g","m","a","y","av","p"])
    add_table("https://www.tbf.org.tr/ligler/15311",3,"basketball","Halkbank Kadınlar Basketbol Süper Ligi","Lig","TBF",["o","g","m","a","y","av","p"])
    # Volleyball: official TVF league pages.
    add_table("https://tvf.org.tr/lig/efeler-ligi",4,"volleyball","SMS Grup Efeler Ligi","Lig","TVF",["takım adı","o","g","m","p"])
    add_table("https://tvf.org.tr/lig/sultanlar-ligi",5,"volleyball","Vodafone Sultanlar Ligi","Lig","TVF",["takım adı","o","g","m","p"])
    # Other domestic and European competitions remain on the public scoreboard feed until their federation pages are mapped.
    feeds=[
      (0,"football","UEFA Şampiyonlar Ligi",7,"Avrupa"),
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
    # TBESF publishes the wheelchair league table through its own JSON service.
    try:
        api="https://www.tbesf.org.tr/tbesf-api/webservis.php"
        response=S.post(api,data={"serviceName":"takim","methodName":"ligSezonAnasayfa","data[sporID]":"2"},timeout=35)
        payload=response.json()
        print("TBESF API STATUS",response.status_code,"keys",list(payload.keys()),"ligler type",type(payload.get("ligler")).__name__)
        ligler=payload.get("ligler") or []
        chosen=next((x for x in ligler if "süper" in norm(x.get("ligBaslik","")).lower()),None)
        print("TBESF LIG SAMPLE",json.dumps(chosen or (ligler[0] if ligler else {}),ensure_ascii=False)[:5000])
        if chosen:
            raw=chosen.get("puanTablosu") or chosen.get("puanTablo") or chosen.get("takimlar") or []
            rows=[]
            for i,x in enumerate(raw,1):
                rows.append(row(x.get("sira",i),x.get("baslik") or x.get("takimBaslik") or x.get("takimAdi") or x.get("takim"),x.get("oynananMac",""),x.get("galibiyet",""),x.get("beraberlik",""),x.get("maglubiyet",""),x.get("attigiGol",""),x.get("yedigiGol",""),x.get("averaj",""),x.get("puan","")))
            if rows:
                TABLES.append({"branch":6,"kind":"wheelchair","name":"Tekerlekli Sandalye Basketbol Süper Ligi","group":"Lig","groups":[{"name":norm(chosen.get("ligBaslik")),"rows":rows}],"source":"Türkiye Bedensel Engelliler Spor Federasyonu"})
            else:
                ERRORS.append({"name":"Tekerlekli Sandalye Basketbol Süper Ligi","error":"TBESF API yanıtı alındı ancak tablo alanı eşleştirilemedi."})
        else:
            ERRORS.append({"name":"Tekerlekli Sandalye Basketbol Süper Ligi","error":"TBESF API yanıtında Süper Lig bulunamadı."})
    except Exception as e:
        ERRORS.append({"name":"Tekerlekli Sandalye Basketbol Süper Ligi","error":"TBESF API: "+str(e)})
    # Preserve every previously published competition table whose refresh failed.
    # A temporary HTTP/API error must never erase a table from the live site.
    successful = {(int(t.get("branch",-1)), norm(t.get("name")), norm(t.get("group"))) for t in TABLES}
    preserved = 0
    for old_table in previous.get("tables", []):
        key = (int(old_table.get("branch",-1)), norm(old_table.get("name")), norm(old_table.get("group")))
        if key not in successful:
            TABLES.append(old_table)
            preserved += 1

    output={"updatedAt":datetime.now(timezone.utc).isoformat(),"tables":TABLES,"errors":ERRORS,
            "preservedPreviousTables":preserved}
    Path("standings.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print("SAVED",len(TABLES),"tables;",preserved,"previous tables preserved;",len(ERRORS),"errors")

if __name__=="__main__":
    main()
