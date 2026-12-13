#!/usr/bin/env python3
"""
Persistencia de la distancia del batazo — MLB 2026 (caché BIP).
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (solo bolas en juego).
Verificación: hit_distance_sc presente en 124,091/124,611 filas BIP, con
bb_type, launch_speed/angle, batter/pitcher, home_team. Nota de auditoría:
plate_x/plate_z SÍ están en la caché (124,551 filas; la nota de wave 35 que
los daba por ausentes era errónea), pero esta pieza sigue el pivote asignado:
distancia y su persistencia. Jonrón por parque ya es la pieza 39 y EV por
ubicación queda como candidata futura, no se mezcla aquí.
Método: BIP sin sac_bunt con hit_distance_sc. Distancia media/mediana/p90,
cuotas 300+/350+/400+ ft, por bb_type, por resultado (events), por EV en
bandas y ángulo. Persistencia split-half cronológica (primera/segunda mitad
de la temporada por fecha): distancia media por bateador (200+ BIP por mitad)
y por lanzador (200+ permitidos), también solo elevados (fly+line) y cuota
400+. Parques: distancia media y cuota 400+ por home_team (descripción; la
pieza 39 ya ajusta HR por parque).
Límites: BIP-condicional declarado (sin whiff/K/BB; distancia solo existe si
hay contacto); hit_distance_sc es estimación Statcast del punto de caída;
una temporada, split-half dentro de 2026 no es persistencia entre años;
parque/clima/defensa no ajustados en la persistencia.
Uso: python3 mlb/src/mlb_batted_ball_distance_persistence.py
Salida: docs/data/mlb_batted_ball_distance.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=fmean(xs),fmean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def pctile(vals,q):
    s=sorted(vals); return round(s[min(len(s)-1,int(q*len(s)))],1)
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    d=[r["dist"] for r in sel]
    return {"n":n,"dist_mean":round(fmean(d),1),
      "dist_median":round(statistics.median(d),1),"dist_p90":pctile(d,0.90),
      "over300_pct":round(fmean(x>=300 for x in d),4),
      "over350_pct":round(fmean(x>=350 for x in d),4),
      "over400_pct":round(fmean(x>=400 for x in d),4),
      "ev_mean":round(fmean(r["ev"] for r in sel if r["ev"] is not None),1)
        if any(r["ev"] is not None for r in sel) else None,
      "hr_pct":round(fmean(r["events"]=="home_run" for r in sel),4),
      "hit_pct":round(fmean(r["events"] in
        ("single","double","triple","home_run") for r in sel),4)}
def split_half(rows,key,min_n,metric):
    dates=sorted(r["date"] for r in rows); mid=dates[len(dates)//2]
    halves=defaultdict(lambda:[[],[]])
    for r in rows:
        halves[r[key]][0 if r["date"]<mid else 1].append(r)
    pairs=[]; table=[]
    for k,(a,b) in halves.items():
        if len(a)>=min_n and len(b)>=min_n:
            va,vb=metric(a),metric(b); pairs.append((va,vb))
            table.append({key:k,"name":a[0].get("batter_name") if key=="batter" else None,
              "n1":len(a),"n2":len(b),"first":round(va,1),"second":round(vb,1),
              "overall":round(metric(a+b),1)})
    table.sort(key=lambda r:-r["overall"])
    return {"mid_date":mid,"players":len(pairs),"r":corr(pairs),"table":table}
def main():
    rows=[]; excluded=Counter(); plate_present=0; total=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                if r.get("plate_x") and r.get("plate_z"): plate_present+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                dist=num(r["hit_distance_sc"])
                if dist is None: excluded["sin_distancia"]+=1; continue
                rows.append({"date":r["game_date"],"dist":dist,
                  "bb_type":r["bb_type"],"events":r["events"],
                  "ev":num(r["launch_speed"]),"la":num(r["launch_angle"]),
                  "batter":r["batter"],"batter_name":r["player_name"],
                  "pitcher":r["pitcher"],"home_team":r["home_team"]})
    dates=sorted(r["date"] for r in rows)
    bb_name={"ground_ball":"Rodado","line_drive":"Línea","fly_ball":"Elevado","popup":"Popup"}
    by_bb=[{"group":bb_name.get(b,b),**agg([r for r in rows if r["bb_type"]==b])}
           for b in ("ground_ball","line_drive","fly_ball","popup")]
    ev_name={"home_run":"Jonrón","triple":"Triple","double":"Doble","single":"Sencillo",
             "field_out":"Out en juego","force_out":"Force out","grounded_into_double_play":"Doble play"}
    by_event=[{"group":ev_name.get(e,e),**agg([r for r in rows if r["events"]==e])}
              for e in ev_name if any(r["events"]==e for r in rows)]
    by_ev=[]
    for label,lo,hi in (("EV <85",0,85),("85–90",85,90),("90–95",90,95),
                        ("95–100",95,100),("100–105",100,105),("105+",105,999)):
        sel=[r for r in rows if r["ev"] is not None and lo<=r["ev"]<hi]
        if sel: by_ev.append({"group":label,**agg(sel)})
    by_la=[]
    for label,lo,hi in (("Ángulo <0°",-999,0),("0–10°",0,10),("10–25°",10,25),
                        ("25–35°",25,35),("35°+",35,999)):
        sel=[r for r in rows if r["la"] is not None and lo<=r["la"]<hi]
        if sel: by_la.append({"group":label,**agg(sel)})
    mean_dist=lambda sel:fmean(r["dist"] for r in sel)
    over400=lambda sel:100*fmean(r["dist"]>=400 for r in sel)
    air=[r for r in rows if r["bb_type"] in ("fly_ball","line_drive")]
    persist={"batter_dist":split_half(rows,"batter",200,mean_dist),
             "batter_air_dist":split_half(air,"batter",100,mean_dist),
             "batter_over400":split_half(rows,"batter",200,over400),
             "pitcher_dist":split_half(rows,"pitcher",200,mean_dist)}
    for v in persist.values(): v["table"]=v["table"][:25]
    park_map=defaultdict(list)
    for r in rows: park_map[r["home_team"]].append(r)
    parks=[{"team":t,**agg(sel)} for t,sel in park_map.items() if len(sel)>=1000]
    parks.sort(key=lambda r:-r["dist_mean"])
    hr=[r for r in rows if r["events"]=="home_run"]
    out={"meta":{"source":"Baseball Savant / Statcast (MLB), caché BIP-only 2026",
      "rows_cache":total,"bip":len(rows),"excluded":dict(excluded),
      "date_min":dates[0],"date_max":dates[-1],"overall":agg(rows),
      "hr_distance":agg(hr),"plate_xz_present":plate_present,
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiff/K/BB, la distancia solo existe si hay batazo. hit_distance_sc es estimación Statcast. Split-half dentro de 2026, no entre temporadas. Parque/clima no ajustados. Nota: plate_x/plate_z sí están en caché (la nota de wave 35 era errónea); EV por ubicación queda candidata, esta pieza es el pivote a distancia. HR por parque ya es la pieza 39.",
      "method":"BIP sin sac_bunt con hit_distance_sc: distancia por bb_type/resultado/EV/ángulo, cola 300/350/400+, persistencia split-half cronológica por bateador/lanzador y parques por home_team."},
      "by_bb":by_bb,"by_event":by_event,"by_ev":by_ev,"by_la":by_la,
      "persistence":persist,"parks":parks}
    dest=REPO/"docs/data/mlb_batted_ball_distance.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,len(rows),dates[0],dates[-1],agg(rows)); print(by_bb); print(by_event)
    print(by_ev); print(by_la)
    print({k:(v["players"],v["r"],v["mid_date"]) for k,v in persist.items()})
    print(persist["batter_dist"]["table"][:5]); print(parks[:5]); print(parks[-3:])
    print("->",dest)
if __name__=="__main__": main()
