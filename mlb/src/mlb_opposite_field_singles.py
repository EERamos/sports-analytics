#!/usr/bin/env python3
"""
Sencillo al campo opuesto y spray por conteo — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).

Verificación de campos / pivote: la caché es BIP-only: no hay
lanzamientos tomados ni swings sin contacto, así que el «chase»
(perseguir fuera de zona) es imposible — no existe denominador de
decisiones. Pivote declarado a spray condicional a contacto:
hc_x/hc_y (punto de caída), stand, balls/strikes del conteo en el
contacto, events, bb_type, launch_speed/angle y xwOBA. Ángulo spray
como pieza 51: atan2(hc_x-125.42, 198.27-hc_y); pull_angle >15°
pull, <-15° opuesto (signo según mano).

Método (propio, declarado)
--------------------------
- Sectores pull/centro/opuesto: cuota BIP, sencillo %, hit %, xwOBA,
  EV/ángulo; sencillo opuesto por 100 BIP y su mezcla bb_type.
- Por conteo (0-0, favorable 2-0/3-0/3-1, dos strikes, 3-2, resto):
  cuota opuesto, sencillo opuesto y valor por sector. El conteo es
  el del contacto, no la secuencia completa del turno.
- Por mano y bateadores 250+ BIP: cuota opuesto, sencillos opuestos
  por 100 BIP, xwOBA opuesto; persistencia temporal de cuota opuesto.
Límites: BIP-only 2026, condicional a contacto; hc_x/hc_y es punto
de caída aproximado; una temporada.
Uso: python3 mlb/src/mlb_opposite_field_singles.py
Salida: docs/data/mlb_opposite_field.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def count_group(b,s):
    if (b,s)==(0,0): return "0-0"
    if (b,s) in ((2,0),(3,0),(3,1)): return "Favorable (2-0/3-0/3-1)"
    if (b,s)==(3,2): return "3-2"
    if s==2: return "Dos strikes (sin 3-2)"
    return "Resto"
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"share":round(n/total,4),
      "single_pct":round(statistics.mean(r["event"]=="single" for r in sel),4),
      "hit_pct":round(statistics.mean(r["hit"] for r in sel),4),
      "hr_pct":round(statistics.mean(r["event"]=="home_run" for r in sel),4),
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "ev_mean":round(statistics.mean(r["ev"] for r in sel),1),
      "la_mean":round(statistics.mean(r["la"] for r in sel),1)}
def main():
    rows=[]; excluded=Counter()
    for path in sorted(glob.glob(str(CACHE/"statcast_2026-*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"]!="R": continue
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                hx,hy=fnum(r["hc_x"]),fnum(r["hc_y"])
                ev,la=fnum(r["launch_speed"]),fnum(r["launch_angle"])
                balls,strikes=fnum(r["balls"]),fnum(r["strikes"])
                if None in (hx,hy,ev,la,balls,strikes) or r["stand"] not in ("L","R"):
                    excluded["sin_hc_ev_conteo"]+=1; continue
                angle=math.degrees(math.atan2(hx-125.42,198.27-hy))
                pull_angle=-angle if r["stand"]=="R" else angle
                sector="Pull" if pull_angle>15 else "Opuesto" if pull_angle<-15 else "Centro"
                rows.append({"date":r["game_date"],"batter":r["player_name"],
                  "stand":r["stand"],"sector":sector,"pull_angle":pull_angle,
                  "count":count_group(int(balls),int(strikes)),
                  "balls":int(balls),"strikes":int(strikes),
                  "bb":r["bb_type"],"event":r["events"],"ev":ev,"la":la,
                  "xwoba":fnum(r["estimated_woba_using_speedangle"]),
                  "hit":r["events"] in ("single","double","triple","home_run")})
    total=len(rows)
    sectors=[{"group":s,**summ([r for r in rows if r["sector"]==s],total)}
             for s in ("Pull","Centro","Opuesto")]
    opp=[r for r in rows if r["sector"]=="Opuesto"]
    opp_singles=[r for r in opp if r["event"]=="single"]
    bb_mix=[]
    for bb,label in (("ground_ball","Rodado"),("line_drive","Línea"),
                     ("fly_ball","Fly"),("popup","Popup")):
        sel=[r for r in opp_singles if r["bb"]==bb]
        all_bb=[r for r in opp if r["bb"]==bb]
        bb_mix.append({"group":label,"n":len(sel),
          "share_opp_singles":round(len(sel)/len(opp_singles),4) if opp_singles else None,
          "single_pct_in_opp_bb":round(len(sel)/len(all_bb),4) if all_bb else None,
          "opp_bip":len(all_bb)})
    counts=[]
    for cg in ("0-0","Favorable (2-0/3-0/3-1)","Resto","Dos strikes (sin 3-2)","3-2"):
        sel=[r for r in rows if r["count"]==cg]
        o=[r for r in sel if r["sector"]=="Opuesto"]
        p=[r for r in sel if r["sector"]=="Pull"]
        counts.append({"group":cg,"n":len(sel),
          "opp_share":round(len(o)/len(sel),4),
          "pull_share":round(len(p)/len(sel),4),
          "opp_singles_per100_bip":round(100*sum(r["event"]=="single" for r in o)/len(sel),2),
          "opp_single_pct":round(statistics.mean(r["event"]=="single" for r in o),4),
          "opp_xwoba":summ(o,total)["xwoba"],"pull_xwoba":summ(p,total)["xwoba"],
          "xwoba":summ(sel,total)["xwoba"]})
    by_stand=[]
    for stand,label in (("R","Diestro"),("L","Zurdo")):
        sel=[r for r in rows if r["stand"]==stand]
        for s in ("Pull","Centro","Opuesto"):
            by_stand.append({"group":f"{label} · {s}",
              **summ([r for r in sel if r["sector"]==s],len(sel))})
    # persistencia temporal cuota opuesto
    rows_sorted=sorted(rows,key=lambda r:r["date"])
    median_date=rows_sorted[len(rows_sorted)//2]["date"]
    halves=defaultdict(lambda:{1:[],2:[]})
    for r in rows: halves[r["batter"]][1 if r["date"]<=median_date else 2].append(r)
    pairs=[]
    for sel in halves.values():
        if len(sel[1])>=100 and len(sel[2])>=100:
            pairs.append((statistics.mean(r["sector"]=="Opuesto" for r in sel[1]),
                          statistics.mean(r["sector"]=="Opuesto" for r in sel[2])))
    by_batter=defaultdict(list)
    for r in rows: by_batter[r["batter"]].append(r)
    batters=[]
    for name,sel in by_batter.items():
        if len(sel)<250: continue
        o=[r for r in sel if r["sector"]=="Opuesto"]
        batters.append({"batter":name,"stand":sel[0]["stand"],"bip":len(sel),
          "opp_share":round(len(o)/len(sel),4),
          "opp_singles_per100":round(100*sum(r["event"]=="single" for r in o)/len(sel),2),
          "opp_single_pct":round(statistics.mean(r["event"]=="single" for r in o),4) if o else None,
          "opp_xwoba":summ(o,total)["xwoba"] if o else None,
          "xwoba":summ(sel,total)["xwoba"]})
    batters.sort(key=lambda x:-x["opp_share"])
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP 2026 (solo contacto)",
      "bip":total,"excluded":dict(excluded),
      "opp_bip":len(opp),"opp_share":round(len(opp)/total,4),
      "opp_singles":len(opp_singles),
      "opp_singles_per100_bip":round(100*len(opp_singles)/total,2),
      "all_singles":sum(r["event"]=="single" for r in rows),
      "opp_share_of_singles":round(len(opp_singles)/sum(r["event"]=="single" for r in rows),4),
      "opp_share_persistence_r":corr(pairs),"persistence_batters":len(pairs),
      "median_date":median_date,
      "limit_label":"Pivote declarado: caché BIP-only, sin tomados ni swings fallados: el chase es imposible (sin denominador de decisiones). Spray condicional a contacto (hc_x/hc_y, pull_angle ±15°); conteo = el del contacto. Solo 2026.",
      "method":"Sectores spray por mano, sencillo opuesto por 100 BIP, mezcla bb_type, conteos agrupados, bateadores 250+ BIP y persistencia temporal de cuota opuesto."},
      "sectors":sectors,"opp_single_bb_mix":bb_mix,"by_count":counts,
      "by_stand_sector":by_stand,"batters":batters[:30],
      "batters_lowest_opp":batters[-10:][::-1]}
    dest=REPO/"docs/data/mlb_opposite_field.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("bip",total,dict(excluded));print(sectors);print(bb_mix);print(counts)
    print(by_stand);print("persist",out["meta"]["opp_share_persistence_r"],len(pairs))
    print(batters[:8]);print(batters[-5:]);print("->",dest)
if __name__=="__main__": main()
