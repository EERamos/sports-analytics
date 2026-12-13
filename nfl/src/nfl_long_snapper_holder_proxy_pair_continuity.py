#!/usr/bin/env python3
"""
Long snapper / holder: chequeo de campos y proxy de continuidad — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: equipos especiales (190) kicker/punter carga, retornador
(194), gunner proxy (198). Chequeo: las 372 columnas pbp NO traen long
snapper ni holder (sin columnas snap/holder/long; solo kicker_player_id y
punter_player_id). Pivote declarado: continuidad de la pareja kicker-punter
del equipo (el punter suele ser holder, NO verificado en estos datos) y
carga de snaps proxy sin atribuir (FG+XP+punt por equipo-partido).
FG% según intentos previos juntos de la pareja y cambio de punter, con
control por distancia. NO es el efecto del snapper/holder.
Límites: proxy no verificado; punter del partido = modal en despejes (si no
despeja, desconocido y se excluye/contabiliza); selección; 2026 en curso.
Uso: python3 nfl/src/nfl_long_snapper_holder_proxy_pair_continuity.py
Salida: docs/data/nfl_snapper_holder_proxy.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg_fg(sel):
    if not sel: return {"n":0}
    return {"n":len(sel),
      "fg_pct":round(statistics.mean(r["made"] for r in sel),4),
      "dist_mean":round(statistics.mean(r["dist"] for r in sel if r["dist"]),1),
      "blocked_pct":round(statistics.mean(r["blocked"] for r in sel),4)}
def main():
    counts=Counter(); columns=None; snap_cols=[]; kick_cols=[]
    team_game_punter={}   # (year,team,game) -> Counter punter
    team_game_snaps=Counter()
    fg=[]; xp=[]
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                snap_cols=[c for c in columns if any(k in c.lower() for k in ("snap","holder","long_snap"))]
                kick_cols=[c for c in columns if "kicker" in c or "punter" in c]
            for r in reader:
                if r["season_type"]!="REG": continue
                team=r["posteam"]; gid=r["game_id"]; date=r["game_date"]
                if r["punt_attempt"]=="1":
                    counts["punts"]+=1; team_game_snaps[(year,team,gid,date)]+=1
                    if r["punter_player_id"]:
                        team_game_punter.setdefault((year,team,gid),Counter())[r["punter_player_id"]]+=1
                    if r["punt_blocked"]=="1": counts["punt_blocked"]+=1
                if r["field_goal_attempt"]=="1":
                    counts["fg_attempts"]+=1; team_game_snaps[(year,team,gid,date)]+=1
                    fg.append({"year":year,"team":team,"game":gid,"date":date,
                      "kicker":r["kicker_player_id"],"kicker_name":r["kicker_player_name"],
                      "dist":fnum(r["kick_distance"]),
                      "made":1 if r["field_goal_result"]=="made" else 0,
                      "blocked":1 if r["field_goal_result"]=="blocked" else 0})
                if r["extra_point_attempt"]=="1":
                    counts["xp_attempts"]+=1; team_game_snaps[(year,team,gid,date)]+=1
                    xp.append({"year":year,"team":team,"game":gid,"date":date,
                      "kicker":r["kicker_player_id"],
                      "made":1 if r["extra_point_result"]=="good" else 0,
                      "blocked":1 if r["extra_point_result"]=="blocked" else 0})
    # Punter modal del equipo-partido (proxy holder, no verificado)
    punter_of={}
    for key,c in team_game_punter.items():
        punter_of[key]=c.most_common(1)[0][0]
    for r in fg+xp:
        r["punter"]=punter_of.get((r["year"],r["team"],r["game"]))
        if not r["punter"]: counts["sin_punter_partido"]+=1
    fg_known=[r for r in fg if r["punter"] and r["kicker"]]
    fg_known.sort(key=lambda r:(r["date"],r["game"]))
    pair_prior=Counter(); prev_punter={}
    for r in fg_known:
        r["pair_prior"]=pair_prior[(r["kicker"],r["punter"])]
        prev=prev_punter.get((r["team"],r["kicker"]))
        r["punter_changed"]=None if prev is None else (1 if prev!=r["punter"] else 0)
        pair_prior[(r["kicker"],r["punter"])]+=1
        prev_punter[(r["team"],r["kicker"])]=r["punter"]
    def banded(specs,src,key="pair_prior"):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in src if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg_fg(sel)})
        return out
    by_pair=banded([("Pareja nueva (0 previos)",0,1),("1–9 FG juntos",1,10),
                    ("10–29 FG juntos",10,30),("30+ FG juntos",30,10**9)],fg_known)
    by_change=[]
    for label,val in (("Mismo punter que el FG anterior",0),("Punter distinto al FG anterior",1)):
        sel=[r for r in fg_known if r["punter_changed"]==val]
        if sel: by_change.append({"group":label,**agg_fg(sel)})
    by_dist=[]
    for label,lo,hi in (("<40 yd",0,40),("40–49 yd",40,50),("50+ yd",50,999)):
        for clabel,val in (("mismo punter",0),("punter distinto",1)):
            sel=[r for r in fg_known if r["dist"] and lo<=r["dist"]<hi and r["punter_changed"]==val]
            if sel: by_dist.append({"group":f"{label} · {clabel}","dist_band":label,**agg_fg(sel)})
        for plabel,plo,phi in (("pareja 0–9",0,10),("pareja 10+",10,10**9)):
            sel=[r for r in fg_known if r["dist"] and lo<=r["dist"]<hi and plo<=r["pair_prior"]<phi]
            if sel: by_dist.append({"group":f"{label} · {plabel}","dist_band":label,**agg_fg(sel)})
    xp_known=[r for r in xp if r["punter"] and r["kicker"]]
    # Carga de snaps proxy sin atribuir por equipo-partido -> FG% ese partido
    snap_rows=[]
    fg_by_game=defaultdict(list)
    for r in fg: fg_by_game[(r["year"],r["team"],r["game"])].append(r)
    for (year,team,gid,date),snaps in team_game_snaps.items():
        sel=fg_by_game.get((year,team,gid),[])
        snap_rows.append({"snaps":snaps,"fg_n":len(sel),
                          "fg_made":sum(r["made"] for r in sel)})
    by_snaps=[]
    for label,lo,hi in (("≤5 snaps proxy",0,6),("6–8",6,9),("9–11",9,12),("12+",12,999)):
        sel=[r for r in snap_rows if lo<=r["snaps"]<hi]
        fgn=sum(r["fg_n"] for r in sel)
        if sel: by_snaps.append({"group":label,"team_games":len(sel),
          "snaps_mean":round(statistics.mean(r["snaps"] for r in sel),2),
          "fg_n":fgn,"fg_pct":round(sum(r["fg_made"] for r in sel)/fgn,4) if fgn else None})
    pairs=Counter((r["kicker"],r["punter"]) for r in fg_known)
    names={r["kicker"]:r["kicker_name"] for r in fg_known}
    leaders=[{"kicker":names.get(k,k),"pair_fg_attempts":v,
              "fg_pct":round(statistics.mean(r["made"] for r in fg_known
                              if (r["kicker"],r["punter"])==(k,p)),4)}
             for (k,p),v in pairs.most_common(15)]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "snap_holder_columns":snap_cols,"kicker_punter_columns":kick_cols,
      "counts":dict(counts),"fg_with_punter":len(fg_known),
      "xp_with_punter":len(xp_known),"pairs":len(pairs),
      "limit_label":"Sin columnas de long snapper ni holder en las 372 pbp: proxy declarado = continuidad kicker-punter del equipo (punter modal del partido; suele ser holder, no verificado) + snaps proxy FG+XP+punt sin atribuir. Distinto de 190/194/198. No mide al snapper/holder.",
      "method":"FG% por intentos previos de la pareja y cambio de punter, control por distancia; XP con punter conocido; carga snaps proxy por equipo-partido."},
      "by_pair_prior":by_pair,"by_punter_change":by_change,"by_distance":by_dist,
      "by_snaps_proxy":by_snaps,
      "xp":{"n":len(xp_known),"xp_pct":round(statistics.mean(r["made"] for r in xp_known),4) if xp_known else None},
      "leaders":leaders}
    dest=REPO/"docs/data/nfl_snapper_holder_proxy.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"snap_cols",snap_cols,kick_cols,dict(counts))
    print("fg_known",len(fg_known),"pairs",len(pairs))
    for k in ("by_pair_prior","by_punter_change","by_distance","by_snaps_proxy","leaders"):
        print(k,out[k][:12])
    print(out["xp"],"->",dest)
if __name__=="__main__": main()
