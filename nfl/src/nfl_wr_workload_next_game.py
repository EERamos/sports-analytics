#!/usr/bin/env python3
"""
Carga del WR (targets) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0): play_by_play + players.
Verificación/pivote: carga RB (158) fue touches de corredor; targets WR
(20) fue cuota de targets. Esta pregunta si un partido de 14+ targets
se paga en el siguiente: targets, EPA/target, recepción y yardas.
game_date completo en REG 2021-2026 (verificado en 158): descanso
observable. Sin lesiones/snap counts ni cobertura en la caché: EPA/
target es proxy; quien no juega el siguiente no aparece (supervivencia).
Método: WR por position_group. Por WR-partido REG: targets, recepciones,
EPA de targets, yardas de recepción. Siguiente partido misma temporada
con 3+ targets: targets, EPA/target, diferencia contra media de
temporada (EPA/target), catch% y yardas/target. Bandas de targets
previos, acumulado 3 partidos, descanso corto x carga alta (11+), y
jugadores con 10+ partidos tras 11+ targets.
Límites: selección (14+ targets = WR1 en guion de remontada o duelo
favorable); rival/cobertura del siguiente no controlados; 2026 en curso.
Uso: python3 nfl/src/nfl_wr_workload_next_game.py
Salida: docs/data/nfl_wr_workload.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import defaultdict
from datetime import date
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,
      "next_targets":round(statistics.mean(r["next_targets"] for r in sel),1),
      "next_epa_per_target":round(statistics.mean(r["next_epa_tgt"] for r in sel),3),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "next_catch_pct":round(statistics.mean(r["next_catch"] for r in sel),4),
      "next_yards_per_target":round(statistics.mean(r["next_ypt"] for r in sel),2),
      "share_next_8plus":round(statistics.mean(r["next_targets"]>=8 for r in sel),4),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def band(t):
    return "0–4 targets" if t<5 else "5–7" if t<8 else "8–10" if t<11 else "11–13" if t<14 else "14+ targets"
BANDS=["0–4 targets","5–7","8–10","11–13","14+ targets"]
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"targets":0,"receptions":0,"epa":0.0,"yards":0.0,
                              "date":None,"team":None})
    date_check={}
    for year in range(2021,2027):
        reg=miss=0; dates=set()
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG": continue
                reg+=1; miss+= not r["game_date"]; dates.add(r["game_date"])
                if r["pass_attempt"]!="1" or pos.get(r["receiver_player_id"])!="WR": continue
                epa=fnum(r["epa"])
                if epa is None: continue
                g=games[(year,r["receiver_player_id"],r["game_id"])]
                g["targets"]+=1; g["epa"]+=epa; g["date"]=r["game_date"]; g["team"]=r["posteam"]
                if r["complete_pass"]=="1":
                    g["receptions"]+=1; g["yards"]+=fnum(r["yards_gained"]) or 0.0
        date_check[str(year)]={"reg_plays":reg,"missing_game_date":miss,
          "distinct_dates":len(dates),"min":min(dates),"max":max(dates)}
    by_player=defaultdict(list)
    for (year,pid,gid),g in games.items():
        if g["targets"]<=0 or not g["date"]: continue
        by_player[(year,pid)].append({"date":date.fromisoformat(g["date"]),
          "targets":g["targets"],"epa_tgt":g["epa"]/g["targets"],
          "catch":g["receptions"]/g["targets"],"ypt":g["yards"]/g["targets"],
          "team":g["team"]})
    pairs=[]
    for (year,pid),sel in by_player.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_tgt"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            if nxt["targets"]<3: continue
            pairs.append({"year":year,"player":names.get(pid,pid),
              "prev_targets":cur["targets"],"band":band(cur["targets"]),
              "cum3":sum(x["targets"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_targets":nxt["targets"],"next_epa_tgt":nxt["epa_tgt"],
              "next_catch":nxt["catch"],"next_ypt":nxt["ypt"],
              "diff":nxt["epa_tgt"]-season_mean})
    def groups(key,order):
        mp=defaultdict(list)
        for r in pairs: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if mp.get(k)]
    cum=[]
    for label,lo,hi in (("Acumulado 3 partidos <15",0,15),("15–23",15,24),
                        ("24–32",24,33),("33+ en 3 partidos",33,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 11+",[r for r in pairs if r["rest"]<=5 and r["prev_targets"]>=11]),
        ("Descanso corto (≤5 d) tras <11",[r for r in pairs if r["rest"]<=5 and r["prev_targets"]<11]),
        ("Descanso normal (6–9 d) tras 11+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_targets"]>=11]),
        ("Descanso largo (10+ d) tras 11+",[r for r in pairs if r["rest"]>=10 and r["prev_targets"]>=11])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    pg=defaultdict(list)
    for r in pairs:
        if r["prev_targets"]>=11: pg[r["player"]].append(r)
    players=[]
    for name,sel in pg.items():
        if len(sel)<10: continue
        players.append({"name":name,"games_after_11plus":len(sel),**agg(sel)})
    players.sort(key=lambda r:-r["diff_vs_season"])
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).",
      "pairs":len(pairs),"date_check":date_check,
      "limit_label":"WR por position_group; siguiente partido misma temporada con 3+ targets (supervivencia declarada). Sin lesiones, snap counts ni cobertura en la caché: EPA/target es proxy. Selección: 14+ targets suele ser WR1 en guion favorable. 2026 en curso.",
      "method":"Bandas de targets previos, acumulado 3 partidos, descanso x carga, diferencia de EPA/target contra media de temporada."},
      "by_prev_targets":groups("band",BANDS),"by_cum3":cum,
      "rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_wr_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs))
    for k in ("by_prev_targets","by_cum3","rest_x_load"): print(k,out[k])
    print(players[:5],players[-3:]); print("->",dest)
if __name__=="__main__": main()
