#!/usr/bin/env python3
"""
Continuidad de la unidad y YARDAS DE RETORNO en despejes — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: continuidad kicker-punter (206) midió bruto/neto proxy
del despeje; despejes (50) decisión, carga retornador (194) y gunner (198)
carga. Aquí solo el componente de RETORNO (return_yards): ¿cuánto retorno
concede la cobertura según despejes previos de la pareja punter-kicker o
cambio de kicker, controlando distancia bruta y posición de campo?
Límites: el kicker no participa en el despeje (marcador de unidad, no
mecanismo); return_yards sin hang time ni cobertura observada (372 columnas,
sin separación); retorno intentado = retornador registrado sin fair catch;
selección (distancia/posición deciden si hay retorno); 2026 en curso.
Uso: python3 nfl/src/nfl_punt_continuity_return_yards.py
Salida: docs/data/nfl_punt_continuity_return.json · Solo biblioteca estándar.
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
    attempted=[r for r in sel if r["attempted"]]
    return {"n":len(sel),
      "return_yards_mean":round(statistics.mean(r["ret"] for r in sel),2),
      "attempted_pct":round(len(attempted)/len(sel),4),
      "return_yards_attempted":round(statistics.mean(r["ret"] for r in attempted),2) if attempted else None,
      "return_10plus_pct":round(statistics.mean(r["ret"]>=10 for r in sel),4),
      "return_20plus_pct":round(statistics.mean(r["ret"]>=20 for r in sel),4),
      "return_td_pct":round(statistics.mean(r["ret_td"] for r in sel),4),
      "fair_catch_pct":round(statistics.mean(r["fair_catch"] for r in sel),4),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "downed_oob_pct":round(statistics.mean(r["downed_oob"] for r in sel),4),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel if r["gross"] is not None),1),
      "yardline100_mean":round(statistics.mean(r["yardline"] for r in sel if r["yardline"] is not None),1)}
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
                    fair=1 if r["punt_fair_catch"]=="1" else 0
                    punts.append({"year":year,"team":team,"game":gid,"date":date,
                      "punter":r["punter_player_id"],"punter_name":r["punter_player_name"],
                      "gross":fnum(r["kick_distance"]),"ret":fnum(r["return_yards"]) or 0.0,
                      "yardline":fnum(r["yardline_100"]),
                      "attempted":1 if r["punt_returner_player_id"] and not fair else 0,
                      "ret_td":1 if r["return_touchdown"]=="1" else 0,
                      "fair_catch":fair,
                      "touchback":1 if r["touchback"]=="1" else 0,
                      "downed_oob":1 if (r["punt_downed"]=="1" or r["punt_out_of_bounds"]=="1") else 0,
                      "blocked":1 if r["punt_blocked"]=="1" else 0})
    for r in punts:
        c=team_game_kicker.get((r["year"],r["team"],r["game"]))
        r["kicker"],r["kicker_name"]=c.most_common(1)[0][0] if c else (None,None)
        if not r["kicker"]: counts["sin_kicker_partido"]+=1
        if not r["punter"]: counts["sin_punter"]+=1
        if r["blocked"]: counts["bloqueados_excluidos"]+=1
    known=[r for r in punts if r["kicker"] and r["punter"] and not r["blocked"]]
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
    # Control por distancia bruta: despeje largo = más espacio de retorno.
    by_gross=[]
    for label,lo,hi in (("Bruto <40 yd",0,40),("Bruto 40–49 yd",40,50),
                        ("Bruto 50+ yd",50,999)):
        for plabel,plo,phi in (("pareja 0–19",0,20),("pareja 20+",20,10**9)):
            sel=[r for r in known if r["gross"] is not None
                 and lo<=r["gross"]<hi and plo<=r["pair_prior"]<phi]
            if sel: by_gross.append({"group":f"{label} · {plabel}",
                                     "gross_band":label,**agg(sel)})
        for clabel,val in (("mismo kicker",0),("kicker distinto",1)):
            sel=[r for r in known if r["gross"] is not None
                 and lo<=r["gross"]<hi and r["kicker_changed"]==val]
            if sel: by_gross.append({"group":f"{label} · {clabel}",
                                     "gross_band":label,**agg(sel)})
    by_field=[]
    for label,lo,hi in (("Campo propio (yardline 61+)",61,999),
                        ("Medio campo (41–60)",41,61),("Campo rival (≤40)",0,41)):
        for plabel,plo,phi in (("pareja 0–19",0,20),("pareja 20+",20,10**9)):
            sel=[r for r in known if r["yardline"] is not None
                 and lo<=r["yardline"]<hi and plo<=r["pair_prior"]<phi]
            if sel: by_field.append({"group":f"{label} · {plabel}",
                                     "field_band":label,**agg(sel)})
    pairs=Counter((r["punter"],r["kicker"]) for r in known)
    pnames={r["punter"]:r["punter_name"] for r in known}
    knames={r["kicker"]:r["kicker_name"] for r in known}
    leaders=[]
    for (p,k),v in pairs.items():
        if v<100: continue
        sel=[r for r in known if (r["punter"],r["kicker"])==(p,k)]
        leaders.append({"punter":pnames.get(p,p),"kicker":knames.get(k,k),
                        "pair_punts":v,**{kk:agg(sel)[kk] for kk in
                        ("return_yards_mean","attempted_pct","return_10plus_pct",
                         "fair_catch_pct","gross_mean")}})
    leaders.sort(key=lambda r:r["return_yards_mean"])
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "counts":dict(counts),"punts_with_pair":len(known),"pairs":len(pairs),
      "limit_label":"Componente de retorno (return_yards) por continuidad de unidad, distinto de 206 (bruto/neto), 50 (decisión), 194/198 (carga). Kicker = marcador de unidad, no mecanismo; sin hang time ni cobertura en 372 columnas; bloqueados excluidos.",
      "method":"Retorno medio/intentado/10+/20+/TD por despejes previos de la pareja y cambio de kicker, control por bruto y yardline_100; parejas 100+ por retorno concedido."},
      "by_pair_prior":by_pair,"by_kicker_change":by_change,
      "by_gross":by_gross,"by_field":by_field,"leaders":leaders}
    dest=REPO/"docs/data/nfl_punt_continuity_return.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"known",len(known),"pairs",len(pairs))
    for k in ("by_pair_prior","by_kicker_change","by_gross","by_field","leaders"):
        print(k,out[k][:14])
    print("->",dest)
if __name__=="__main__": main()
