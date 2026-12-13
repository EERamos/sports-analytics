#!/usr/bin/env python3
"""
Carga defensiva (tackles, proxy) y partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0): play_by_play + players.
Verificación de campos: el pbp en caché tiene 372 columnas y NINGÚN
campo de snap counts defensivos (sin columna *snap* de conteo; solo
etiquetas de formación). Sí trae créditos por jugada:
solo_tackle_1/2, assist_tackle_1-4, tackle_with_assist_1/2,
tackle_for_loss_1/2, qb_hit_1/2, sack/half_sack, pass_defense_1/2,
interception. Proxy declarado: créditos de tackle por defensor-partido
(solo+assist+with_assist) como carga visible; sin snaps no hay
denominador de oportunidad ni se observa quién jugó sin acreditar.
Verificación/pivote: carga RB (158) touches, WR (162) targets, QB
(166) dropbacks, TE (170) targets; ninguna defensiva.
Método: defensor DL/LB/DB por position_group, partido REG con 1+
crédito; siguiente partido acreditado misma temporada (supervivencia
declarada, no es el siguiente partido del equipo); bandas de tackles
previos, acumulado 3, descanso x carga, EPA de las jugadas acreditadas
del siguiente partido contra media de temporada, por grupo.
Límites: selección (9+ tackles = rival que corre / guion); sin snaps,
lesiones ni cobertura; 2026 en curso; proxy.
Uso: python3 nfl/src/nfl_defensive_workload_next_game.py
Salida: docs/data/nfl_defensive_workload.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
TACKLE_FIELDS=["solo_tackle_1_player_id","solo_tackle_2_player_id",
  "assist_tackle_1_player_id","assist_tackle_2_player_id",
  "assist_tackle_3_player_id","assist_tackle_4_player_id",
  "tackle_with_assist_1_player_id","tackle_with_assist_2_player_id"]
EXTRA_FIELDS=["tackle_for_loss_1_player_id","qb_hit_1_player_id",
  "sack_player_id","pass_defense_1_player_id","interception_player_id"]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,
      "next_tackles":round(statistics.mean(r["next_tackles"] for r in sel),1),
      "next_epa_per_credit":round(statistics.mean(r["next_epa_credit"] for r in sel),3),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "share_next_6plus":round(statistics.mean(r["next_tackles"]>=6 for r in sel),4),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def band(t):
    return "1–2 tackles" if t<3 else "3–5" if t<6 else "6–8" if t<9 else "9+ tackles"
BANDS=["1–2 tackles","3–5","6–8","9+ tackles"]
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"tackles":0,"epa":0.0,"date":None,"team":None})
    field_counts=Counter(); pbp_columns=None; snap_like=[]
    total_credits=0
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None:
                pbp_columns=len(reader.fieldnames)
                snap_like=[c for c in reader.fieldnames if "snap" in c]
            for r in reader:
                if r["season_type"]!="REG": continue
                for fld in TACKLE_FIELDS+EXTRA_FIELDS:
                    if r.get(fld): field_counts[fld]+=1
                epa=fnum(r["epa"])
                credited=set()
                for fld in TACKLE_FIELDS:
                    pid=r.get(fld)
                    if pid and pos.get(pid) in ("DL","LB","DB"):
                        credited.add(pid)
                for pid in credited:
                    total_credits+=1
                    g=games[(year,pid,r["game_id"])]
                    g["tackles"]+=1
                    g["epa"]+=epa or 0.0
                    g["date"]=r["game_date"]
                    g["team"]=r["defteam"]
    by_player=defaultdict(list)
    for (year,pid,gid),g in games.items():
        if g["tackles"]<=0 or not g["date"]: continue
        by_player[(year,pid)].append({"date":date.fromisoformat(g["date"]),
          "tackles":g["tackles"],"epa_credit":g["epa"]/g["tackles"],
          "group":pos.get(pid,"?"),"team":g["team"]})
    pairs=[]
    for (year,pid),sel in by_player.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_credit"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            pairs.append({"year":year,"player":names.get(pid,pid),
              "group":cur["group"],
              "prev_tackles":cur["tackles"],"band":band(cur["tackles"]),
              "cum3":sum(x["tackles"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_tackles":nxt["tackles"],
              "next_epa_credit":nxt["epa_credit"],
              "diff":nxt["epa_credit"]-season_mean})
    def groups(key,order):
        mp=defaultdict(list)
        for r in pairs: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if mp.get(k)]
    cum=[]
    for label,lo,hi in (("Acumulado 3 partidos <9",0,9),("9–14",9,15),
                        ("15–20",15,21),("21+ en 3 partidos",21,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 9+",[r for r in pairs if r["rest"]<=5 and r["prev_tackles"]>=9]),
        ("Descanso corto (≤5 d) tras <9",[r for r in pairs if r["rest"]<=5 and r["prev_tackles"]<9]),
        ("Descanso normal (6–9 d) tras 9+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_tackles"]>=9]),
        ("Descanso largo (10+ d) tras 9+",[r for r in pairs if r["rest"]>=10 and r["prev_tackles"]>=9])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    pg=defaultdict(list)
    for r in pairs:
        if r["prev_tackles"]>=9: pg[r["player"]].append(r)
    players=[{"name":name,"group":sel[0]["group"],
              "games_after_9plus":len(sel),**agg(sel)}
             for name,sel in pg.items() if len(sel)>=6]
    players.sort(key=lambda r:-r["diff_vs_season"])
    out={"meta":{"source":"nflverse play_by_play + players (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pairs":len(pairs),
      "tackle_credits_reg":total_credits,
      "pbp_columns":pbp_columns,"snap_like_columns":snap_like,
      "field_counts_reg":dict(field_counts),
      "limit_label":"Sin snap counts en la caché (372 columnas pbp, ningún campo de conteo de snaps): proxy = créditos de tackle (solo+assist+with_assist) por defensor DL/LB/DB. Siguiente partido ACREDITADO misma temporada (supervivencia declarada; no se observa quién jugó sin acreditar). Sin lesiones ni cobertura: EPA/crédito es proxy. 2026 en curso.",
      "method":"Bandas de tackles previos, acumulado 3 partidos, descanso x carga, grupo DL/LB/DB, diferencia de EPA/crédito contra media de temporada."},
      "by_prev_tackles":groups("band",BANDS),"by_cum3":cum,
      "by_group":groups("group",["DL","LB","DB"]),
      "rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_defensive_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"credits",total_credits,"cols",pbp_columns,snap_like)
    print(dict(field_counts))
    for k in ("by_prev_tackles","by_cum3","by_group","rest_x_load"): print(k,out[k])
    print(players); print("->",dest)
if __name__=="__main__": main()
