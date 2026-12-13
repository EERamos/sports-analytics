#!/usr/bin/env python3
"""
Squared-up (proxy): ratio EV/bat speed y su persistencia — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026).
Verificación: bat_speed, launch_speed (EV), release_speed, batter,
player_name (bateador en esta caché BIP), xwOBA, launch_speed_angle.
NO hay flag oficial squared-up ni whiffs: proxy declarado.
Método: ratio = EV/bat_speed al contacto. Proxy squared-up editorial tipo Statcast: EV >= 0.8*(1.23*bat_speed+
0.23*pitch_speed), coeficientes declarados, no etiqueta oficial. Bandas de ratio -> xwOBA,
barrel, HR, EV; estratos de bat_speed y de velocidad del lanzamiento (el
ratio cae mecánicamente con bat_speed alto: se declara); persistencia
split-half por bateador (mitades cronológicas de sus BIP, 50+ por mitad)
del ratio medio y de la tasa proxy; bateadores 200+ BIP.
Límites: BIP-only 2026, condicional a contacto (sin whiff/K/BB); el ratio
mezcla calidad de contacto con velocidad del lanzamiento; xwOBA de Savant.
Uso: python3 mlb/src/mlb_squared_up_proxy.py
Salida: docs/data/mlb_squared_up.json · Solo biblioteca estándar.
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
    return {"n":n,"ratio":round(statistics.mean(r["ratio"] for r in sel),3),
      "ev":round(statistics.mean(r["ev"] for r in sel),2),
      "bat_speed":round(statistics.mean(r["bat_speed"] for r in sel),2),
      "pitch_speed":round(mean("pitch_speed"),2) if mean("pitch_speed") else None,
      "xwoba":mean("xwoba"),"squared_rate":round(statistics.mean(r["squared"] for r in sel),4),
      "barrel_rate":round(statistics.mean(r["barrel"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4),
      "hard_hit_rate":round(statistics.mean(r["ev"]>=95 for r in sel),4)}
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                bs=num(r["bat_speed"]); ev=num(r["launch_speed"]); ps=num(r["release_speed"])
                if bs is None or ev is None or bs<=0: excluded["sin_bat_speed_o_ev"]+=1; continue
                squared=1 if ps is not None and ev>=0.8*(1.23*bs+0.23*ps) else 0
                rows.append({"batter":r["batter"],"name":r["player_name"],"date":r["game_date"],
                  "ev":ev,"bat_speed":bs,"pitch_speed":ps,"ratio":ev/bs,"squared":squared,
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "barrel":1 if r["launch_speed_angle"]=="6" else 0,
                  "hr":1 if r["events"]=="home_run" else 0,"bb_type":r["bb_type"]})
                dates.append(r["game_date"])
    rows.sort(key=lambda r:r["date"])
    bands=[]
    for label,lo,hi in (("Ratio <0.90",0,0.90),("0.90–1.05",0.90,1.05),("1.05–1.15",1.05,1.15),
                        ("1.15–1.25",1.15,1.25),("1.25–1.35",1.25,1.35),("1.35+",1.35,99)):
        sel=[r for r in rows if lo<=r["ratio"]<hi]
        if sel: bands.append({"group":label,**agg(sel)})
    by_bs=[]
    for label,lo,hi in (("Bat <68 mph",0,68),("68–72",68,72),("72–76",72,76),("76–80",76,80),("80+",80,999)):
        sel=[r for r in rows if lo<=r["bat_speed"]<hi]
        if sel: by_bs.append({"group":label,**agg(sel)})
    by_ps=[]
    for label,lo,hi in (("Lanzamiento <85 mph",0,85),("85–90",85,90),("90–94",90,94),("94+",94,999)):
        sel=[r for r in rows if r["pitch_speed"] is not None and lo<=r["pitch_speed"]<hi]
        if sel: by_ps.append({"group":label,**agg(sel)})
    by_bb=[]
    for bb in ("line_drive","fly_ball","ground_ball","popup"):
        sel=[r for r in rows if r["bb_type"]==bb]
        if sel: by_bb.append({"group":bb,**agg(sel)})
    by_batter=defaultdict(list); names={}
    for r in rows: by_batter[r["batter"]].append(r); names[r["batter"]]=r["name"]
    halves=[]
    for bid,sel in by_batter.items():
        if len(sel)<100: continue
        h=len(sel)//2; a,b=sel[:h],sel[h:]
        if len(a)>=50 and len(b)>=50:
            halves.append({"batter":names[bid],"n":len(sel),
              "ratio_1":agg(a)["ratio"],"ratio_2":agg(b)["ratio"],
              "squared_1":agg(a)["squared_rate"],"squared_2":agg(b)["squared_rate"],
              "bat_speed_1":agg(a)["bat_speed"],"bat_speed_2":agg(b)["bat_speed"],
              "ev_1":agg(a)["ev"],"ev_2":agg(b)["ev"]})
    batters=[]
    for bid,sel in by_batter.items():
        if len(sel)>=200: batters.append({"player":names[bid],**agg(sel)})
    batters.sort(key=lambda r:-r["ratio"])
    ratios=sorted(r["ratio"] for r in rows)
    def pctile(p): return round(ratios[min(len(ratios)-1,int(p*len(ratios)))],3)
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip":len(rows),"date_min":min(dates),"date_max":max(dates),"excluded":dict(excluded),
      "overall":agg(rows),"ratio_p25":pctile(0.25),"ratio_median":pctile(0.5),"ratio_p75":pctile(0.75),
      "corr_ratio_bat_speed":corr([(r["ratio"],r["bat_speed"]) for r in rows]),
      "corr_ratio_pitch_speed":corr([(r["ratio"],r["pitch_speed"]) for r in rows]),
      "corr_ratio_xwoba":corr([(r["ratio"],r["xwoba"]) for r in rows]),
      "persistence":{"batters":len(halves),
        "ratio_r":corr([(h["ratio_1"],h["ratio_2"]) for h in halves]),
        "squared_r":corr([(h["squared_1"],h["squared_2"]) for h in halves]),
        "bat_speed_r":corr([(h["bat_speed_1"],h["bat_speed_2"]) for h in halves]),
        "ev_r":corr([(h["ev_1"],h["ev_2"]) for h in halves])},
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiffs. Proxy squared-up editorial EV>=0.8*(1.23*bat_speed+0.23*pitch_speed), coeficientes declarados, no etiqueta oficial de Savant. El ratio cae mecánicamente al subir bat_speed y sube con la velocidad del lanzamiento: estratos incluidos.",
      "method":"BIP 2026 sin sac_bunt con bat_speed y EV; ratio=EV/bat_speed; bandas de ratio/bat_speed/pitch_speed/bb_type; persistencia split-half cronológica por bateador (50+ BIP por mitad); bateadores 200+."},
      "bands":bands,"by_bat_speed":by_bs,"by_pitch_speed":by_ps,"by_bb_type":by_bb,
      "batters":batters}
    dest=REPO/"docs/data/mlb_squared_up.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),min(dates),max(dates),dict(excluded),agg(rows),pctile(0.25),pctile(0.5),pctile(0.75))
    print(bands); print(by_bs); print(by_ps); print(by_bb)
    print(out["meta"]["corr_ratio_bat_speed"],out["meta"]["corr_ratio_pitch_speed"],out["meta"]["corr_ratio_xwoba"],out["meta"]["persistence"])
    print(batters[:8]); print(batters[-5:]); print("->",dest)
if __name__=="__main__": main()
