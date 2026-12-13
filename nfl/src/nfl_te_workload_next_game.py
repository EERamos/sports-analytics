#!/usr/bin/env python3
"""
Carga del TE (targets) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0): play_by_play + players.
Verificación/pivote: carga RB (158) touches, WR (162) targets, QB
(166) dropbacks; targets zona roja (110) fue cuota TE/WR, no carga.
Esta pregunta si un partido de 10+ targets del TE se paga en el
siguiente: targets, EPA/target, recepción y yardas. Límite propio del
TE: su carga de bloqueo NO se observa (sin snap counts en la caché),
así que targets es solo la mitad visible del trabajo.
Método: TE por position_group, TE-partido REG; siguiente partido misma
temporada con 2+ targets (supervivencia declarada); bandas de targets
previos, acumulado 3 partidos, descanso x carga alta (8+), diferencia
de EPA/target contra media de temporada, TEs con 6+ partidos tras 8+.
Límites: selección (10+ targets = duelo favorable o guion); rival y
cobertura del siguiente no controlados; 2026 en curso; proxy.
Uso: python3 nfl/src/nfl_te_workload_next_game.py
Salida: docs/data/nfl_te_workload.json · Solo biblioteca estándar.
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
    return "0–3 targets" if t<4 else "4–6" if t<7 else "7–9" if t<10 else "10+ targets"
BANDS=["0–3 targets","4–6","7–9","10+ targets"]
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"targets":0,"receptions":0,"epa":0.0,"yards":0.0,
                              "date":None,"team":None})
    te_targets=0
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["pass_attempt"]!="1": continue
                if pos.get(r["receiver_player_id"])!="TE": continue
                epa=fnum(r["epa"])
                if epa is None: continue
                te_targets+=1
                g=games[(year,r["receiver_player_id"],r["game_id"])]
                g["targets"]+=1; g["epa"]+=epa; g["date"]=r["game_date"]; g["team"]=r["posteam"]
                if r["complete_pass"]=="1":
                    g["receptions"]+=1; g["yards"]+=fnum(r["yards_gained"]) or 0.0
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
            if nxt["targets"]<2: continue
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
    for label,lo,hi in (("Acumulado 3 partidos <12",0,12),("12–19",12,20),
                        ("20–26",20,27),("27+ en 3 partidos",27,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 8+",[r for r in pairs if r["rest"]<=5 and r["prev_targets"]>=8]),
        ("Descanso corto (≤5 d) tras <8",[r for r in pairs if r["rest"]<=5 and r["prev_targets"]<8]),
        ("Descanso normal (6–9 d) tras 8+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_targets"]>=8]),
        ("Descanso largo (10+ d) tras 8+",[r for r in pairs if r["rest"]>=10 and r["prev_targets"]>=8])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    pg=defaultdict(list)
    for r in pairs:
        if r["prev_targets"]>=8: pg[r["player"]].append(r)
    players=[{"name":name,"games_after_8plus":len(sel),**agg(sel)}
             for name,sel in pg.items() if len(sel)>=6]
    players.sort(key=lambda r:-r["diff_vs_season"])
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pairs":len(pairs),
      "te_targets_reg":te_targets,
      "limit_label":"TE por position_group; target = pass_attempt con receiver TE. La carga de bloqueo del TE no se observa (sin snap counts): targets es la mitad visible. Siguiente partido misma temporada con 2+ targets (supervivencia declarada). Sin lesiones: EPA/target es proxy. 2026 en curso.",
      "method":"Bandas de targets previos, acumulado 3 partidos, descanso x carga, diferencia de EPA/target contra media de temporada."},
      "by_prev_targets":groups("band",BANDS),"by_cum3":cum,
      "rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_te_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"te_targets",te_targets)
    for k in ("by_prev_targets","by_cum3","rest_x_load"): print(k,out[k])
    print(players); print("->",dest)
if __name__=="__main__": main()
