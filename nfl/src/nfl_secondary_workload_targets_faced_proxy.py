#!/usr/bin/env python3
"""
Carga de la secundaria (targets faced: proxy) y partido siguiente — NFL.
Datos: nflverse (CC-BY 4.0) play_by_play + players, REG 2021-2026.
Verificación de campos: pbp 372 columnas sin defensor asignado al target
(receiver_player_id sí; ningún *defender*/*coverage* de jugada) y FTN 29
columnas sin id de defensor: los targets faced (completos contra un DB)
NO son observables y no se fabrican. Proxy declarado: créditos visibles de
secundaria = pass_defense_1/2 (desvío) + interception_player, solo DB por
position_group. Un completo contra el DB no deja crédito: es carga
visible, no oportunidad; sin snap counts tampoco hay denominador.
Pivote/distinto: carga defensiva (174) tackles DL/LB/DB; rusher (178)
sacks/hits; cobertura proxy (152) equipo/profundidad sin jugador.
Método: DB con 1+ crédito; siguiente partido ACREDITADO misma temporada
(supervivencia declarada); bandas, acumulado 3, descanso x carga, posición
(CB/SAF/S/FS/DB), EPA/crédito vs media de temporada.
Límites: selección (crédito = jugada ganada); sin snaps, lesiones ni
cobertura/separación; 2026 en curso; proxy.
Uso: python3 nfl/src/nfl_secondary_workload_targets_faced_proxy.py
Salida: docs/data/nfl_secondary_workload.json · Solo biblioteca estándar.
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
      "next_credits":round(statistics.mean(r["next_credits"] for r in sel),2),
      "next_pbu":round(statistics.mean(r["next_pbu"] for r in sel),2),
      "next_int":round(statistics.mean(r["next_int"] for r in sel),2),
      "next_epa_per_credit":round(statistics.mean(r["next_epa_credit"] for r in sel),3),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "share_next_2plus":round(statistics.mean(r["next_credits"]>=2 for r in sel),4),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def band(p): return "1 crédito" if p<2 else "2" if p<3 else "3+ créditos"
BANDS=["1 crédito","2","3+ créditos"]
def main():
    pos={}; detail={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                detail[r["gsis_id"]]=r.get("position") or "DB"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"pbu":0,"ints":0,"epa":0.0,"credits":0,"date":None,"team":None})
    field_counts=Counter(); pbp_columns=None; defender_like=[]; snap_like=[]
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None:
                pbp_columns=len(reader.fieldnames)
                defender_like=[c for c in reader.fieldnames
                               if any(k in c for k in ("defender","coverage","nearest"))]
                snap_like=[c for c in reader.fieldnames if "snap" in c]
            for r in reader:
                if r["season_type"]!="REG": continue
                credits=[]
                for fld in ("pass_defense_1_player_id","pass_defense_2_player_id"):
                    if r.get(fld): field_counts[fld]+=1; credits.append((r[fld],1,0))
                if r.get("interception_player_id"):
                    field_counts["interception_player_id"]+=1
                    credits.append((r["interception_player_id"],0,1))
                if not credits: continue
                epa=fnum(r["epa"]) or 0.0; seen=set()
                for pid,pbu,ints in credits:
                    if pos.get(pid)!="DB": continue
                    g=games[(year,pid,r["game_id"])]
                    g["pbu"]+=pbu; g["ints"]+=ints
                    if pid not in seen:
                        g["epa"]+=epa; g["credits"]+=1; seen.add(pid)
                    g["date"]=r["game_date"]; g["team"]=r["defteam"]
    by_player=defaultdict(list)
    for (year,pid,gid),g in games.items():
        credits=g["pbu"]+g["ints"]
        if credits<=0 or not g["date"]: continue
        by_player[(year,pid)].append({"date":date.fromisoformat(g["date"]),
          "credits":credits,"pbu":g["pbu"],"ints":g["ints"],
          "epa_credit":g["epa"]/g["credits"],"position":detail.get(pid,"DB"),
          "team":g["team"]})
    pairs=[]
    for (year,pid),sel in by_player.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_credit"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            pairs.append({"year":year,"player":names.get(pid,pid),
              "position":cur["position"],"prev_credits":cur["credits"],
              "band":band(cur["credits"]),
              "cum3":sum(x["credits"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_credits":nxt["credits"],"next_pbu":nxt["pbu"],
              "next_int":nxt["ints"],"next_epa_credit":nxt["epa_credit"],
              "diff":nxt["epa_credit"]-season_mean})
    def groups(key,order):
        mp=defaultdict(list)
        for r in pairs: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if mp.get(k)]
    cum=[]
    for label,lo,hi in (("Acumulado 3 partidos 1–2",0,3),("3–4",3,5),
                        ("5–6",5,7),("7+ en 3 partidos",7,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 2+",[r for r in pairs if r["rest"]<=5 and r["prev_credits"]>=2]),
        ("Descanso corto (≤5 d) tras 1",[r for r in pairs if r["rest"]<=5 and r["prev_credits"]<2]),
        ("Descanso normal (6–9 d) tras 2+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_credits"]>=2]),
        ("Descanso largo (10+ d) tras 2+",[r for r in pairs if r["rest"]>=10 and r["prev_credits"]>=2])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    pg=defaultdict(list)
    for r in pairs:
        if r["prev_credits"]>=2: pg[r["player"]].append(r)
    players=[{"name":name,"position":sel[0]["position"],
              "games_after_2plus":len(sel),**agg(sel)}
             for name,sel in pg.items() if len(sel)>=8]
    players.sort(key=lambda r:-r["next_credits"])
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pairs":len(pairs),
      "pbp_columns":pbp_columns,"defender_like_columns":defender_like,
      "snap_like_columns":snap_like,"field_counts_reg":dict(field_counts),
      "limit_label":"Targets faced NO observables: pbp (372 cols) sin defensor del target y FTN (29) sin id de defensor; un completo contra el DB no deja crédito. Proxy = créditos visibles pass_defense_1/2 + intercepción, solo DB. Siguiente partido ACREDITADO misma temporada (supervivencia). Sin snaps, lesiones ni cobertura/separación. 2026 en curso.",
      "method":"Bandas de créditos previos, acumulado 3, descanso x carga, posición, EPA/crédito contra media de temporada."},
      "by_prev_credits":groups("band",BANDS),"by_cum3":cum,
      "by_position":groups("position",["CB","SAF","S","FS","DB"]),
      "rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_secondary_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"cols",pbp_columns,defender_like,snap_like,dict(field_counts))
    for k in ("by_prev_credits","by_cum3","by_position","rest_x_load","players"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
