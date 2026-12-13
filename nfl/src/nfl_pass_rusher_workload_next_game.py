#!/usr/bin/env python3
"""
Carga del pass rusher (sacks + QB hits, proxy) y partido siguiente — NFL.
Datos: nflverse (CC-BY 4.0) play_by_play + players, REG 2021-2026.
Verificación/pivote: carga defensiva (174) fue créditos de TACKLE; blitz
(74/150) fue equipo. Aquí créditos de presión individual: sack_player (1.0),
half_sack_1/2 (0.5) y qb_hit_1/2 (1 hit; un sack también puede traer hit,
se cuentan ambos créditos tal como vienen, declarado). Sin snap counts
(372 columnas, verificado en 174): proxy de carga visible, sin denominador.
Método: rusher DL/LB/DB con 1+ crédito presión; siguiente partido ACREDITADO
con presión misma temporada (supervivencia declarada); bandas previas,
acumulado 3, descanso x carga, grupo, EPA/crédito vs media de temporada.
Límites: selección (presión = rival que pasa/guion); sin snaps, lesiones ni
cobertura/separación; 2026 en curso; proxy.
Uso: python3 nfl/src/nfl_pass_rusher_workload_next_game.py
Salida: docs/data/nfl_pass_rusher_workload.json · Solo biblioteca estándar.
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
      "next_pressure":round(statistics.mean(r["next_pressure"] for r in sel),2),
      "next_sacks":round(statistics.mean(r["next_sacks"] for r in sel),2),
      "next_hits":round(statistics.mean(r["next_hits"] for r in sel),2),
      "next_epa_per_credit":round(statistics.mean(r["next_epa_credit"] for r in sel),3),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "share_next_3plus":round(statistics.mean(r["next_pressure"]>=3 for r in sel),4),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def band(p): return "1 crédito" if p<2 else "2" if p<3 else "3" if p<4 else "4+ créditos"
BANDS=["1 crédito","2","3","4+ créditos"]
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"sacks":0.0,"hits":0,"epa":0.0,"credits":0,"date":None,"team":None})
    field_counts=Counter(); pbp_columns=None; snap_like=[]
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None:
                pbp_columns=len(reader.fieldnames)
                snap_like=[c for c in reader.fieldnames if "snap" in c]
            for r in reader:
                if r["season_type"]!="REG": continue
                credits=[]  # (pid, sacks, hits)
                if r.get("sack_player_id"):
                    field_counts["sack_player_id"]+=1; credits.append((r["sack_player_id"],1.0,0))
                for fld in ("half_sack_1_player_id","half_sack_2_player_id"):
                    if r.get(fld): field_counts[fld]+=1; credits.append((r[fld],0.5,0))
                for fld in ("qb_hit_1_player_id","qb_hit_2_player_id"):
                    if r.get(fld): field_counts[fld]+=1; credits.append((r[fld],0,1))
                if not credits: continue
                epa=fnum(r["epa"]) or 0.0
                seen=set()
                for pid,sacks,hits in credits:
                    if pos.get(pid) not in ("DL","LB","DB"): continue
                    g=games[(year,pid,r["game_id"])]
                    g["sacks"]+=sacks; g["hits"]+=hits
                    if pid not in seen:  # EPA una vez por jugada-jugador
                        g["epa"]+=epa; g["credits"]+=1; seen.add(pid)
                    g["date"]=r["game_date"]; g["team"]=r["defteam"]
    by_player=defaultdict(list)
    for (year,pid,gid),g in games.items():
        pressure=g["sacks"]+g["hits"]
        if pressure<=0 or not g["date"]: continue
        by_player[(year,pid)].append({"date":date.fromisoformat(g["date"]),
          "pressure":pressure,"sacks":g["sacks"],"hits":g["hits"],
          "epa_credit":g["epa"]/g["credits"],"group":pos.get(pid,"?"),"team":g["team"]})
    pairs=[]
    for (year,pid),sel in by_player.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_credit"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            pairs.append({"year":year,"player":names.get(pid,pid),"group":cur["group"],
              "prev_pressure":cur["pressure"],"band":band(cur["pressure"]),
              "cum3":sum(x["pressure"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_pressure":nxt["pressure"],"next_sacks":nxt["sacks"],
              "next_hits":nxt["hits"],"next_epa_credit":nxt["epa_credit"],
              "diff":nxt["epa_credit"]-season_mean})
    def groups(key,order):
        mp=defaultdict(list)
        for r in pairs: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if mp.get(k)]
    cum=[]
    for label,lo,hi in (("Acumulado 3 partidos <4",0,4),("4–6",4,7),
                        ("7–9",7,10),("10+ en 3 partidos",10,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 3+",[r for r in pairs if r["rest"]<=5 and r["prev_pressure"]>=3]),
        ("Descanso corto (≤5 d) tras <3",[r for r in pairs if r["rest"]<=5 and r["prev_pressure"]<3]),
        ("Descanso normal (6–9 d) tras 3+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_pressure"]>=3]),
        ("Descanso largo (10+ d) tras 3+",[r for r in pairs if r["rest"]>=10 and r["prev_pressure"]>=3])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    pg=defaultdict(list)
    for r in pairs:
        if r["prev_pressure"]>=3: pg[r["player"]].append(r)
    players=[{"name":name,"group":sel[0]["group"],"games_after_3plus":len(sel),**agg(sel)}
             for name,sel in pg.items() if len(sel)>=8]
    players.sort(key=lambda r:-r["next_pressure"])
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pairs":len(pairs),
      "pbp_columns":pbp_columns,"snap_like_columns":snap_like,
      "field_counts_reg":dict(field_counts),
      "limit_label":"Sin snap counts (372 columnas pbp): proxy = créditos de presión (sack 1.0, half-sack 0.5, QB hit 1; sack+hit en la misma jugada cuentan ambos). Siguiente partido ACREDITADO con presión misma temporada (supervivencia declarada). Sin lesiones ni cobertura/separación. 2026 en curso.",
      "method":"Bandas de presión previa, acumulado 3, descanso x carga, grupo DL/LB/DB, EPA/crédito contra media de temporada."},
      "by_prev_pressure":groups("band",BANDS),"by_cum3":cum,
      "by_group":groups("group",["DL","LB","DB"]),"rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_pass_rusher_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"cols",pbp_columns,snap_like,dict(field_counts))
    for k in ("by_prev_pressure","by_cum3","by_group","rest_x_load","players"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
