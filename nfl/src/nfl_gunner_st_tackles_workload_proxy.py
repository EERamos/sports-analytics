#!/usr/bin/env python3
"""
Carga del gunner / cobertura: tackles en equipos especiales (proxy) — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: equipos especiales (190) fue kicker/punter, retornador
(194) retornos, defensiva (174) tackles totales. Aquí el proxy de gunner/
cobertura: créditos de tackle (solo/assist/with_assist, deduplicados por
jugada-jugador) en jugadas punt_attempt/kickoff_attempt por jugador-partido
-> siguiente partido misma temporada en que vuelve a acreditar un tackle ST.
NO hay designación oficial de gunner ni snaps ST en la caché (372 columnas):
es proxy declarado. Fair catch/touchback sin tackle no generan crédito.
Límites: sin snaps/lesiones; selección (debe volver a acreditar); 2026 en
curso; asociación.
Uso: python3 nfl/src/nfl_gunner_st_tackles_workload_proxy.py
Salida: docs/data/nfl_gunner_workload.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
TACKLE_FIELDS=[("solo_tackle_1_player_id","solo_tackle_1_player_name"),
  ("solo_tackle_2_player_id","solo_tackle_2_player_name"),
  ("assist_tackle_1_player_id","assist_tackle_1_player_name"),
  ("assist_tackle_2_player_id","assist_tackle_2_player_name"),
  ("assist_tackle_3_player_id","assist_tackle_3_player_name"),
  ("assist_tackle_4_player_id","assist_tackle_4_player_name"),
  ("tackle_with_assist_1_player_id","tackle_with_assist_1_player_name"),
  ("tackle_with_assist_2_player_id","tackle_with_assist_2_player_name")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    if not sel: return {"n":0}
    return {"n":len(sel),
      "next_st_tackles":round(statistics.mean(r["next_st"] for r in sel),2),
      "next_repeat_2plus_pct":round(statistics.mean(r["next_st"]>=2 for r in sel),4),
      "next_total_tackles":round(statistics.mean(r["next_total"] for r in sel),2),
      "next_st_share":round(statistics.mean(r["next_st_share"] for r in sel),4),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1)}
def main():
    games=defaultdict(lambda:{"st":0,"solo":0,"punt_st":0,"ko_st":0,"total":0,
                              "ret_yards_credited":[],"date":None,"name":"?","team":"?"})
    counts=Counter(); pbp_columns=None
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if pbp_columns is None: pbp_columns=len(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG": continue
                is_punt=r["punt_attempt"]=="1"; is_ko=r["kickoff_attempt"]=="1"
                is_st=is_punt or is_ko
                if is_st:
                    counts["st_plays"]+=1
                    counts["punt_plays" if is_punt else "ko_plays"]+=1
                    if r["punt_fair_catch"]=="1" or r["kickoff_fair_catch"]=="1":
                        counts["st_fair_catch"]+=1
                    if r["touchback"]=="1": counts["st_touchback"]+=1
                credited={}
                for idcol,namecol in TACKLE_FIELDS:
                    pid=r[idcol]
                    if pid and pid not in credited:
                        credited[pid]=(r[namecol],"solo" in idcol)
                for pid,(name,is_solo) in credited.items():
                    g=games[(year,pid,r["game_id"])]
                    g["date"]=r["game_date"]; g["name"]=name
                    g["total"]+=1; counts["tackle_credits"]+=1
                    if is_st:
                        g["st"]+=1; counts["st_tackle_credits"]+=1
                        if is_solo: g["solo"]+=1
                        if is_punt: g["punt_st"]+=1
                        else: g["ko_st"]+=1
                        y=fnum(r["return_yards"])
                        if y is not None: g["ret_yards_credited"].append(y)
                        g["team"]=r["posteam"]
    st_games={k:g for k,g in games.items() if g["st"]>0 and g["date"]}
    by=defaultdict(list)
    for (year,pid,gid),g in st_games.items(): by[(year,pid)].append(g)
    pairs=[]
    for (year,pid),sel in by.items():
        sel.sort(key=lambda x:x["date"])
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            pairs.append({"year":year,"name":cur["name"],"prev_st":cur["st"],
              "prev_punt":cur["punt_st"],"prev_ko":cur["ko_st"],
              "prev_total":cur["total"],
              "cum3_st":sum(x["st"] for x in sel[max(0,i-2):i+1]),
              "rest":(date.fromisoformat(nxt["date"])-date.fromisoformat(cur["date"])).days,
              "next_st":nxt["st"],"next_total":nxt["total"],
              "next_st_share":nxt["st"]/nxt["total"] if nxt["total"] else 0})
    def banded(key,specs,src=pairs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in src if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_prev=banded("prev_st",[("1 tackle ST previo",1,2),("2 tackles ST",2,3),
                              ("3+ tackles ST",3,10**9)])
    by_cum=banded("cum3_st",[("Acum. 3 partidos <3",0,3),("3–4",3,5),
                             ("5+ en 3 partidos",5,10**9)])
    by_type=[]
    for label,sel in (("Solo punt previo",[r for r in pairs if r["prev_punt"]>0 and r["prev_ko"]==0]),
                      ("Solo kickoff previo",[r for r in pairs if r["prev_ko"]>0 and r["prev_punt"]==0]),
                      ("Ambos tipos previos",[r for r in pairs if r["prev_punt"]>0 and r["prev_ko"]>0])):
        if sel: by_type.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (("Descanso corto (≤5 d) tras 2+",[r for r in pairs if r["rest"]<=5 and r["prev_st"]>=2]),
                      ("Descanso normal (6–9 d) tras 2+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_st"]>=2]),
                      ("Descanso largo (10+ d) tras 2+",[r for r in pairs if r["rest"]>=10 and r["prev_st"]>=2])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    tot=defaultdict(lambda:{"name":"?","games":0,"st":0,"solo":0,"total":0,"punt_st":0,"ko_st":0})
    for (year,pid,gid),g in st_games.items():
        t=tot[pid]; t["name"]=g["name"]; t["games"]+=1; t["st"]+=g["st"]
        t["solo"]+=g["solo"]; t["punt_st"]+=g["punt_st"]; t["ko_st"]+=g["ko_st"]
    # total tackles in ALL credited games for the same players
    alltot=Counter()
    for (year,pid,gid),g in games.items(): alltot[pid]+=g["total"]
    leaders=[{"name":t["name"],"st_games":t["games"],"st_tackles":t["st"],
              "per_st_game":round(t["st"]/t["games"],2),
              "solo_share":round(t["solo"]/t["st"],4),
              "punt_share":round(t["punt_st"]/t["st"],4),
              "st_share_all_tackles":round(t["st"]/alltot[pid],4) if alltot[pid] else None}
             for pid,t in tot.items() if t["st"]>=15]
    leaders.sort(key=lambda r:-r["st_tackles"]); leaders=leaders[:15]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":pbp_columns,
      "pairs":len(pairs),"st_player_games":len(st_games),"counts":dict(counts),
      "limit_label":"Proxy gunner/cobertura: créditos de tackle en punt/kickoff (deduplicados por jugada), sin designación oficial de gunner ni snaps ST (372 columnas pbp). Distinto de 190 (kicker/punter), 194 (retornador) y 174 (tackles totales). Fair catch/touchback sin crédito; selección; 2026 en curso.",
      "method":"Bandas de tackles ST previos y acumulado 3; siguiente partido acreditado ST misma temporada: tackles ST, repetición 2+, tackles totales y cuota ST; tipo previo y descanso x carga."},
      "by_prev_st":by_prev,"by_cum3":by_cum,"by_type":by_type,
      "rest_x_load":rest_x,"leaders":leaders}
    dest=REPO/"docs/data/nfl_gunner_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("pairs",len(pairs),"st_games",len(st_games),dict(counts))
    for k in ("by_prev_st","by_cum3","by_type","rest_x_load","leaders"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
