#!/usr/bin/env python3
"""
Carga del QB (dropbacks) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0): play_by_play + players.
Verificación/pivote: carga RB (158) fue touches y carga WR (162)
targets; edad QB (13) y presión QB (54) no miraron volumen. Esta
pregunta si un partido de 45+ dropbacks se paga en el siguiente:
dropbacks, EPA/dropback, sacks y scrambles. Dropback = qb_dropback
(pase, sack o scramble; el scramble trae rusher_player_id, el resto
passer_player_id — verificado: 116,291 dropbacks REG, 5,696 scrambles).
Solo position_group QB. game_date completo (verificado en 158):
descanso observable. Sin lesiones/snap counts: EPA/dropback es proxy;
quien no juega el siguiente con 15+ dropbacks no aparece
(supervivencia declarada).
Método: QB-partido REG, siguiente partido misma temporada con 15+
dropbacks; bandas de dropbacks previos, acumulado 3 partidos, descanso
x carga alta (40+), diferencia de EPA/dropback contra media de
temporada, QBs con 8+ partidos tras 40+.
Límites: selección (45+ dropbacks = guion de remontada o tiroteo);
rival del siguiente no controlado; 2026 en curso.
Uso: python3 nfl/src/nfl_qb_workload_next_game.py
Salida: docs/data/nfl_qb_workload.json · Solo biblioteca estándar.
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
      "next_dropbacks":round(statistics.mean(r["next_db"] for r in sel),1),
      "next_epa_per_db":round(statistics.mean(r["next_epa_db"] for r in sel),3),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "next_sack_pct":round(statistics.mean(r["next_sack"] for r in sel),4),
      "next_scramble_pct":round(statistics.mean(r["next_scr"] for r in sel),4),
      "share_next_40plus":round(statistics.mean(r["next_db"]>=40 for r in sel),4),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def band(t):
    return "<25 dropbacks" if t<25 else "25–34" if t<35 else "35–44" if t<45 else "45+ dropbacks"
BANDS=["<25 dropbacks","25–34","35–44","45+ dropbacks"]
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"db":0,"epa":0.0,"sacks":0,"scr":0,"date":None,"team":None})
    dropbacks=scrambles=0
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["qb_dropback"]!="1": continue
                dropbacks+=1; scrambles+=r["qb_scramble"]=="1"
                pid=r["passer_player_id"] or r["rusher_player_id"]
                if pos.get(pid)!="QB": continue
                epa=fnum(r["epa"])
                if epa is None: continue
                g=games[(year,pid,r["game_id"])]
                g["db"]+=1; g["epa"]+=epa; g["date"]=r["game_date"]; g["team"]=r["posteam"]
                g["sacks"]+=r["sack"]=="1"; g["scr"]+=r["qb_scramble"]=="1"
    by_player=defaultdict(list)
    for (year,pid,gid),g in games.items():
        if g["db"]<=0 or not g["date"]: continue
        by_player[(year,pid)].append({"date":date.fromisoformat(g["date"]),
          "db":g["db"],"epa_db":g["epa"]/g["db"],"sack":g["sacks"]/g["db"],
          "scr":g["scr"]/g["db"],"team":g["team"]})
    pairs=[]
    for (year,pid),sel in by_player.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_db"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            if nxt["db"]<15: continue
            pairs.append({"year":year,"player":names.get(pid,pid),
              "prev_db":cur["db"],"band":band(cur["db"]),
              "cum3":sum(x["db"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_db":nxt["db"],"next_epa_db":nxt["epa_db"],
              "next_sack":nxt["sack"],"next_scr":nxt["scr"],
              "diff":nxt["epa_db"]-season_mean})
    def groups(key,order):
        mp=defaultdict(list)
        for r in pairs: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if mp.get(k)]
    cum=[]
    for label,lo,hi in (("Acumulado 3 partidos <85",0,85),("85–104",85,105),
                        ("105–124",105,125),("125+ en 3 partidos",125,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 40+",[r for r in pairs if r["rest"]<=5 and r["prev_db"]>=40]),
        ("Descanso corto (≤5 d) tras <40",[r for r in pairs if r["rest"]<=5 and r["prev_db"]<40]),
        ("Descanso normal (6–9 d) tras 40+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_db"]>=40]),
        ("Descanso largo (10+ d) tras 40+",[r for r in pairs if r["rest"]>=10 and r["prev_db"]>=40])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    pg=defaultdict(list)
    for r in pairs:
        if r["prev_db"]>=40: pg[r["player"]].append(r)
    players=[{"name":name,"games_after_40plus":len(sel),**agg(sel)}
             for name,sel in pg.items() if len(sel)>=8]
    players.sort(key=lambda r:-r["diff_vs_season"])
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pairs":len(pairs),
      "dropbacks_reg":dropbacks,"scrambles_reg":scrambles,
      "limit_label":"QB por position_group; dropback = pase+sack+scramble (qb_dropback). Siguiente partido misma temporada con 15+ dropbacks (supervivencia declarada). Sin lesiones ni snap counts: EPA/dropback es proxy. Selección: 45+ dropbacks suele ser guion de remontada. 2026 en curso.",
      "method":"Bandas de dropbacks previos, acumulado 3 partidos, descanso x carga, diferencia de EPA/dropback contra media de temporada."},
      "by_prev_dropbacks":groups("band",BANDS),"by_cum3":cum,
      "rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_qb_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"dropbacks",dropbacks,"scrambles",scrambles)
    for k in ("by_prev_dropbacks","by_cum3","rest_x_load"): print(k,out[k])
    print(players[:5],players[-3:]); print("->",dest)
if __name__=="__main__": main()
