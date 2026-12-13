#!/usr/bin/env python3
"""
Carga del retornador (punt/kickoff) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: equipos especiales (190) fue kicker/punter; despejes (50)
decisiones. Aquí CARGA del retornador: retornos con punt_returner_player_id /
kickoff_returner_player_id por partido -> siguiente partido del mismo jugador
en la misma temporada en el que vuelve a retornar (yardas/retorno, retornos,
TD). Fair catches/touchbacks sin id de retornador NO cuentan como carga
(subconteo declarado); laterales excluidos del retorno principal y contados.
Límites: sin lesiones/snaps; selección (debe volver a retornar); 2026 en
curso; asociación.
Uso: python3 nfl/src/nfl_returner_workload_next_game.py
Salida: docs/data/nfl_returner_workload.json · Solo biblioteca estándar.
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
def agg(sel):
    if not sel: return {"n":0}
    return {"n":len(sel),"next_yards_per_return":round(statistics.mean(r["next_ypr"] for r in sel),2),
      "next_returns":round(statistics.mean(r["next_returns"] for r in sel),2),
      "next_td_pct":mean(sel,"next_td_pct"),"next_long_pct":mean(sel,"next_long_pct"),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def main():
    games=defaultdict(lambda:{"returns":0,"punt_returns":0,"ko_returns":0,"yards":0.0,
                               "td":0,"long":0,"date":None,"name":"?","team":"?"})
    counts=Counter(); pbp_columns=None
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None: pbp_columns=len(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG": continue
                for kind,idcol,namecol in (("punt","punt_returner_player_id","punt_returner_player_name"),
                                           ("ko","kickoff_returner_player_id","kickoff_returner_player_name")):
                    pid=r[idcol]
                    if not pid: continue
                    counts[f"{kind}_returns"]+=1
                    g=games[(year,pid,r["game_id"])]
                    g["date"]=r["game_date"]; g["name"]=r[namecol]; g["team"]=r["return_team"]
                    y=fnum(r["return_yards"]) or 0.0
                    g["returns"]+=1; g[f"{kind}_returns"]+=1; g["yards"]+=y
                    if r["return_touchdown"]=="1": g["td"]+=1
                    if y>=30: g["long"]+=1
                if r["lateral_punt_returner_player_id"] or r["lateral_kickoff_returner_player_id"]:
                    counts["laterales"]+=1
                if r["punt_fair_catch"]=="1": counts["punt_fair_catch"]+=1
                if r["kickoff_fair_catch"]=="1": counts["ko_fair_catch"]+=1
    by=defaultdict(list)
    for (year,pid,gid),g in games.items():
        if g["date"]: by[(year,pid)].append(g)
    pairs=[]
    for (year,pid),sel in by.items():
        sel.sort(key=lambda x:x["date"])
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            pairs.append({"year":year,"name":cur["name"],"prev_returns":cur["returns"],
              "prev_punt":cur["punt_returns"],"prev_ko":cur["ko_returns"],
              "prev_yards":cur["yards"],
              "cum3_returns":sum(x["returns"] for x in sel[max(0,i-2):i+1]),
              "rest":(date.fromisoformat(nxt["date"])-date.fromisoformat(cur["date"])).days,
              "next_ypr":nxt["yards"]/nxt["returns"],"next_returns":nxt["returns"],
              "next_td_pct":nxt["td"]/nxt["returns"],"next_long_pct":nxt["long"]/nxt["returns"]})
    def banded(key,specs,src=pairs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in src if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_returns=banded("prev_returns",[("1 retorno previo",1,2),("2 retornos",2,3),
                      ("3 retornos",3,4),("4+ retornos",4,10**9)])
    by_yards=banded("prev_yards",[("<20 yd previas",-10**9,20),("20–49 yd",20,50),
                    ("50–99 yd",50,100),("100+ yd previas",100,10**9)])
    by_cum=banded("cum3_returns",[("Acum. 3 partidos <5",0,5),("5–7",5,8),("8+ en 3 partidos",8,10**9)])
    by_type=[]
    for label,sel in (("Solo punt previo",[r for r in pairs if r["prev_punt"]>0 and r["prev_ko"]==0]),
                      ("Solo kickoff previo",[r for r in pairs if r["prev_ko"]>0 and r["prev_punt"]==0]),
                      ("Ambos tipos previos",[r for r in pairs if r["prev_punt"]>0 and r["prev_ko"]>0])):
        if sel: by_type.append({"group":label,**agg(sel)})
    by_type_load=[]
    for tlabel,cond in (("Solo punt",lambda r:r["prev_punt"]>0 and r["prev_ko"]==0),
                        ("Solo kickoff",lambda r:r["prev_ko"]>0 and r["prev_punt"]==0)):
        for label,lo,hi in (("1–2 previos",1,3),("3+ previos",3,10**9)):
            sel=[r for r in pairs if cond(r) and lo<=r["prev_returns"]<hi]
            if sel: by_type_load.append({"group":f"{tlabel} · {label}",**agg(sel)})
    rest_x=[]
    for label,sel in (("Descanso corto (≤5 d) tras 3+",[r for r in pairs if r["rest"]<=5 and r["prev_returns"]>=3]),
                      ("Descanso normal (6–9 d) tras 3+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_returns"]>=3]),
                      ("Descanso largo (10+ d) tras 3+",[r for r in pairs if r["rest"]>=10 and r["prev_returns"]>=3])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    tot=defaultdict(lambda:{"name":"?","games":0,"returns":0,"yards":0.0,"td":0})
    for (year,pid,gid),g in games.items():
        t=tot[pid]; t["name"]=g["name"]; t["games"]+=1; t["returns"]+=g["returns"]
        t["yards"]+=g["yards"]; t["td"]+=g["td"]
    leaders=[{"name":t["name"],"games":t["games"],"returns":t["returns"],
              "per_game":round(t["returns"]/t["games"],2),
              "yards_per_return":round(t["yards"]/t["returns"],2),
              "td":t["td"]} for t in tot.values() if t["returns"]>=30]
    leaders.sort(key=lambda r:-r["per_game"]); leaders=leaders[:15]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":pbp_columns,
      "pairs":len(pairs),"returner_games":len(games),"counts":dict(counts),
      "limit_label":"Carga del retornador: retornos punt+kickoff con id por partido -> siguiente partido del jugador misma temporada en que vuelve a retornar. Distinto de 190 (kicker/punter) y 50 (despejes). Fair catch/touchback sin id no cuentan (subconteo); sin lesiones/snaps; selección; 2026 en curso.",
      "method":"Bandas de retornos/yardas previas y acumulado 3; siguiente yardas/retorno, retornos, TD y retorno largo 30+; tipo previo y descanso x carga."},
      "by_prev_returns":by_returns,"by_prev_yards":by_yards,"by_cum3":by_cum,
      "by_type":by_type,"by_type_load":by_type_load,"rest_x_load":rest_x,"leaders":leaders}
    dest=REPO/"docs/data/nfl_returner_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"games",len(games),dict(counts))
    for k in ("by_prev_returns","by_prev_yards","by_cum3","by_type","by_type_load","rest_x_load","leaders"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
