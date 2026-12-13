#!/usr/bin/env python3
"""
Carga de equipos especiales (kicker/punter) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: pateadores (42) fue modelo logístico FG; despejes (50)
decisiones/posición. Aquí CARGA: intentos FG+XP+kickoff del kicker y despejes
del punter por partido -> siguiente partido del mismo jugador/temporada
(FG%, distancia media, XP%, touchback KO; distancia despeje, inside-20,
touchback). IDs kicker_player_id/punter_player_id sí están en pbp.
Límites: sin clima/viento completo ni lesiones; FG% crudo sin ajuste de
distancia (distancia media reportada al lado); 2026 en curso; asociación.
Uso: python3 nfl/src/nfl_special_teams_workload_next_game.py
Salida: docs/data/nfl_special_teams_workload.json · Solo biblioteca estándar.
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
def mean(sel,key):
    vals=[r[key] for r in sel if r[key] is not None]
    return round(statistics.mean(vals),4) if vals else None
def kagg(sel):
    if not sel: return {"n":0}
    return {"n":len(sel),"next_fg_pct":mean(sel,"next_fg_pct"),
      "next_fg_dist":round(statistics.mean(r["next_fg_dist"] for r in sel if r["next_fg_dist"] is not None),1) if any(r["next_fg_dist"] is not None for r in sel) else None,
      "next_fg_att":round(statistics.mean(r["next_fg_att"] for r in sel),2),
      "next_xp_pct":mean(sel,"next_xp_pct"),"next_ko_tb_pct":mean(sel,"next_ko_tb_pct"),
      "next_kicks":round(statistics.mean(r["next_kicks"] for r in sel),2),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def pagg(sel):
    if not sel: return {"n":0}
    return {"n":len(sel),"next_punt_dist":round(statistics.mean(r["next_punt_dist"] for r in sel if r["next_punt_dist"] is not None),1) if any(r["next_punt_dist"] is not None for r in sel) else None,
      "next_inside20_pct":mean(sel,"next_inside20_pct"),
      "next_tb_pct":mean(sel,"next_tb_pct"),
      "next_punts":round(statistics.mean(r["next_punts"] for r in sel),2),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def main():
    kickers=defaultdict(lambda:{"fg_att":0,"fg_made":0,"fg_dist":[],"xp_att":0,"xp_made":0,
                                "ko":0,"ko_tb":0,"date":None,"name":"?","team":"?"})
    punters=defaultdict(lambda:{"punts":0,"dist":[],"inside20":0,"tb":0,"blocked":0,
                                "date":None,"name":"?","team":"?"})
    counts=Counter(); pbp_columns=None
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None: pbp_columns=len(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG": continue
                if r["field_goal_attempt"]=="1" or r["extra_point_attempt"]=="1" or r["kickoff_attempt"]=="1":
                    pid=r["kicker_player_id"]
                    if not pid: counts["kick_sin_id"]+=1; continue
                    g=kickers[(year,pid,r["game_id"])]
                    g["date"]=r["game_date"]; g["name"]=r["kicker_player_name"]; g["team"]=r["posteam"]
                    if r["field_goal_attempt"]=="1":
                        g["fg_att"]+=1; counts["fg"]+=1
                        if r["field_goal_result"]=="made": g["fg_made"]+=1
                        d=fnum(r["kick_distance"])
                        if d: g["fg_dist"].append(d)
                    if r["extra_point_attempt"]=="1":
                        g["xp_att"]+=1; counts["xp"]+=1
                        if r["extra_point_result"]=="good": g["xp_made"]+=1
                    if r["kickoff_attempt"]=="1":
                        g["ko"]+=1; counts["ko"]+=1
                        if r["touchback"]=="1": g["ko_tb"]+=1
                if r["punt_attempt"]=="1":
                    pid=r["punter_player_id"]
                    if not pid: counts["punt_sin_id"]+=1; continue
                    g=punters[(year,pid,r["game_id"])]
                    g["date"]=r["game_date"]; g["name"]=r["punter_player_name"]; g["team"]=r["posteam"]
                    g["punts"]+=1; counts["punts"]+=1
                    d=fnum(r["kick_distance"])
                    if d: g["dist"].append(d)
                    if r["punt_inside_twenty"]=="1": g["inside20"]+=1
                    if r["touchback"]=="1": g["tb"]+=1
                    if r["punt_blocked"]=="1": g["blocked"]+=1
    def series(games):
        by=defaultdict(list)
        for (year,pid,gid),g in games.items():
            if g["date"]: by[(year,pid)].append(g)
        for sel in by.values(): sel.sort(key=lambda x:x["date"])
        return by
    kpairs=[]
    for (year,pid),sel in series(kickers).items():
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            kicks=cur["fg_att"]+cur["xp_att"]+cur["ko"]
            kpairs.append({"year":year,"name":cur["name"],"prev_kicks":kicks,
              "prev_fg_att":cur["fg_att"],
              "cum3_kicks":sum(x["fg_att"]+x["xp_att"]+x["ko"] for x in sel[max(0,i-2):i+1]),
              "rest":(date.fromisoformat(nxt["date"])-date.fromisoformat(cur["date"])).days,
              "next_fg_pct":nxt["fg_made"]/nxt["fg_att"] if nxt["fg_att"] else None,
              "next_fg_dist":statistics.mean(nxt["fg_dist"]) if nxt["fg_dist"] else None,
              "next_fg_att":nxt["fg_att"],
              "next_xp_pct":nxt["xp_made"]/nxt["xp_att"] if nxt["xp_att"] else None,
              "next_ko_tb_pct":nxt["ko_tb"]/nxt["ko"] if nxt["ko"] else None,
              "next_kicks":nxt["fg_att"]+nxt["xp_att"]+nxt["ko"]})
    ppairs=[]
    for (year,pid),sel in series(punters).items():
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            ppairs.append({"year":year,"name":cur["name"],"prev_punts":cur["punts"],
              "cum3_punts":sum(x["punts"] for x in sel[max(0,i-2):i+1]),
              "rest":(date.fromisoformat(nxt["date"])-date.fromisoformat(cur["date"])).days,
              "next_punt_dist":statistics.mean(nxt["dist"]) if nxt["dist"] else None,
              "next_inside20_pct":nxt["inside20"]/nxt["punts"] if nxt["punts"] else None,
              "next_tb_pct":nxt["tb"]/nxt["punts"] if nxt["punts"] else None,
              "next_punts":nxt["punts"]})
    def banded(pairs,key,specs,agg):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in pairs if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_kicks=banded(kpairs,"prev_kicks",[("Kicker <6 patadas",0,6),("6–8",6,9),
                    ("9–11",9,12),("12+ patadas",12,10**9)],kagg)
    by_fg=banded(kpairs,"prev_fg_att",[("0 FG previos",0,1),("1–2 FG",1,3),
                 ("3+ FG previos",3,10**9)],kagg)
    by_kcum=banded(kpairs,"cum3_kicks",[("Acum. 3 partidos <24",0,24),("24–29",24,30),
                   ("30+ en 3 partidos",30,10**9)],kagg)
    by_punts=banded(ppairs,"prev_punts",[("Punter <4 despejes",0,4),("4–5",4,6),
                    ("6–7",6,8),("8+ despejes",8,10**9)],pagg)
    by_pcum=banded(ppairs,"cum3_punts",[("Acum. 3 partidos <15",0,15),("15–19",15,20),
                   ("20+ en 3 partidos",20,10**9)],pagg)
    rest_x=[]
    for label,sel in (("Kicker descanso corto (≤5 d) tras 9+",[r for r in kpairs if r["rest"]<=5 and r["prev_kicks"]>=9]),
                      ("Kicker descanso normal (6–9 d) tras 9+",[r for r in kpairs if 6<=r["rest"]<=9 and r["prev_kicks"]>=9]),
                      ("Kicker descanso largo (10+ d) tras 9+",[r for r in kpairs if r["rest"]>=10 and r["prev_kicks"]>=9])):
        if sel: rest_x.append({"group":label,**kagg(sel)})
    def leaders(games,kind):
        tot=defaultdict(lambda:{"name":"?","games":0,"total":0,"made":0,"att":0,"dist":[]})
        for (year,pid,gid),g in games.items():
            t=tot[pid]; t["name"]=g["name"]; t["games"]+=1
            if kind=="k":
                t["total"]+=g["fg_att"]+g["xp_att"]+g["ko"]; t["made"]+=g["fg_made"]
                t["att"]+=g["fg_att"]; t["dist"]+=g["fg_dist"]
            else:
                t["total"]+=g["punts"]; t["made"]+=g["inside20"]; t["att"]+=g["punts"]
                t["dist"]+=g["dist"]
        out=[{"name":t["name"],"games":t["games"],"total":t["total"],
              "per_game":round(t["total"]/t["games"],2),
              "rate":round(t["made"]/t["att"],4) if t["att"] else None,
              "dist_mean":round(statistics.mean(t["dist"]),1) if t["dist"] else None}
             for t in tot.values() if t["games"]>=30]
        out.sort(key=lambda r:-r["per_game"]); return out[:15]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":pbp_columns,
      "kicker_pairs":len(kpairs),"punter_pairs":len(ppairs),"counts":dict(counts),
      "limit_label":"Carga de equipos especiales: FG+XP+kickoff del kicker y despejes del punter por partido -> siguiente partido del jugador misma temporada. Distinto de 42 (modelo FG) y 50 (decisiones de despeje). FG% crudo sin ajuste de distancia (media al lado); sin lesiones; 2026 en curso.",
      "method":"Bandas de carga previa y acumulado 3; siguiente FG%/XP%/touchback KO y distancia/inside-20/touchback de despeje; descanso x carga kicker."},
      "by_prev_kicks":by_kicks,"by_prev_fg":by_fg,"by_kicker_cum3":by_kcum,
      "by_prev_punts":by_punts,"by_punter_cum3":by_pcum,"rest_x_load":rest_x,
      "kicker_leaders":leaders(kickers,"k"),"punter_leaders":leaders(punters,"p")}
    dest=REPO/"docs/data/nfl_special_teams_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("kpairs",len(kpairs),"ppairs",len(ppairs),dict(counts))
    for k in ("by_prev_kicks","by_prev_fg","by_kicker_cum3","by_prev_punts","by_punter_cum3","rest_x_load","kicker_leaders","punter_leaders"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
