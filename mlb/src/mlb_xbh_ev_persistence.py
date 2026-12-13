#!/usr/bin/env python3
"""
Extra-base hits por banda de EV y persistencia — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026).
Verificación: events (single/double/triple/home_run), launch_speed (EV),
launch_angle, batter, xwOBA verificados en caché BIP.
Método: XBH = doble+triple+jonrón por BIP. Bandas de EV (<80...110+) ->
XBH%, HR%, 2B/3B%, hit%, xwOBA, ángulo medio. Persistencia split-half
cronológica por bateador (100+ BIP/mitad): XBH% total, XBH% dentro de
bandas gruesas de EV (95+ y <95, 50+ BIP de banda/mitad), EV media y
cuota hard-hit como contraste. Bateadores 250+ BIP por XBH% y por XBH%
en contacto duro (95+).
Límites: BIP-only 2026, condicional a contacto (sin K/BB/whiff: XBH por
BIP no es XBH por PA); una temporada, split-half dentro de 2026; parque y
defensa no ajustados (triples sensibles); xwOBA de Savant.
Uso: python3 mlb/src/mlb_xbh_ev_persistence.py
Salida: docs/data/mlb_xbh_ev.json · Solo biblioteca estándar.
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
    la=[r["la"] for r in sel if r["la"] is not None]
    return {"n":n,"ev":round(statistics.mean(r["ev"] for r in sel),2),
      "xbh_rate":round(statistics.mean(r["xbh"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4),
      "double_rate":round(statistics.mean(r["double"] for r in sel),4),
      "triple_rate":round(statistics.mean(r["triple"] for r in sel),4),
      "hit_rate":round(statistics.mean(r["hit"] for r in sel),4),
      "hard_hit_rate":round(statistics.mean(r["ev"]>=95 for r in sel),4),
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "la":round(statistics.mean(la),2) if la else None}
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                ev=num(r["launch_speed"])
                if ev is None: excluded["sin_ev"]+=1; continue
                e=r["events"]
                rows.append({"batter":r["batter"],"name":r["player_name"],"date":r["game_date"],
                  "ev":ev,"la":num(r["launch_angle"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "xbh":1 if e in ("double","triple","home_run") else 0,
                  "hr":1 if e=="home_run" else 0,"double":1 if e=="double" else 0,
                  "triple":1 if e=="triple" else 0,
                  "hit":1 if e in ("single","double","triple","home_run") else 0})
                dates.append(r["game_date"])
    rows.sort(key=lambda r:r["date"])
    bands=[]
    for label,lo,hi in (("EV <80",0,80),("80–85",80,85),("85–90",85,90),("90–95",90,95),
                        ("95–100",95,100),("100–105",100,105),("105–110",105,110),("110+",110,999)):
        sel=[r for r in rows if lo<=r["ev"]<hi]
        if sel: bands.append({"group":label,**agg(sel)})
    by_la=[]
    for label,lo,hi in (("Ángulo <10°",-999,10),("10–25°",10,25),("25–35°",25,35),("35°+",35,999)):
        sel=[r for r in rows if r["ev"]>=95 and r["la"] is not None and lo<=r["la"]<hi]
        if sel: by_la.append({"group":f"95+ mph · {label}",**agg(sel)})
    by_batter=defaultdict(list); names={}
    for r in rows: by_batter[r["batter"]].append(r); names[r["batter"]]=r["name"]
    halves=[]; halves_hard=[]; halves_soft=[]
    for bid,sel in by_batter.items():
        if len(sel)>=200:
            h=len(sel)//2; a,b=sel[:h],sel[h:]
            if len(a)>=100 and len(b)>=100:
                halves.append({"batter":names[bid],"n":len(sel),
                  "xbh_1":agg(a)["xbh_rate"],"xbh_2":agg(b)["xbh_rate"],
                  "ev_1":agg(a)["ev"],"ev_2":agg(b)["ev"],
                  "hard_1":agg(a)["hard_hit_rate"],"hard_2":agg(b)["hard_hit_rate"],
                  "hr_1":agg(a)["hr_rate"],"hr_2":agg(b)["hr_rate"]})
        for store,pred in ((halves_hard,lambda r:r["ev"]>=95),(halves_soft,lambda r:r["ev"]<95)):
            sub=[r for r in sel if pred(r)]
            if len(sub)>=100:
                h=len(sub)//2; a,b=sub[:h],sub[h:]
                if len(a)>=50 and len(b)>=50:
                    store.append({"batter":names[bid],"n":len(sub),
                      "xbh_1":agg(a)["xbh_rate"],"xbh_2":agg(b)["xbh_rate"]})
    batters=[]
    for bid,sel in by_batter.items():
        if len(sel)<250: continue
        hard=[r for r in sel if r["ev"]>=95]
        batters.append({"player":names[bid],**agg(sel),
          "hard_n":len(hard),"xbh_hard_rate":agg(hard)["xbh_rate"] if hard else None})
    batters.sort(key=lambda r:-r["xbh_rate"])
    overall=agg(rows)
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip":len(rows),"date_min":min(dates),"date_max":max(dates),"excluded":dict(excluded),
      "overall":overall,
      "persistence":{"batters":len(halves),
        "xbh_r":corr([(h["xbh_1"],h["xbh_2"]) for h in halves]),
        "hr_r":corr([(h["hr_1"],h["hr_2"]) for h in halves]),
        "ev_r":corr([(h["ev_1"],h["ev_2"]) for h in halves]),
        "hard_hit_r":corr([(h["hard_1"],h["hard_2"]) for h in halves]),
        "xbh_hard_batters":len(halves_hard),
        "xbh_hard_r":corr([(h["xbh_1"],h["xbh_2"]) for h in halves_hard]),
        "xbh_soft_batters":len(halves_soft),
        "xbh_soft_r":corr([(h["xbh_1"],h["xbh_2"]) for h in halves_soft])},
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): XBH por bola en juego, no por aparición al plato (sin K/BB/whiff). Split-half dentro de una temporada. Sin ajuste por parque/defensa; triples sensibles al parque.",
      "method":"BIP 2026 sin sac_bunt con EV; XBH=doble+triple+jonrón; bandas EV y ángulo en 95+; persistencia split-half cronológica por bateador (100+ BIP/mitad; dentro de banda 95+/<95 con 50+ por mitad); bateadores 250+."},
      "bands":bands,"by_angle_hard":by_la,"batters":batters}
    dest=REPO/"docs/data/mlb_xbh_ev.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),min(dates),max(dates),dict(excluded),overall)
    print(bands); print(by_la); print(out["meta"]["persistence"])
    print(batters[:8]); print(batters[-5:]); print("->",dest)
if __name__=="__main__": main()
