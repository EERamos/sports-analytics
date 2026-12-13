#!/usr/bin/env python3
"""
Carga de la línea ofensiva (proxy) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play + players, REG.
Verificación de campos: pbp 372 columnas. penalty_player_id + position_group
OL en players identifica castigos de linieros; sack_player_id/half_sack_* son
el DEFENSOR que captura, no hay sacks_allowed ni id del bloqueador vencido, y
ninguna columna de snap counts. Por tanto la carga individual de la línea NO
es observable: proxy declarado a nivel equipo-partido = jugadas de scrimmage
(dropbacks + acarreos, sin kneel/spike) como snaps aproximados de la unidad,
sacks permitidos del equipo (sack=1 con posteam) y castigos OL acreditados.
Distinto de línea/sacks (22, tasa de temporada ajustada) y de cargas RB/WR/
QB/TE/defensa/rusher/secundaria (jugador). Método: bandas de carga, sacks y
castigos OL previos -> partido siguiente del equipo misma temporada (sack rate,
castigos OL, EPA/jugada vs media de temporada); acumulado 3; descanso x carga;
líderes individuales de castigos OL (holding/false start).
Límites: proxy de unidad (QB/esquema/rival mezclados); sin snaps ni lesiones;
2026 en curso; asociación.
Uso: python3 nfl/src/nfl_oline_workload_penalties_sacks_proxy.py
Salida: docs/data/nfl_oline_workload.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    if not sel: return {"n":0}
    return {"n":len(sel),
      "next_sack_rate":round(statistics.mean(r["next_sack_rate"] for r in sel),4),
      "next_ol_penalties":round(statistics.mean(r["next_ol_pen"] for r in sel),2),
      "next_plays":round(statistics.mean(r["next_plays"] for r in sel),1),
      "next_epa_play":round(statistics.mean(r["next_epa"] for r in sel),3),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"plays":0,"dropbacks":0,"sacks":0,"ol_pen":0,
                              "epa":0.0,"date":None})
    field_counts=Counter(); pbp_columns=None; sack_like=[]; snap_like=[]
    ol_pen_types=Counter(); ol_pen_players=Counter(); ol_pen_player_types=defaultdict(Counter)
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None:
                pbp_columns=len(reader.fieldnames)
                sack_like=[c for c in reader.fieldnames if "sack" in c]
                snap_like=[c for c in reader.fieldnames if "snap" in c]
            for r in reader:
                if r["season_type"]!="REG" or not r["posteam"]: continue
                g=games[(year,r["posteam"],r["game_id"])]
                g["date"]=r["game_date"]
                if r["qb_kneel"]=="1" or r["qb_spike"]=="1": continue
                dropback=r["qb_dropback"]=="1"; rush=r["rush_attempt"]=="1"
                if dropback or rush:
                    g["plays"]+=1; g["epa"]+=fnum(r["epa"]) or 0.0
                    if dropback:
                        g["dropbacks"]+=1
                        if r["sack"]=="1": g["sacks"]+=1; field_counts["sack_team"]+=1
                pid=r.get("penalty_player_id") or ""
                if pid and pos.get(pid)=="OL" and r.get("penalty_team")==r["posteam"]:
                    g["ol_pen"]+=1; field_counts["ol_penalty_credited"]+=1
                    ol_pen_types[r["penalty_type"]]+=1
                    ol_pen_players[pid]+=1
                    ol_pen_player_types[pid][r["penalty_type"]]+=1
    by_team=defaultdict(list)
    for (year,team,gid),g in games.items():
        if g["plays"]<20 or not g["date"] or g["dropbacks"]==0: continue
        by_team[(year,team)].append({"date":date.fromisoformat(g["date"]),
          "plays":g["plays"],"dropbacks":g["dropbacks"],"sacks":g["sacks"],
          "sack_rate":g["sacks"]/g["dropbacks"],"ol_pen":g["ol_pen"],
          "epa_play":g["epa"]/g["plays"]})
    pairs=[]
    for (year,team),sel in by_team.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_play"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            pairs.append({"year":year,"team":team,"prev_plays":cur["plays"],
              "prev_sacks":cur["sacks"],"prev_ol_pen":cur["ol_pen"],
              "cum3_plays":sum(x["plays"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_sack_rate":nxt["sack_rate"],"next_ol_pen":nxt["ol_pen"],
              "next_plays":nxt["plays"],"next_epa":nxt["epa_play"],
              "diff":nxt["epa_play"]-season_mean})
    def banded(key,specs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in pairs if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_plays=banded("prev_plays",[("Carga <55 jugadas",0,55),("55–64",55,65),
                                  ("65–74",65,75),("75+ jugadas",75,10**9)])
    by_sacks=banded("prev_sacks",[("0 sacks permitidos",0,1),("1–2",1,3),
                                  ("3–4",3,5),("5+ sacks permitidos",5,10**9)])
    by_pen=banded("prev_ol_pen",[("0 castigos OL",0,1),("1",1,2),
                                 ("2",2,3),("3+ castigos OL",3,10**9)])
    cum=banded("cum3_plays",[("Acumulado 3 partidos <180",0,180),("180–199",180,200),
                             ("200–219",200,220),("220+ en 3 partidos",220,10**9)])
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 70+",[r for r in pairs if r["rest"]<=5 and r["prev_plays"]>=70]),
        ("Descanso corto (≤5 d) tras <70",[r for r in pairs if r["rest"]<=5 and r["prev_plays"]<70]),
        ("Descanso normal (6–9 d) tras 70+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_plays"]>=70]),
        ("Descanso largo (10+ d) tras 70+",[r for r in pairs if r["rest"]>=10 and r["prev_plays"]>=70])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    leaders=[{"name":names.get(pid,pid),"ol_penalties":n,
              "holding":ol_pen_player_types[pid].get("Offensive Holding",0),
              "false_start":ol_pen_player_types[pid].get("False Start",0)}
             for pid,n in ol_pen_players.most_common(15)]
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pairs":len(pairs),
      "pbp_columns":pbp_columns,"sack_like_columns":sack_like,
      "snap_like_columns":snap_like,"field_counts_reg":dict(field_counts),
      "ol_penalty_types":dict(ol_pen_types.most_common(8)),
      "limit_label":"Carga individual OL NO observable: pbp (372 cols) sin snap counts ni sacks_allowed/bloqueador (sack_player_id es el defensor). Proxy equipo-partido: jugadas dropback+acarreo sin kneel/spike, sacks del equipo y castigos OL acreditados (penalty_player_id con position_group OL). Siguiente partido del equipo misma temporada. QB/esquema/rival mezclados; 2026 en curso.",
      "method":"Bandas de carga/sacks/castigos OL previos, acumulado 3, descanso x carga; siguiente sack rate, castigos OL y EPA/jugada vs media de temporada."},
      "by_prev_plays":by_plays,"by_prev_sacks":by_sacks,"by_prev_ol_penalties":by_pen,
      "by_cum3":cum,"rest_x_load":rest_x,"leaders":leaders}
    dest=REPO/"docs/data/nfl_oline_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"cols",pbp_columns,sack_like,snap_like,dict(field_counts))
    print(ol_pen_types.most_common(8))
    for k in ("by_prev_plays","by_prev_sacks","by_prev_ol_penalties","by_cum3","rest_x_load","leaders"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
