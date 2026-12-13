#!/usr/bin/env python3
"""
Longitud del swing vs calidad de contacto — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026).
Verificación: swing_length (~97% cobertura en BIP), bat_speed, launch_speed,
launch_angle, attack_angle, estimated_woba_using_speedangle,
launch_speed_angle (6=barrel), bb_type presentes. BIP-only: sin whiff/K/BB.
Complementa la pieza 115 (bat speed): aquí la longitud, controlando bat speed.
Método: tramos de swing_length (0.5 ft) -> EV, xwOBA, duro 95+, barrel, HR,
sweet spot (ángulo 8-32), popup/rodado (bb_type), attack_angle; dentro de
cuartiles de bat_speed, corto vs largo (mediana de longitud del cuartil);
correlaciones crudas y parcial descriptiva por estratos; bateadores 200+ BIP:
longitud media vs EV/xwOBA y split-half alterno de la longitud.
Condicional a contacto: el coste en whiff de un swing largo NO se ve.
Límites: BIP-only 2026; selección de lanzamientos; xwOBA de Savant.
Uso: python3 mlb/src/mlb_swing_length_contact.py
Salida: docs/data/mlb_swing_length.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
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
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    def mean(key):
        vals=[r[key] for r in sel if r[key] is not None]
        return round(statistics.mean(vals),3) if vals else None
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    return {"n":n,"ev":round(statistics.mean(ev),2) if ev else None,
      "bat_speed":round(mean("bat_speed"),2) if mean("bat_speed") else None,
      "swing_length":round(mean("swing_length"),2) if mean("swing_length") else None,
      "attack_angle":round(mean("attack_angle"),2) if mean("attack_angle") is not None else None,
      "xwoba":mean("xwoba"),"launch_angle":round(mean("la"),1) if mean("la") is not None else None,
      "hard_hit_rate":round(statistics.mean(v>=95 for v in ev),4) if ev else None,
      "barrel_rate":round(statistics.mean(r["barrel"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4),
      "sweet_spot_rate":round(statistics.mean(8<=r["la"]<=32 for r in sel if r["la"] is not None),4),
      "popup_rate":round(statistics.mean(r["bb_type"]=="popup" for r in sel),4),
      "ground_rate":round(statistics.mean(r["bb_type"]=="ground_ball" for r in sel),4)}
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                sl=num(r["swing_length"]); ev=num(r["launch_speed"])
                if sl is None or ev is None: excluded["sin_swing_length_o_ev"]+=1; continue
                rows.append({"batter":r["batter"],"ev":ev,"la":num(r["launch_angle"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "bat_speed":num(r["bat_speed"]),"swing_length":sl,
                  "attack_angle":num(r["attack_angle"]),"bb_type":r["bb_type"],
                  "barrel":1 if r["launch_speed_angle"]=="6" else 0,
                  "hr":1 if r["events"]=="home_run" else 0})
                dates.append(r["game_date"])
    bins=[]
    for lo in (5.5,6.0,6.5,7.0,7.5,8.0,8.5):
        sel=[r for r in rows if lo<=r["swing_length"]<lo+0.5]
        if len(sel)>=200: bins.append({"group":f"{lo:.1f}–{lo+0.5:.1f} ft","lo":lo,**agg(sel)})
    sel=[r for r in rows if r["swing_length"]<5.5]
    if sel: bins.insert(0,{"group":"<5.5 ft","lo":0,**agg(sel)})
    sel=[r for r in rows if r["swing_length"]>=9.0]
    if sel: bins.append({"group":"9.0+ ft","lo":9.0,**agg(sel)})
    # estratos de bat_speed: corto vs largo dentro del cuartil
    bs_sorted=sorted(r["bat_speed"] for r in rows if r["bat_speed"] is not None)
    qs=[bs_sorted[int(len(bs_sorted)*q)] for q in (0.25,0.5,0.75)]
    strata=[]
    edges=[(f"Bat speed Q1 (<{qs[0]:.1f})",0,qs[0]),(f"Q2 ({qs[0]:.1f}–{qs[1]:.1f})",qs[0],qs[1]),
           (f"Q3 ({qs[1]:.1f}–{qs[2]:.1f})",qs[1],qs[2]),(f"Q4 ({qs[2]:.1f}+)",qs[2],999)]
    for lab,lo,hi in edges:
        sel=[r for r in rows if r["bat_speed"] is not None and lo<=r["bat_speed"]<hi]
        med=statistics.median(r["swing_length"] for r in sel)
        short=[r for r in sel if r["swing_length"]<med]; long=[r for r in sel if r["swing_length"]>=med]
        strata.append({"group":lab,"median_length":round(med,2),
          "short":agg(short),"long":agg(long),
          "ev_delta_long_minus_short":round(agg(long)["ev"]-agg(short)["ev"],2),
          "xwoba_delta":round(agg(long)["xwoba"]-agg(short)["xwoba"],3)})
    by_batter=defaultdict(list)
    for i,r in enumerate(rows): by_batter[r["batter"]].append((i,r))
    batters=[]; half_pairs=[]
    for bid,items in by_batter.items():
        sel=[r for _,r in items]
        if len(sel)<200: continue
        a=[r["swing_length"] for i,r in items if i%2==0]; b=[r["swing_length"] for i,r in items if i%2==1]
        if len(a)>=50 and len(b)>=50: half_pairs.append((statistics.mean(a),statistics.mean(b)))
        batters.append({"batter_id":bid,**agg(sel)})
    batters.sort(key=lambda x:-x["swing_length"])
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip_with_swing_length":len(rows),"date_min":min(dates),"date_max":max(dates),
      "excluded":dict(excluded),
      "median_swing_length":round(statistics.median(r["swing_length"] for r in rows),2),
      "corr_length_ev":corr([(r["swing_length"],r["ev"]) for r in rows]),
      "corr_length_xwoba":corr([(r["swing_length"],r["xwoba"]) for r in rows]),
      "corr_length_bat_speed":corr([(r["swing_length"],r["bat_speed"]) for r in rows]),
      "corr_length_attack_angle":corr([(r["swing_length"],r["attack_angle"]) for r in rows]),
      "batter_length_ev_corr":corr([(b["swing_length"],b["ev"]) for b in batters]),
      "batter_length_xwoba_corr":corr([(b["swing_length"],b["xwoba"]) for b in batters]),
      "split_half_length_r":corr(half_pairs),"split_half_batters":len(half_pairs),
      "batters_qualified":len(batters),"overall":agg(rows),
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiffs, el coste en fallos de un swing largo no se ve; la longitud mezcla bat speed y selección de lanzamientos (por eso el corte dentro de cuartiles de bat speed). Bateador por ID Statcast (sin nombres en caché). xwOBA de Savant.",
      "method":"BIP 2026 sin sac_bunt con swing_length y EV; tramos 0.5 ft, corto vs largo dentro de cuartiles de bat_speed, correlaciones, bateadores 200+ BIP y split-half alterno de longitud."},
      "bins":bins,"strata":strata,"batters":batters[:25],"batters_shortest":batters[-10:]}
    dest=REPO/"docs/data/mlb_swing_length.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),min(dates),max(dates),dict(excluded))
    print(out["meta"]["corr_length_ev"],out["meta"]["corr_length_xwoba"],out["meta"]["corr_length_bat_speed"],
          out["meta"]["corr_length_attack_angle"],out["meta"]["batter_length_ev_corr"],
          out["meta"]["split_half_length_r"],len(half_pairs),len(batters))
    print(bins); print(strata); print(batters[:5]); print(batters[-5:]); print("->",dest)
if __name__=="__main__": main()
