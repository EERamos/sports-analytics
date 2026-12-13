#!/usr/bin/env python3
"""
Fuera de la bolsa / bootleg proxy y EPA — NFL 2022-2026 (FTN + pbp).
Datos: nflverse open data (CC-BY). EPA/CPOE son modelos nflfastR.
Verificación/pivote: FTN charting no trae is_bootleg; sí is_qb_out_of_pocket
e is_play_action (verificado 2022-2026). Proxy declarado: bootleg ≈
play-action + fuera de bolsa (diseñado); fuera sin play-action ≈ scramble/
presión extendida. No se observa intención ni dirección del rollout.
Método: pases REG chartados (play_type pass, down 1-4, sin kneel/spike);
grupos dentro/fuera x play-action; EPA, residuo por contexto (down x
distancia x zona), éxito, sack/INT/TD, air yards, CPOE, shotgun; por down,
temporada, equipo-temporada (uso fuera 150+ pases) y QB-temporada (40+
fuera). Persistencia uso equipo.
Límites: charting humano FTN; selección (salir suele ser por presión);
2026 en curso; sin cobertura defensiva en el abierto.
Uso: python3 nfl/src/nfl_out_of_pocket_epa.py
Salida: docs/data/nfl_out_of_pocket.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2022,2027))
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def bucket(r):
    d=int(r["down"]); ytg=fnum(r["ydstogo"]) or 0; yl=fnum(r["yardline_100"]) or 50
    dist="1-3" if ytg<=3 else "4-6" if ytg<=6 else "7-10" if ytg<=10 else "11+"
    zone="red" if yl<=20 else "mid" if yl<=50 else "propio"
    return (d,dist,zone)
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    def mean(key):
        vals=[r[key] for r in sel if r[key] is not None]
        return round(statistics.mean(vals),3) if vals else None
    return {"n":n,"epa":mean("epa"),"epa_adj":mean("adj"),
      "success_rate":round(statistics.mean(r["epa"]>0 for r in sel),4),
      "sack_rate":round(statistics.mean(r["sack"] for r in sel),4),
      "int_rate":round(statistics.mean(r["interception"] for r in sel),4),
      "td_rate":round(statistics.mean(r["td"] for r in sel),4),
      "complete_rate":round(statistics.mean(r["complete"] for r in sel),4),
      "air_yards":round(mean("air_yards"),2) if mean("air_yards") is not None else None,
      "cpoe":round(mean("cpoe"),2) if mean("cpoe") is not None else None,
      "shotgun_rate":round(statistics.mean(r["shotgun"] for r in sel),4),
      "yards":round(mean("yards"),2) if mean("yards") is not None else None}
def main():
    rows=[]; pbp_passes=0; dates=[]
    for year in YEARS:
        ftn={}
        for r in csv.DictReader(open(CACHE/f"ftn_charting_{year}.csv",encoding="utf-8")):
            ftn[(r["nflverse_game_id"],r["nflverse_play_id"])]=r
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["play_type"]!="pass" or r["down"] not in ("1","2","3","4") or r["qb_kneel"]=="1" or r["qb_spike"]=="1": continue
                pbp_passes+=1
                ch=ftn.get((r["game_id"],r["play_id"]))
                if ch is None: continue
                rows.append({"year":year,"team":r["posteam"],"qb":r["passer_player_name"],
                  "down":int(r["down"]),"epa":fnum(r["epa"]) or 0.0,"bucket":bucket(r),
                  "out":ch["is_qb_out_of_pocket"]=="TRUE","pa":ch["is_play_action"]=="TRUE",
                  "sack":r["sack"]=="1","interception":r["interception"]=="1",
                  "td":r["pass_touchdown"]=="1","complete":r["complete_pass"]=="1",
                  "air_yards":fnum(r["air_yards"]),"cpoe":fnum(r["cpoe"]),
                  "shotgun":r["shotgun"]=="1","yards":fnum(r["yards_gained"])})
                dates.append(r["game_date"])
    bsum=defaultdict(list)
    for r in rows: bsum[r["bucket"]].append(r["epa"])
    bmean={b:statistics.mean(v) for b,v in bsum.items()}
    for r in rows: r["adj"]=r["epa"]-bmean[r["bucket"]]
    groups=[]
    for label,sel in (("Dentro de la bolsa",[r for r in rows if not r["out"]]),
                      ("Fuera de la bolsa",[r for r in rows if r["out"]]),
                      ("Bootleg proxy: PA + fuera",[r for r in rows if r["out"] and r["pa"]]),
                      ("Fuera sin play-action",[r for r in rows if r["out"] and not r["pa"]]),
                      ("Play-action dentro",[r for r in rows if not r["out"] and r["pa"]]),
                      ("Sin PA, dentro",[r for r in rows if not r["out"] and not r["pa"]])):
        groups.append({"group":label,"share":round(len(sel)/len(rows),4),**agg(sel)})
    by_down=[]
    for d in (1,2,3,4):
        for label,sel in (("dentro",[r for r in rows if r["down"]==d and not r["out"]]),
                          ("fuera",[r for r in rows if r["down"]==d and r["out"]])):
            by_down.append({"group":f"{d}º down · {label}",**agg(sel)})
    by_year=[]
    for y in YEARS:
        sel=[r for r in rows if r["year"]==y]; out=[r for r in sel if r["out"]]
        by_year.append({"group":str(y),"year":y,"out_share":round(len(out)/len(sel),4),
          "epa_out":agg(out)["epa"],"epa_in":agg([r for r in sel if not r["out"]])["epa"],
          "bootleg_n":sum(1 for r in sel if r["out"] and r["pa"]),**agg(sel)})
    by_team=defaultdict(list); by_qb=defaultdict(list)
    for r in rows:
        by_team[(r["team"],r["year"])].append(r)
        if r["qb"]: by_qb[(r["qb"],r["team"],r["year"])].append(r)
    teams=[]
    for (team,year),sel in by_team.items():
        if len(sel)<150: continue
        out=[r for r in sel if r["out"]]; boot=[r for r in sel if r["out"] and r["pa"]]
        teams.append({"team":team,"season":year,"plays":len(sel),
          "out_share":round(len(out)/len(sel),4),"epa_out":agg(out)["epa"],
          "epa_in":agg([r for r in sel if not r["out"]])["epa"],
          "bootleg_share":round(len(boot)/len(sel),4),"epa_bootleg":agg(boot)["epa"] if boot else None})
    teams.sort(key=lambda x:-x["out_share"])
    qbs=[]
    for (qb,team,year),sel in by_qb.items():
        out=[r for r in sel if r["out"]]
        if len(out)<40: continue
        qbs.append({"qb":qb,"team":team,"season":year,"plays":len(sel),"out_n":len(out),
          "out_share":round(len(out)/len(sel),4),"epa_out":agg(out)["epa"],
          "epa_in":agg([r for r in sel if not r["out"]])["epa"],
          "int_out":agg(out)["int_rate"],"td_out":agg(out)["td_rate"]})
    qbs.sort(key=lambda x:-x["epa_out"])
    share_by_team=defaultdict(dict)
    for t in teams: share_by_team[t["team"]][t["season"]]=t["out_share"]
    pairs=[(d[y],d[y+1]) for d in share_by_team.values() for y in d if y+1 in d]
    out={"meta":{"source":"nflverse (CC-BY): FTN charting is_qb_out_of_pocket/is_play_action + play_by_play; EPA/CPOE nflfastR",
      "seasons":YEARS,"date_min":min(dates),"date_max":max(dates),
      "pbp_pass_plays_reg":pbp_passes,"charted_pass_plays":len(rows),
      "join_coverage":round(len(rows)/pbp_passes,4),
      "out_share":round(statistics.mean(r["out"] for r in rows),4),
      "team_out_share_persistence_r":corr(pairs),"persistence_pairs":len(pairs),
      "limit_label":"Proxy declarado: FTN no trae is_bootleg; bootleg ≈ play-action + fuera de bolsa, y fuera sin PA mezcla scramble con presión. Salir de la bolsa suele ser reacción a la presión (selección), no diseño observado. Charting humano FTN; 2026 en curso; residuo por down/distancia/zona sin rival ni marcador.",
      "method":"Pases REG chartados 2022-2026; grupos dentro/fuera x play-action; EPA/residuo contexto/éxito/sack/INT/TD/air yards/CPOE; down, temporada, equipo-temporada 150+, QB-temporada 40+ fuera."},
      "groups":groups,"by_down":by_down,"by_year":by_year,"teams":teams,"qbs":qbs[:30]}
    dest=REPO/"docs/data/nfl_out_of_pocket.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),pbp_passes,min(dates),max(dates)); print(groups); print(by_down); print(by_year)
    print(teams[:5],teams[-3:]); print(qbs[:8]); print(corr(pairs),len(pairs)); print("->",dest)
if __name__=="__main__": main()
