#!/usr/bin/env python3
"""
Dobles por sector de spray — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026). Triples/
velocidad de corredor imposibles sin sprint speed en caché: pivote a
dobles por spray, declarado.
Verificación: hc_x/hc_y, stand, events, bb_type, launch_speed/angle,
hit_distance_sc, estimated_woba verificados en caché BIP. Ángulo spray
como piezas 51/99: atan2(hc_x-125.42, 198.27-hc_y); pull_angle positivo
hacia el lado de pull según mano (R: -ángulo, L: +ángulo).
Método: BIP sin sac_bunt con hc_x/hc_y. Sectores pull (>15°), centro
(-15..15°), opuesto (<-15°) y bandas finas de pull_angle. Doble/triple/
XBH/hit por BIP, EV, ángulo, distancia, xwOBA. Cruces: mano, bb_type,
EV 95+ vs <95 dentro de sector, distancia por bandas. Bateadores 250+
BIP por tasa de dobles y persistencia split-half cronológica de la tasa
de dobles y de la cuota pull.
Límites: BIP-only 2026, condicional a contacto (dobles por BIP, no por
PA); hc_x/hc_y es punto de caída aproximado; parque/defensa no ajustados
(los dobles dependen de huecos y muros); una temporada.
Uso: python3 mlb/src/mlb_doubles_spray.py
Salida: docs/data/mlb_doubles_spray.json · Solo biblioteca estándar.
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
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    dist=[r["dist"] for r in sel if r["dist"] is not None]
    return {"n":n,"share":None,
      "double_rate":round(statistics.mean(r["double"] for r in sel),4),
      "triple_rate":round(statistics.mean(r["triple"] for r in sel),4),
      "xbh_rate":round(statistics.mean(r["xbh"] for r in sel),4),
      "hit_rate":round(statistics.mean(r["hit"] for r in sel),4),
      "ev":round(statistics.mean(r["ev"] for r in sel if r["ev"] is not None),2) if any(r["ev"] is not None for r in sel) else None,
      "la":round(statistics.mean(r["la"] for r in sel if r["la"] is not None),2) if any(r["la"] is not None for r in sel) else None,
      "dist":round(statistics.mean(dist),1) if dist else None,
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "pull_angle_mean":round(statistics.mean(r["pull_angle"] for r in sel),1)}
def sector(pa):
    return "Pull (>15°)" if pa>15 else "Opuesto (<-15°)" if pa<-15 else "Centro (-15° a 15°)"
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                hx,hy=num(r["hc_x"]),num(r["hc_y"])
                if hx is None or hy is None: excluded["sin_hc"]+=1; continue
                angle=math.degrees(math.atan2(hx-125.42,198.27-hy))
                pa=-angle if r["stand"]=="R" else angle
                e=r["events"]
                rows.append({"batter":r["batter"],"name":r["player_name"],"date":r["game_date"],
                  "stand":r["stand"],"bb_type":r["bb_type"] or "sin_dato",
                  "pull_angle":pa,"sector":sector(pa),
                  "ev":num(r["launch_speed"]),"la":num(r["launch_angle"]),
                  "dist":num(r["hit_distance_sc"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "double":1 if e=="double" else 0,"triple":1 if e=="triple" else 0,
                  "xbh":1 if e in ("double","triple","home_run") else 0,
                  "hit":1 if e in ("single","double","triple","home_run") else 0})
                dates.append(r["game_date"])
    rows.sort(key=lambda r:r["date"]); total=len(rows)
    def with_share(sel):
        a=agg(sel); a["share"]=round(len(sel)/total,4) if total else None; return a
    sectors=[{"group":s,**with_share([r for r in rows if r["sector"]==s])}
             for s in ("Pull (>15°)","Centro (-15° a 15°)","Opuesto (<-15°)")]
    fine=[]
    for label,lo,hi in (("Opuesto extremo (<-30°)",-999,-30),("Opuesto -30° a -15°",-30,-15),
                        ("Centro-opuesto -15° a 0°",-15,0),("Centro-pull 0° a 15°",0,15),
                        ("Pull 15° a 30°",15,30),("Pull extremo (30°+)",30,999)):
        sel=[r for r in rows if lo<=r["pull_angle"]<hi]
        if sel: fine.append({"group":label,**with_share(sel)})
    by_stand=[]
    for stand in ("R","L"):
        for s in ("Pull (>15°)","Centro (-15° a 15°)","Opuesto (<-15°)"):
            sel=[r for r in rows if r["stand"]==stand and r["sector"]==s]
            if sel: by_stand.append({"group":f"{'Derecho' if stand=='R' else 'Zurdo'} · {s}",**with_share(sel)})
    by_bb=[]
    for bb in ("line_drive","fly_ball","ground_ball","popup"):
        for s in ("Pull (>15°)","Centro (-15° a 15°)","Opuesto (<-15°)"):
            sel=[r for r in rows if r["bb_type"]==bb and r["sector"]==s]
            if len(sel)>=200: by_bb.append({"group":f"{bb} · {s}",**with_share(sel)})
    by_ev=[]
    for label,pred in (("EV 95+",lambda r:r["ev"] is not None and r["ev"]>=95),
                       ("EV <95",lambda r:r["ev"] is not None and r["ev"]<95)):
        for s in ("Pull (>15°)","Centro (-15° a 15°)","Opuesto (<-15°)"):
            sel=[r for r in rows if pred(r) and r["sector"]==s]
            if sel: by_ev.append({"group":f"{label} · {s}",**with_share(sel)})
    by_batter=defaultdict(list); names={}
    for r in rows: by_batter[r["batter"]].append(r); names[r["batter"]]=r["name"]
    halves=[]
    for bid,sel in by_batter.items():
        if len(sel)>=200:
            h=len(sel)//2; a,b=sel[:h],sel[h:]
            if len(a)>=100 and len(b)>=100:
                halves.append({"batter":names[bid],"n":len(sel),
                  "double_1":agg(a)["double_rate"],"double_2":agg(b)["double_rate"],
                  "pull_1":round(statistics.mean(r["sector"].startswith("Pull") for r in a),4),
                  "pull_2":round(statistics.mean(r["sector"].startswith("Pull") for r in b),4)})
    batters=[]
    for bid,sel in by_batter.items():
        if len(sel)<250: continue
        batters.append({"player":names[bid],**agg(sel),
          "pull_share":round(statistics.mean(r["sector"].startswith("Pull") for r in sel),4),
          "oppo_share":round(statistics.mean(r["sector"].startswith("Opuesto") for r in sel),4)})
    batters.sort(key=lambda r:-r["double_rate"])
    overall=with_share(rows)
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip":total,"date_min":min(dates),"date_max":max(dates),"excluded":dict(excluded),
      "overall":overall,
      "doubles":sum(r["double"] for r in rows),"triples":sum(r["triple"] for r in rows),
      "persistence":{"batters":len(halves),
        "double_r":corr([(h["double_1"],h["double_2"]) for h in halves]),
        "pull_share_r":corr([(h["pull_1"],h["pull_2"]) for h in halves])},
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): dobles por bola en juego, no por aparición al plato. hc_x/hc_y es punto de caída aproximado. Sin ajuste por parque/defensa. Triples/velocidad de corredor imposibles sin sprint speed: pivote declarado.",
      "method":"BIP 2026 sin sac_bunt con hc_x/hc_y; pull_angle según mano (sectores ±15° y bandas finas); doble/triple/XBH/hit por BIP; cruces mano, bb_type y EV; persistencia split-half por bateador."},
      "sectors":sectors,"fine_bands":fine,"by_stand":by_stand,"by_bb_type":by_bb,
      "by_ev_sector":by_ev,"batters":batters}
    dest=REPO/"docs/data/mlb_doubles_spray.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,min(dates),max(dates),dict(excluded),overall)
    print(sectors); print(fine); print(by_stand); print(by_ev); print(out["meta"]["persistence"])
    print(batters[:5]); print("->",dest)
if __name__=="__main__": main()
