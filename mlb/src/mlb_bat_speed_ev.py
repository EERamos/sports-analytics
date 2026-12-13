#!/usr/bin/env python3
"""
Bat speed vs exit velocity: el trade-off al contacto — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026).
Verificación: bat_speed/swing_length (~96% cobertura), launch_speed,
launch_angle, attack_angle, estimated_woba_using_speedangle,
launch_speed_angle (6=barrel) presentes. BIP-only: sin whiff/K/BB.
Método: tramos de bat_speed (2 mph) -> EV medio/mediano, EV-bat_speed
(eficiencia de transferencia), xwOBA, duro 95+, barrel, HR, ángulo;
tramos de swing_length; cuadrantes bat_speed x swing_length (medianas);
correlaciones; por tipo de lanzamiento (bat_speed medio y EV por mph de
bat_speed vía pendiente simple dentro del tipo). Condicional a contacto:
quien abanica más rápido y falla no aparece — el trade-off whiff queda fuera.
Límites: BIP-only 2026; selección de lanzamientos; xwOBA de Savant.
Uso: python3 mlb/src/mlb_bat_speed_ev.py
Salida: docs/data/mlb_bat_speed_ev.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
NAMES={"FF":"Recta 4 costuras","SI":"Sinker","FC":"Cutter","SL":"Slider","ST":"Sweeper",
 "CU":"Curva","KC":"Knuckle-curve","CH":"Cambio","FS":"Splitter","FO":"Forkball","SV":"Slurve"}
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def slope(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx=statistics.mean(xs); my=statistics.mean(ys)
    den=sum((x-mx)**2 for x in xs)
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    def mean(key):
        vals=[r[key] for r in sel if r[key] is not None]
        return round(statistics.mean(vals),3) if vals else None
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    return {"n":n,"ev":round(statistics.mean(ev),2) if ev else None,
      "ev_median":round(statistics.median(ev),1) if ev else None,
      "bat_speed":round(mean("bat_speed"),2) if mean("bat_speed") else None,
      "transfer":round(statistics.mean(r["ev"]-r["bat_speed"] for r in sel if r["ev"] is not None and r["bat_speed"] is not None),2),
      "swing_length":round(mean("swing_length"),2) if mean("swing_length") else None,
      "xwoba":mean("xwoba"),"launch_angle":round(mean("la"),1) if mean("la") is not None else None,
      "hard_hit_rate":round(statistics.mean(v>=95 for v in ev),4) if ev else None,
      "barrel_rate":round(statistics.mean(r["barrel"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4)}
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                bs=num(r["bat_speed"]); ev=num(r["launch_speed"])
                if bs is None or ev is None: excluded["sin_bat_speed_o_ev"]+=1; continue
                rows.append({"type":r["pitch_type"],"ev":ev,"la":num(r["launch_angle"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),"bat_speed":bs,
                  "swing_length":num(r["swing_length"]),"attack_angle":num(r["attack_angle"]),
                  "barrel":1 if r["launch_speed_angle"]=="6" else 0,
                  "hr":1 if r["events"]=="home_run" else 0})
                dates.append(r["game_date"])
    bins=[]
    for lo in range(62,82,2):
        sel=[r for r in rows if lo<=r["bat_speed"]<lo+2]
        if len(sel)>=200: bins.append({"group":f"{lo}–{lo+2} mph","lo":lo,**agg(sel)})
    sel=[r for r in rows if r["bat_speed"]>=82]
    if sel: bins.append({"group":"82+ mph","lo":82,**agg(sel)})
    sel=[r for r in rows if r["bat_speed"]<62]
    if sel: bins.insert(0,{"group":"<62 mph","lo":0,**agg(sel)})
    lengths=[]
    for label,lo,hi in (("Swing <6.5 ft",0,6.5),("6.5–7.0",6.5,7.0),("7.0–7.5",7.0,7.5),("7.5–8.0",7.5,8.0),("8.0+ ft",8.0,99)):
        sel=[r for r in rows if r["swing_length"] is not None and lo<=r["swing_length"]<hi]
        if sel: lengths.append({"group":label,**agg(sel)})
    med_bs=statistics.median(r["bat_speed"] for r in rows)
    med_sl=statistics.median(r["swing_length"] for r in rows if r["swing_length"] is not None)
    quads=[]
    for label,sel in (("Rápido + corto",[r for r in rows if r["bat_speed"]>=med_bs and r["swing_length"] is not None and r["swing_length"]<med_sl]),
                      ("Rápido + largo",[r for r in rows if r["bat_speed"]>=med_bs and r["swing_length"] is not None and r["swing_length"]>=med_sl]),
                      ("Lento + corto",[r for r in rows if r["bat_speed"]<med_bs and r["swing_length"] is not None and r["swing_length"]<med_sl]),
                      ("Lento + largo",[r for r in rows if r["bat_speed"]<med_bs and r["swing_length"] is not None and r["swing_length"]>=med_sl])):
        quads.append({"group":label,**agg(sel)})
    by_type=defaultdict(list)
    for r in rows: by_type[r["type"]].append(r)
    types=[]
    for t,sel in by_type.items():
        if len(sel)<1000: continue
        types.append({"type":t,"name":NAMES.get(t,t),**agg(sel),
          "ev_per_bat_mph_slope":slope([(r["bat_speed"],r["ev"]) for r in sel]),
          "corr_bat_ev":corr([(r["bat_speed"],r["ev"]) for r in sel])})
    types.sort(key=lambda x:-x["bat_speed"])
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip_with_bat_speed":len(rows),"date_min":min(dates),"date_max":max(dates),
      "excluded":dict(excluded),"median_bat_speed":round(med_bs,2),"median_swing_length":round(med_sl,2),
      "corr_bat_speed_ev":corr([(r["bat_speed"],r["ev"]) for r in rows]),
      "slope_ev_per_bat_mph":slope([(r["bat_speed"],r["ev"]) for r in rows]),
      "corr_swing_length_bat_speed":corr([(r["swing_length"],r["bat_speed"]) for r in rows]),
      "corr_swing_length_ev":corr([(r["swing_length"],r["ev"]) for r in rows]),
      "overall":agg(rows),
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiffs, el coste en fallos de abanicar más rápido no se ve; la pendiente EV~bat_speed mezcla calidad de contacto y selección de lanzamientos. Transferencia = EV menos bat_speed al contacto, no eficiencia física pura. xwOBA de Savant.",
      "method":"BIP 2026 sin sac_bunt con bat_speed y EV; tramos 2 mph, swing_length, cuadrantes por medianas, correlaciones/pendiente OLS descriptiva, por tipo de lanzamiento (1,000+)."},
      "bins":bins,"lengths":lengths,"quadrants":quads,"types":types}
    dest=REPO/"docs/data/mlb_bat_speed_ev.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),min(dates),max(dates),dict(excluded),med_bs,med_sl)
    print(out["meta"]["corr_bat_speed_ev"],out["meta"]["slope_ev_per_bat_mph"],out["meta"]["corr_swing_length_bat_speed"],out["meta"]["corr_swing_length_ev"],agg(rows))
    print(bins); print(lengths); print(quads); print(types); print("->",dest)
if __name__=="__main__": main()
