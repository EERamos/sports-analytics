#!/usr/bin/env python3
"""
Caída de exit velocity con dos strikes / swing protector proxy — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026).
Verificación: balls/strikes, launch_speed, launch_angle, bat_speed y
swing_length (cobertura ~96%), launch_speed_angle (6=barrel),
estimated_woba_using_speedangle presentes. BIP-only: sin whiff/K/BB,
todo condicional a contacto; el swing protector se infiere de bat_speed
y EV al contacto, no se observa intención.
Método: EV/xwOBA/duro/barrel/bat_speed por strikes (0/1/2), por bolas
dentro de dos strikes, por tipo de lanzamiento (caída 2 vs <2 strikes)
y por mano del bateador. Sin nombres de bateador: la caché BIP no trae
nombre fiable del bateador (player_name es el lanzador).
Límites: condicional a contacto (quien protege y falla no aparece);
selección de lanzamientos por conteo; una temporada; xwOBA de Savant.
Uso: python3 mlb/src/mlb_two_strike_ev.py
Salida: docs/data/mlb_two_strike_ev.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
NAMES={"FF":"Recta 4 costuras","SI":"Sinker","FC":"Cutter","SL":"Slider",
 "ST":"Sweeper","CU":"Curva","KC":"Knuckle-curve","CH":"Cambio",
 "FS":"Splitter","FO":"Forkball","KN":"Knuckleball","SV":"Slurve","EP":"Eephus"}
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    def mean(key):
        vals=[r[key] for r in sel if r[key] is not None]
        return round(statistics.mean(vals),3) if vals else None
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    return {"n":n,"ev":round(statistics.mean(ev),2) if ev else None,
      "ev_median":round(statistics.median(ev),1) if ev else None,
      "xwoba":mean("xwoba"),"launch_angle":round(mean("la"),1) if mean("la") is not None else None,
      "bat_speed":round(mean("bat_speed"),2) if mean("bat_speed") is not None else None,
      "swing_length":round(mean("swing_length"),2) if mean("swing_length") is not None else None,
      "hard_hit_rate":round(statistics.mean(v>=95 for v in ev),4) if ev else None,
      "barrel_rate":round(statistics.mean(r["barrel"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4),
      "gb_rate":round(statistics.mean(r["bb"]=="ground_ball" for r in sel),4),
      "fb_rate":round(statistics.mean(r["bb"]=="fly_ball" for r in sel),4),
      "bat_speed_coverage":round(statistics.mean(r["bat_speed"] is not None for r in sel),4)}
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                try: b,s=int(r["balls"]),int(r["strikes"])
                except (ValueError,TypeError): excluded["sin_conteo"]+=1; continue
                rows.append({"balls":b,"strikes":s,"type":r["pitch_type"],
                  "ev":num(r["launch_speed"]),"la":num(r["launch_angle"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "bat_speed":num(r["bat_speed"]),"swing_length":num(r["swing_length"]),
                  "barrel":1 if r["launch_speed_angle"]=="6" else 0,
                  "hr":1 if r["events"]=="home_run" else 0,
                  "bb":r["bb_type"],"stand":r["stand"]})
                dates.append(r["game_date"])
    groups=[]
    for label,sel in (("0 strikes",[r for r in rows if r["strikes"]==0]),
                      ("1 strike",[r for r in rows if r["strikes"]==1]),
                      ("2 strikes",[r for r in rows if r["strikes"]==2]),
                      ("Menos de 2 strikes",[r for r in rows if r["strikes"]<2])):
        groups.append({"group":label,**agg(sel)})
    counts=[]
    for b in range(4):
        sel=[r for r in rows if r["strikes"]==2 and r["balls"]==b]
        counts.append({"group":f"{b}-2",**agg(sel)})
    for b in range(4):
        for s in range(3):
            sel=[r for r in rows if r["balls"]==b and r["strikes"]==s]
            if sel: counts.append({"group":f"Conteo {b}-{s}",**agg(sel)})
    by_type=defaultdict(list)
    for r in rows: by_type[r["type"]].append(r)
    types=[]
    for t,sel in by_type.items():
        early=[r for r in sel if r["strikes"]<2]; two=[r for r in sel if r["strikes"]==2]
        if len(two)<500: continue
        a,b2=agg(early),agg(two)
        types.append({"type":t,"name":NAMES.get(t,t),"n_two":len(two),"n_early":len(early),
          "ev_early":a["ev"],"ev_two":b2["ev"],"ev_drop":round(b2["ev"]-a["ev"],2),
          "xwoba_early":a["xwoba"],"xwoba_two":b2["xwoba"],
          "bat_speed_early":a["bat_speed"],"bat_speed_two":b2["bat_speed"],
          "bat_speed_drop":round(b2["bat_speed"]-a["bat_speed"],2) if a["bat_speed"] and b2["bat_speed"] else None,
          "hard_two":b2["hard_hit_rate"],"barrel_two":b2["barrel_rate"]})
    types.sort(key=lambda x:x["ev_drop"])
    hands=[]
    for stand,label in (("L","Zurdo (L)"),("R","Derecho (R)")):
        for s,label2 in ((0,"0 strikes"),(1,"1 strike"),(2,"2 strikes")):
            sel=[r for r in rows if r["stand"]==stand and r["strikes"]==s]
            hands.append({"group":f"{label} · {label2}",**agg(sel)})
    g={x["group"]:x for x in groups}
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip":len(rows),"date_min":min(dates),"date_max":max(dates),
      "excluded":dict(excluded),
      "ev_drop_2_vs_early":round(g["2 strikes"]["ev"]-g["Menos de 2 strikes"]["ev"],2),
      "bat_speed_drop":round(g["2 strikes"]["bat_speed"]-g["Menos de 2 strikes"]["bat_speed"],2),
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiffs ni ponches, quien protege y no toca no aparece; la caída de EV/bat_speed al contacto es proxy del swing protector, no intención observada. La mezcla de lanzamientos cambia con el conteo (selección). xwOBA es de Savant. Sin nombres de bateador en la caché.",
      "method":"BIP 2026 sin sac_bunt; EV/xwOBA/duro 95+/barrel/bat_speed por strikes, por bolas con 2 strikes y conteo completo; caída por tipo de lanzamiento (500+ con 2 strikes); mano del bateador."},
      "groups":groups,"counts":counts,"types":types,"hands":hands}
    dest=REPO/"docs/data/mlb_two_strike_ev.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),min(dates),max(dates),dict(excluded))
    print(groups);print(counts[:4]);print(types);print(hands)
    print("->",dest)
if __name__=="__main__": main()
