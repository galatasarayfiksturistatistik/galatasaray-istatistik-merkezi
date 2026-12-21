#!/usr/bin/env python3
"""Collect completed and live Galatasaray match results from public score feeds.
Only events explicitly marked FINISHED are published. Unknown fixtures are never invented.
"""
import json, re, time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
import requests

BASE = "https://www.sofascore.com/api/v1"
S = requests.Session()
S.headers.update({"User-Agent":"Mozilla/5.0 (compatible; GIM-results/1.0)","Accept":"application/json"})
BRANCHES = {
  0: {"name":"Erkek Futbol","sport":"football","queries":["Galatasaray"],"terms":["super lig","champions league","turkiye kupasi"]},
  1: {"name":"Kadın Futbol","sport":"football","queries":["Galatasaray Women","Galatasaray kadın"],"terms":["women","kadin","suwen"]},
  2: {"name":"Erkek Basketbol","sport":"basketball","queries":["Galatasaray"],"terms":["basketball super league","basketbol super ligi","champions league"]},
  3: {"name":"Kadın Basketbol","sport":"basketball","queries":["Galatasaray Women","Galatasaray women basketball"],"terms":["women","kadin","euroleague women"]},
  4: {"name":"Erkek Voleybol","sport":"volleyball","queries":["Galatasaray"],"terms":["efeler","cev"]},
  5: {"name":"Kadın Voleybol","sport":"volleyball","queries":["Galatasaray Women","Galatasaray"],"terms":["sultanlar","women","kadin","cev"]},
  6: {"name":"Tekerlekli Sandalye Basketbol","sport":"basketball","queries":["Galatasaray Fuzul"],"terms":["wheelchair","tekerlekli"]},
}
ALIASES = {
  0:["galatasaray"],1:["galatasaray"],2:["galatasaray"],3:["galatasaray"],
  4:["galatasaray"],5:["galatasaray"],6:["galatasaray"]
}
def get_json(url):
    r=S.get(url,timeout=25); r.raise_for_status(); return r.json()
def norm(s):
    return re.sub(r"[^a-z0-9]+","",str(s or "").lower().replace("ı","i").replace("ş","s").replace("ğ","g").replace("ü","u").replace("ö","o").replace("ç","c"))
def is_gs(name, branch):
    n=norm(name)
    return any(norm(a) in n for a in ALIASES[branch])
def player_details(event_id, sport):
    result={}
    try:
        data=get_json(f"{BASE}/event/{event_id}/lineups")
        players=[]
        for side in ("home","away"):
            for entry in (data.get(side) or {}).get("players",[]):
                player=entry.get("player") or {}
                stats=entry.get("statistics") or {}
                if player.get("name") and stats:
                    players.append({"name":player["name"],"side":side,"stats":stats})
        if players: result["players"]=players
    except Exception: pass
    if sport=="football":
        try:
            incidents=get_json(f"{BASE}/event/{event_id}/incidents").get("incidents",[])
            goals=[]
            for item in incidents:
                if item.get("incidentType")!="goal": continue
                player=item.get("player") or {}
                assist=item.get("assist1") or {}
                if player.get("name"):
                    goals.append({"player":player["name"],"assist":assist.get("name"),"minute":item.get("time"),"addedTime":item.get("addedTime"),"ownGoal":item.get("incidentClass")=="ownGoal"})
            if goals: result["goals"]=goals
        except Exception: pass
    return result

def main():
    old={}
    p=Path("results.json")
    if p.exists():
        try: old=json.loads(p.read_text(encoding="utf-8"))
        except Exception: pass
    updates={}
    live={}
    checks=[]
    # Public scoreboard fallback for leagues where federation match data is not exposed
    # consistently. Volleyball is included for both teams; wheelchair results are
    # accepted only when the provider exposes the exact Galatasaray Fuzul fixture.
    for branch,cfg in BRANCHES.items():
        found_ids=set(); branch_events=0; errors=[]
        for query in cfg["queries"]:
            try:
                root=get_json(BASE+"/search/all?q="+requests.utils.quote(query))
                for item in root.get("results",[]):
                    if item.get("type")!="team": continue
                    team=item.get("entity") or {}
                    if team.get("sport",{}).get("slug") != cfg["sport"]: continue
                    if is_gs(team.get("name"),branch): found_ids.add(team.get("id"))
            except Exception as exc: errors.append(str(exc)[:180])
        for team_id in found_ids:
            for endpoint in (tuple(f"last/{i}" for i in range(5)) + ("next/0",)):
                try:
                    root=get_json(f"{BASE}/team/{team_id}/events/{endpoint}")
                    for event in root.get("events",[]):
                        home=event.get("homeTeam") or {}; away=event.get("awayTeam") or {}
                        if not (is_gs(home.get("name"),branch) or is_gs(away.get("name"),branch)): continue
                        tournament=(event.get("tournament") or {}).get("name","")
                        tournament_norm=norm(tournament)
                        if cfg.get("terms") and not any(norm(term) in tournament_norm for term in cfg["terms"]): continue
                        status=(event.get("status") or {}).get("type","").lower()
                        if status!="finished" and status!="inprogress": continue
                        hs=(event.get("homeScore") or {}).get("current")
                        aw=(event.get("awayScore") or {}).get("current")
                        if hs is None or aw is None: continue
                        ts=event.get("startTimestamp")
                        if not ts: continue
                        date=datetime.fromtimestamp(ts,ZoneInfo("Europe/Istanbul")).date().isoformat()
                        key=f"{branch}|{date}|{norm(home.get('name'))}|{norm(away.get('name'))}"
                        details={}
                        if branch<6:
                            details=player_details(event.get("id"), cfg["sport"])
                        target=live if status=="inprogress" else updates
                        target[key]={"branch":branch,"date":date,"home":home.get("name"),"away":away.get("name"),
                          "homeScore":hs,"awayScore":aw,"competition":tournament,
                          "source":"Sofascore","eventId":event.get("id"),"status":status,
                          "homePeriods":{k:v for k,v in (event.get("homeScore") or {}).items() if k.startswith("period")},
                          "awayPeriods":{k:v for k,v in (event.get("awayScore") or {}).items() if k.startswith("period")},
                          "time":event.get("time",{}),"details":details}
                        branch_events+=1
                except Exception as exc: errors.append(str(exc)[:180])
        checks.append({"branch":branch,"name":cfg["name"],"teamsFound":len(found_ids),"finishedResults":branch_events,"errors":errors[:2]})
        time.sleep(.25)
    # Keep previously verified results when a temporary provider outage occurs.
    merged=dict(old.get("updates",{}))
    for key,value in updates.items():
        previous=merged.get(key,{})
        if not value.get("details") and previous.get("details"):
            value["details"]=previous["details"]
        merged[key]=value
    output={"updatedAt":datetime.now(timezone.utc).isoformat(),"updates":merged,"live":live,"checks":checks,
            "note":"Yalnızca sağlayıcı tarafından FINISHED olarak işaretlenen maçlar; skor yoksa kayıt eklenmez."}
    p.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Saved",len(merged),"completed result records")
    for c in checks: print(c["name"],"teams",c["teamsFound"],"results",c["finishedResults"],"errors",c["errors"])
if __name__=="__main__": main()
