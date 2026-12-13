#!/usr/bin/env python3
"""
Continuidad kicker-punter en DESPEJES — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: snapper/holder proxy (202) midió FG% por continuidad
de la pareja; carga equipos especiales (190) fue carga. Aquí el resultado
es el DESPEJE: ¿rinde distinto el punter según cuántos despejes lleva con
el kicker modal de su equipo en ese partido, o si el kicker cambió desde
su despeje anterior? Control por posición de campo (yardline_100).
Límites: el kicker no participa en el despeje: es un marcador de
continuidad de la unidad, no un mecanismo; kicker del partido = modal en
FG/XP (si no pateó, desconocido y se excluye/contabiliza); neto proxy =
bruto - return_yards sin ajuste de touchback; selección; 2026 en curso.
Uso: python3 nfl/src/nfl_kicker_punter_continuity_punts.py
Salida: docs/data/nfl_kicker_punter_punts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    if not sel: return {"n":0}
    gross=[r["gross"] for r in sel if r["gross"] is not None]
    net=[r["net"] for r in sel if r["net"] is not None]
    return {"n":len(sel),
      "gross_mean":round(statistics.mean(gross),1) if gross else None,
      "net_proxy_mean":round(statistics.mean(net),1) if net else None,
      "inside20_pct":round(statistics.mean(r["inside20"] for r in sel),4),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "fair_catch_pct":round(statistics.mean(r["fair_catch"] for r in sel),4),
      "blocked_pct":round(statistics.mean(r["blocked"] for r in sel),4),
      "yardline100_mean":round(statistics.mean(r["yardline"] for r in sel
                              if r["yardline"] is not None),1)}
def main():
    counts=Counter(); columns=None
    team_game_kicker={}; punts=[]
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                if r["season_type"]!="REG": continue
                team,gid,date=r["posteam"],r["game_id"],r["game_date"]
                if (r["field_goal_attempt"]=="1" or r["extra_point_attempt"]=="1") \
                        and r["kicker_player_id"]:
                    team_game_kicker.setdefault((year,team,gid),Counter())[
                        (r["kicker_player_id"],r["kicker_player_name"])]+=1
                if r["punt_attempt"]=="1":
                    counts["punts"]+=1
                    gross=fnum(r["kick_distance"]); ret=fnum(r["return_yards"]) or 0.0
                    punts.append({"year":year,"team":team,"game":gid,"date":date,
                      "punter":r["punter_player_id"],"punter_name":r["punter_player_name"],
                      "gross":gross,"net":(gross-ret) if gross is not None else None,
                      "yardline":fnum(r["yardline_100"]),
                      "inside20":1 if r["punt_inside_twenty"]=="1" else 0,
                      "touchback":1 if r["touchback"]=="1" else 0,
                      "fair_catch":1 if r["punt_fair_catch"]=="1" else 0,
                      "blocked":1 if r["punt_blocked"]=="1" else 0})
    for r in punts:
        c=team_game_kicker.get((r["year"],r["team"],r["game"]))
        r["kicker"],r["kicker_name"]=c.most_common(1)[0][0] if c else (None,None)
        if not r["kicker"]: counts["sin_kicker_partido"]+=1
        if not r["punter"]: counts["sin_punter"]+=1
    known=[r for r in punts if r["kicker"] and r["punter"]]
    known.sort(key=lambda r:(r["date"],r["game"]))
    pair_prior=Counter(); prev_kicker={}
    for r in known:
        r["pair_prior"]=pair_prior[(r["punter"],r["kicker"])]
        prev=prev_kicker.get((r["team"],r["punter"]))
        r["kicker_changed"]=None if prev is None else (1 if prev!=r["kicker"] else 0)
        pair_prior[(r["punter"],r["kicker"])]+=1
        prev_kicker[(r["team"],r["punter"])]=r["kicker"]
    by_pair=[]
    for label,lo,hi in (("Pareja nueva (0 previos)",0,1),("1–19 despejes juntos",1,20),
                        ("20–59 juntos",20,60),("60+ juntos",60,10**9)):
        sel=[r for r in known if lo<=r["pair_prior"]<hi]
        if sel: by_pair.append({"group":label,**agg(sel)})
    by_change=[]
    for label,val in (("Mismo kicker que el despeje anterior",0),
                      ("Kicker distinto al despeje anterior",1)):
        sel=[r for r in known if r["kicker_changed"]==val]
        if sel: by_change.append({"group":label,**agg(sel)})
    # Control por posición: yardline_100 alto = campo propio (despeje largo),
    # bajo = campo rival (despeje de colocación).
    by_field=[]
    for label,lo,hi in (("Campo propio (yardline 61+)",61,999),
                        ("Medio campo (41–60)",41,61),
                        ("Campo rival (≤40)",0,41)):
        for clabel,val in (("mismo kicker",0),("kicker distinto",1)):
            sel=[r for r in known if r["yardline"] is not None
                 and lo<=r["yardline"]<hi and r["kicker_changed"]==val]
            if sel: by_field.append({"group":f"{label} · {clabel}",
                                     "field_band":label,**agg(sel)})
        for plabel,plo,phi in (("pareja 0–19",0,20),("pareja 20+",20,10**9)):
            sel=[r for r in known if r["yardline"] is not None
                 and lo<=r["yardline"]<hi and plo<=r["pair_prior"]<phi]
            if sel: by_field.append({"group":f"{label} · {plabel}",
                                     "field_band":label,**agg(sel)})
    pairs=Counter((r["punter"],r["kicker"]) for r in known)
    pnames={r["punter"]:r["punter_name"] for r in known}
    knames={r["kicker"]:r["kicker_name"] for r in known}
    leaders=[]
    for (p,k),v in pairs.most_common(15):
        sel=[r for r in known if (r["punter"],r["kicker"])==(p,k)]
        leaders.append({"punter":pnames.get(p,p),"kicker":knames.get(k,k),
                        "pair_punts":v,**{kk:agg(sel)[kk] for kk in
                        ("gross_mean","net_proxy_mean","inside20_pct")}})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "counts":dict(counts),"punts_with_pair":len(known),"pairs":len(pairs),
      "limit_label":"Continuidad kicker-punter medida en DESPEJES, distinta de 202 (FG%) y 190 (carga). El kicker no participa en el despeje: marcador de continuidad de unidad, no mecanismo. Kicker modal FG/XP del partido; neto proxy sin ajuste de touchback.",
      "method":"Bruto/neto proxy/inside-20/touchback por despejes previos de la pareja y cambio de kicker, control por yardline_100."},
      "by_pair_prior":by_pair,"by_kicker_change":by_change,
      "by_field":by_field,"leaders":leaders}
    dest=REPO/"docs/data/nfl_kicker_punter_punts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"known",len(known),"pairs",len(pairs))
    for k in ("by_pair_prior","by_kicker_change","by_field","leaders"):
        print(k,out[k][:12])
    print("->",dest)
if __name__=="__main__": main()
