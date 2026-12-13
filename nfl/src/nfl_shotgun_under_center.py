#!/usr/bin/env python3
"""
Shotgun contra bajo centro en TODAS las jugadas: EPA y selección — NFL 2021-2026.
Datos: nflverse play-by-play (CC-BY 4.0); EPA de nflfastR.
Verificación: shotgun (0/1) verificado en caché 2021-2026 junto a play_type
pass/run, down/ydstogo, yardline_100, score_differential, qtr, posteam.
Play-action por formación ya es la pieza 30 (solo pases chartados FTN): esta
mide la formación en pase+carrera y su selección por contexto.
Método: REG, jugadas pass/run con EPA y shotgun definido. EPA/jugada, éxito,
pass rate, yardas, TD/INT/sack por pase, cuota shotgun. Cortes: formación,
formación x tipo, down, distancia (1-3/4-6/7-10/11+), down x distancia en
3er down, zona (propia/medio/roja), guion (marcador), cuarto, temporada y
equipo (cuota shotgun y EPA por formación, mín. 500 por rama). Ajuste simple:
EPA residual contra la media de su celda down x distancia x zona.
Límites: SELECCIÓN declarada — shotgun se elige en pase y desventaja; bajo
centro en corto yardaje y ventaja. El residual ajusta down/distancia/zona,
no personal, rival ni QB. Sin personnel en pbp abierto. 2026 en curso.
Uso: python3 nfl/src/nfl_shotgun_under_center.py
Salida: docs/data/nfl_shotgun_under_center.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    passes=[r for r in sel if r["play_type"]=="pass"]
    return {"n":n,"shotgun_pct":round(fmean(r["shotgun"] for r in sel),4),
      "epa_per_play":round(fmean(r["epa"] for r in sel),4),
      "epa_adj":round(fmean(r["epa_adj"] for r in sel),4),
      "success_pct":round(fmean(r["success"] for r in sel),4),
      "pass_rate":round(len(passes)/n,4),
      "yards_mean":round(fmean(r["yards"] for r in sel),2),
      "td_pct":round(fmean(r["td"] for r in sel),4),
      "int_pct_pass":round(fmean(r["interception"] for r in passes),4) if passes else None,
      "sack_pct_pass":round(fmean(r["sack"] for r in passes),4) if passes else None,
      "ydstogo_mean":round(fmean(r["ydstogo"] for r in sel),1)}
def dist_band(d):
    return "1–3" if d<=3 else "4–6" if d<=6 else "7–10" if d<=10 else "11+"
def zone(y):
    return "Roja (≤20)" if y<=20 else "Medio campo (21–60)" if y<=60 else "Propia (61+)"
def main():
    rows=[]; dates=[]
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            rd=csv.reader(f); hdr=next(rd); ix={c:i for i,c in enumerate(hdr)}
            for row in rd:
                if row[ix["season_type"]]!="REG": continue
                if row[ix["play_type"]] not in ("pass","run"): continue
                epa=fnum(row[ix["epa"]]); shotgun=row[ix["shotgun"]]
                if epa is None or shotgun not in ("0","1","0.0","1.0"): continue
                if not row[ix["posteam"]]: continue
                dates.append(row[ix["game_date"]])
                rows.append({"year":year,"team":row[ix["posteam"]],
                  "shotgun":1 if shotgun in ("1","1.0") else 0,
                  "play_type":row[ix["play_type"]],"epa":epa,
                  "success":1 if row[ix["success"]] in ("1","1.0") else 0,
                  "yards":fnum(row[ix["yards_gained"]]) or 0.0,
                  "td":1 if row[ix["touchdown"]] in ("1","1.0") else 0,
                  "interception":1 if row[ix["interception"]] in ("1","1.0") else 0,
                  "sack":1 if row[ix["sack"]] in ("1","1.0") else 0,
                  "down":int(float(row[ix["down"]])) if row[ix["down"]] else None,
                  "ydstogo":fnum(row[ix["ydstogo"]]) or 0.0,
                  "yardline":fnum(row[ix["yardline_100"]]) or 50.0,
                  "score_diff":fnum(row[ix["score_differential"]]) or 0.0,
                  "qtr":int(float(row[ix["qtr"]])) if row[ix["qtr"]] else None})
    # ajuste: residual vs media de celda down x distancia x zona
    cells=defaultdict(list)
    for r in rows:
        r["cell"]=(r["down"],dist_band(r["ydstogo"]),zone(r["yardline"]))
        cells[r["cell"]].append(r["epa"])
    cell_mean={k:fmean(v) for k,v in cells.items()}
    for r in rows: r["epa_adj"]=r["epa"]-cell_mean[r["cell"]]
    form=lambda r:"Shotgun" if r["shotgun"] else "Bajo centro"
    by_formation=[{"group":g,**agg([r for r in rows if form(r)==g])}
                  for g in ("Shotgun","Bajo centro")]
    by_type=[{"group":f"{g} · {'Pase' if t=='pass' else 'Carrera'}",
              **agg([r for r in rows if form(r)==g and r["play_type"]==t])}
             for g in ("Shotgun","Bajo centro") for t in ("pass","run")]
    by_down=[{"group":f"{d}º down · {g}",
              **agg([r for r in rows if r["down"]==d and form(r)==g])}
             for d in (1,2,3,4) for g in ("Shotgun","Bajo centro")
             if any(r["down"]==d and form(r)==g for r in rows)]
    by_dist=[{"group":f"Distancia {b} · {g}",
              **agg([r for r in rows if dist_band(r["ydstogo"])==b and form(r)==g])}
             for b in ("1–3","4–6","7–10","11+") for g in ("Shotgun","Bajo centro")]
    by_zone=[{"group":f"{z} · {g}",**agg([r for r in rows if zone(r["yardline"])==z and form(r)==g])}
             for z in ("Propia (61+)","Medio campo (21–60)","Roja (≤20)")
             for g in ("Shotgun","Bajo centro")]
    def script(r):
        return "Perdiendo por 9+" if r["score_diff"]<=-9 else \
               "Ganando por 9+" if r["score_diff"]>=9 else "Parejo (±8)"
    by_script=[{"group":f"{s} · {g}",**agg([r for r in rows if script(r)==s and form(r)==g])}
               for s in ("Perdiendo por 9+","Parejo (±8)","Ganando por 9+")
               for g in ("Shotgun","Bajo centro")]
    by_year=[{"group":str(y),**agg([r for r in rows if r["year"]==y])}
             for y in range(2021,2027)]
    team_map=defaultdict(list)
    for r in rows: team_map[r["team"]].append(r)
    teams=[]
    for t,sel in team_map.items():
        sg=[r for r in sel if r["shotgun"]]; uc=[r for r in sel if not r["shotgun"]]
        if len(sg)>=500 and len(uc)>=500:
            teams.append({"team":t,**agg(sel),
              "epa_shotgun":agg(sg)["epa_per_play"],"epa_under":agg(uc)["epa_per_play"],
              "epa_adj_shotgun":agg(sg)["epa_adj"],"epa_adj_under":agg(uc)["epa_adj"],
              "n_shotgun":len(sg),"n_under":len(uc)})
    teams.sort(key=lambda r:-r["shotgun_pct"])
    out={"meta":{"source":"nflverse play-by-play (CC-BY 4.0); EPA nflfastR",
      "seasons":[2021,2026],"date_min":min(dates),"date_max":max(dates),
      "plays":len(rows),"overall":agg(rows),
      "limit_label":"Selección declarada: shotgun se elige para pasar y remontar; bajo centro para corto yardaje y proteger ventaja. EPA crudo mezcla contexto; el ajustado resta la media de la celda down x distancia x zona, sin personal/rival/QB. Play-action por formación ya es la pieza 30 (solo pases FTN). 2026 en curso en la caché.",
      "method":"REG pass/run con EPA y shotgun definido 2021-2026: EPA/éxito/pass rate por formación, tipo, down, distancia, zona, guion y temporada; residual vs celda down x distancia x zona; equipos mín. 500 por rama."},
      "by_formation":by_formation,"by_type":by_type,"by_down":by_down,
      "by_dist":by_dist,"by_zone":by_zone,"by_script":by_script,
      "by_year":by_year,"teams":teams}
    dest=REPO/"docs/data/nfl_shotgun_under_center.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),min(dates),max(dates),agg(rows)); print(by_formation)
    print(by_type); print(by_down); print(by_dist); print(by_script); print(by_year)
    print(teams[:5]); print(teams[-3:]); print("->",dest)
if __name__=="__main__": main()
