#!/usr/bin/env python3
"""
Fly jalado (pulled fly ball): valor y persistencia — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).

Verificación de campos: caché trae hc_x/hc_y, stand, bb_type
(fly_ball/line_drive/ground_ball/popup), launch_speed/angle, events,
xwOBA de contacto, batter/pitcher, game_date. Ángulo spray como pieza
51: atan2(hc_x-125.42, 198.27-hc_y); pull_angle>15° = jalado (diestro
hacia izquierdo, zurdo hacia derecho). NO hay ponches/tomados ni
temporadas previas: condicional a contacto, persistencia dentro de
2026. Hard-hit por conteo ya era otra pieza; aquí fly jalado.

Método (propio, declarado)
--------------------------
- Fly ball (bb_type) con hc/stand: sector jalado/centro/opuesto
  (pull_angle >15 / -15..15 / <-15): cuota, xwOBA, HR%, EV, ángulo.
  Sensibilidad: umbral pull>0° y fly+línea.
- Persistencia cuota jalada entre flies: mitades temporales (40+
  flies/mitad), split alterno mismos bateadores, mes a mes (20+),
  quintiles mitad1->mitad2; contra cuota fly/BIP y EV como referencia.
- Lanzadores 60+ flies permitidos/mitad: cuota jalada permitida.
  Nombres desde pitch_arsenal_2026.csv (como piezas previas).
- Bateadores 80+ flies: cuota jalada, HR en jalados, mitades.
Límites: BIP-only 2026, condicional a contacto; spray desde hc_x/hc_y
aproximación estándar; xwOBA Statcast; una temporada.
Uso: python3 mlb/src/mlb_pulled_fly_persistence.py
Salida: docs/data/mlb_pulled_fly.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr_slope(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    sxx=sum((x-mx)**2 for x in xs); syy=sum((y-my)**2 for y in ys)
    sxy=sum((x-mx)*(y-my) for x,y in pairs)
    return (round(sxy/math.sqrt(sxx*syy),3) if sxx and syy else None,
            round(sxy/sxx,3) if sxx else None)
def sector(pa): return "Jalado" if pa>15 else "Opuesto" if pa<-15 else "Centro"
def profile(sel):
    n=len(sel); xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"pulled_share":round(statistics.mean(r["pulled"] for r in sel),4) if n else None,
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "hr_pct":round(statistics.mean(r["hr"] for r in sel),4) if n else None,
      "ev_mean":round(statistics.mean(r["ev"] for r in sel),1) if n else None}
def main():
    rows=[]; bb_counts=Counter(); bip=0
    for path in sorted(glob.glob(str(CACHE/"statcast_2026-*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"]!="R" or r["events"]=="sac_bunt": continue
                ev=fnum(r["launch_speed"])
                if ev is None: continue
                bip+=1; bb_counts[r["bb_type"]]+=1
                hx,hy=fnum(r["hc_x"]),fnum(r["hc_y"])
                if None in (hx,hy) or r["stand"] not in "LR": continue
                angle=math.degrees(math.atan2(hx-125.42,198.27-hy))
                pa=-angle if r["stand"]=="R" else angle
                rows.append({"date":r["game_date"],"bb":r["bb_type"],"stand":r["stand"],
                  "pull_angle":pa,"sector":sector(pa),"pulled":pa>15,"ev":ev,
                  "la":fnum(r["launch_angle"]),"xwoba":fnum(r["estimated_woba_using_speedangle"]),
                  "hr":r["events"]=="home_run","batter":r["player_name"],
                  "batter_id":r["batter"],"pitcher":r["pitcher"]})
    rows.sort(key=lambda r:r["date"])
    flies=[r for r in rows if r["bb"]=="fly_ball"]
    median_date=rows[len(rows)//2]["date"]
    for r in rows:
        r["half"]=1 if r["date"]<=median_date else 2; r["month"]=r["date"][:7]
    by_sector=[]
    for s in ("Jalado","Centro","Opuesto"):
        sel=[r for r in flies if r["sector"]==s]
        p=profile(sel)
        by_sector.append({"group":f"Fly {s.lower()}","sector":s,
          "share_of_flies":round(len(sel)/len(flies),4),**p,
          "la_mean":round(statistics.mean(r["la"] for r in sel if r["la"] is not None),1)})
    by_stand=[]
    for stand,label in (("R","Diestro"),("L","Zurdo")):
        for s in ("Jalado","Centro","Opuesto"):
            sel=[r for r in flies if r["stand"]==stand and r["sector"]==s]
            by_stand.append({"group":f"{label} · {s.lower()}","stand":label,"sector":s,
              "share":round(len(sel)/max(1,sum(1 for r in flies if r["stand"]==stand)),4),**profile(sel)})
    # sensibilidad
    fly_ld=[r for r in rows if r["bb"] in ("fly_ball","line_drive")]
    sensitivity=[
      {"group":"Fly · pull>15° (principal)","n":len(flies),
       "pulled_share":round(statistics.mean(r["pulled"] for r in flies),4)},
      {"group":"Fly · pull>0°","n":len(flies),
       "pulled_share":round(statistics.mean(r["pull_angle"]>0 for r in flies),4)},
      {"group":"Fly+línea · pull>15°","n":len(fly_ld),
       "pulled_share":round(statistics.mean(r["pulled"] for r in fly_ld),4)}]
    # persistencia bateador (flies)
    by_batter=defaultdict(lambda:{1:[],2:[],"even":[],"odd":[]})
    counters=defaultdict(int)
    fly_by_batter_all=defaultdict(list)
    for r in flies:
        by_batter[r["batter"]][r["half"]].append(r)
        by_batter[r["batter"]]["even" if counters[r["batter"]]%2==0 else "odd"].append(r)
        counters[r["batter"]]+=1; fly_by_batter_all[r["batter"]].append(r)
    bip_by_batter=defaultdict(lambda:{1:[],2:[]})
    for r in rows: bip_by_batter[r["batter"]][r["half"]].append(r)
    profs=[]
    for name,d in by_batter.items():
        if len(d[1])>=40 and len(d[2])>=40:
            profs.append((name,profile(d[1]),profile(d[2]),profile(d["even"]),profile(d["odd"])))
    temporal={m:dict(zip(("r","slope"),corr_slope([(a[m],b[m]) for _,a,b,_,_ in profs])))
              for m in ("pulled_share","xwoba","ev_mean","hr_pct")}
    alternating={m:dict(zip(("r","slope"),corr_slope([(e[m],o[m]) for _,_,_,e,o in profs])))
                 for m in ("pulled_share","xwoba","ev_mean")}
    # referencia: cuota fly/BIP y EV en BIP, mismos bateadores
    ref_pairs_fly=[]; ref_pairs_ev=[]
    for name,_,_,_,_ in profs:
        a,b=bip_by_batter[name][1],bip_by_batter[name][2]
        if len(a)>=100 and len(b)>=100:
            ref_pairs_fly.append((statistics.mean(r["bb"]=="fly_ball" for r in a),
                                  statistics.mean(r["bb"]=="fly_ball" for r in b)))
            ref_pairs_ev.append((statistics.mean(r["ev"] for r in a),
                                 statistics.mean(r["ev"] for r in b)))
    ordered=sorted(profs,key=lambda x:x[1]["pulled_share"])
    quintiles=[]
    for i in range(5):
        chunk=ordered[i*len(ordered)//5:(i+1)*len(ordered)//5]
        quintiles.append({"group":f"Q{i+1} jalado mitad 1","n":len(chunk),
          "pulled_h1":round(statistics.mean(a["pulled_share"] for _,a,_,_,_ in chunk),4),
          "pulled_h2":round(statistics.mean(b["pulled_share"] for _,_,b,_,_ in chunk),4),
          "xwoba_h2":round(statistics.mean(b["xwoba"] for _,_,b,_,_ in chunk),3)})
    # mes a mes
    by_bm=defaultdict(list)
    for r in flies: by_bm[(r["batter"],r["month"])].append(r)
    months=["2026-04","2026-05","2026-06","2026-07","2026-08","2026-09"]
    month_pairs=[]
    for (name,month),sel in by_bm.items():
        i=months.index(month) if month in months else -1
        if i<0 or i+1>=len(months): continue
        nxt=by_bm.get((name,months[i+1]),[])
        if len(sel)>=20 and len(nxt)>=20:
            month_pairs.append((profile(sel)["pulled_share"],profile(nxt)["pulled_share"]))
    # lanzadores
    names={}
    arsenal=CACHE/"pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal,encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last,_,first=(r.get("last_name, first_name") or "").partition(", ")
                names[r["player_id"]]=(f"{first} {last}".strip(),r.get("team_name_alt","?"))
    by_pitcher=defaultdict(lambda:{1:[],2:[]})
    for r in flies: by_pitcher[r["pitcher"]][r["half"]].append(r)
    p_profs=[(pid,profile(d[1]),profile(d[2])) for pid,d in by_pitcher.items()
             if len(d[1])>=60 and len(d[2])>=60]
    pitcher_persist=dict(zip(("r","slope"),corr_slope([(a["pulled_share"],b["pulled_share"]) for _,a,b in p_profs])))
    pitchers=[]
    for pid,a,b in p_profs:
        name,team=names.get(pid,(f"id {pid}","?"))
        pitchers.append({"pitcher":name,"team":team,"flies_h1":a["n"],"flies_h2":b["n"],
          "pulled_allowed_h1":a["pulled_share"],"pulled_allowed_h2":b["pulled_share"],
          "xwoba_h2":b["xwoba"]})
    pitchers.sort(key=lambda x:-x["pulled_allowed_h2"])
    batters=[]
    for name,sel in fly_by_batter_all.items():
        if len(sel)<80: continue
        pulled=[r for r in sel if r["pulled"]]
        d=by_batter[name]
        batters.append({"batter":name,"stand":sel[0]["stand"],"flies":len(sel),
          "pulled_share":round(len(pulled)/len(sel),4),
          "pulled_hr":sum(r["hr"] for r in pulled),
          "pulled_xwoba":profile(pulled)["xwoba"],
          "pulled_h1":profile(d[1])["pulled_share"] if d[1] else None,
          "pulled_h2":profile(d[2])["pulled_share"] if d[2] else None})
    batters.sort(key=lambda x:-x["pulled_share"])
    out={"meta":{"source":"Baseball Savant / Statcast 2026, caché BIP (solo contacto)",
      "bip_with_ev":bip,"rows_with_spray":len(rows),"flies":len(flies),
      "bb_counts":dict(bb_counts),"median_date":median_date,
      "first_date":rows[0]["date"],"last_date":rows[-1]["date"],
      "limit_label":"Condicional a contacto (BIP-only, sin ponches/tomados); solo 2026; spray desde hc_x/hc_y aproximación estándar (pieza 51); xwOBA Statcast.",
      "method":"Fly jalado pull_angle>15°; valor por sector; persistencia temporal/alterna/mensual 40+ flies por mitad; lanzadores 60+."},
      "by_sector":by_sector,"by_stand":by_stand,"sensitivity":sensitivity,
      "temporal":{"batters":len(profs),"metrics":temporal},
      "alternating":{"batters":len(profs),"metrics":alternating},
      "reference":{"fly_share_bip":dict(zip(("r","slope"),corr_slope(ref_pairs_fly))),
                   "ev_bip":dict(zip(("r","slope"),corr_slope(ref_pairs_ev))),
                   "batters":len(ref_pairs_fly)},
      "quintiles":quintiles,
      "monthly":{"pairs":len(month_pairs),
                 "pulled_share":dict(zip(("r","slope"),corr_slope(month_pairs)))},
      "pitchers_persistence":{"pitchers":len(p_profs),"pulled_share":pitcher_persist},
      "pitchers":pitchers[:30],"batters":batters}
    dest=REPO/"docs/data/mlb_pulled_fly.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("bip",bip,"flies",len(flies),bb_counts,"median",median_date)
    print(by_sector);print(by_stand);print(sensitivity)
    print("temporal",len(profs),temporal);print("alt",alternating)
    print("ref",out["reference"]);print(quintiles);print(out["monthly"],out["pitchers_persistence"])
    print(batters[:8]);print(batters[-5:]);print(pitchers[:5]);print("->",dest)
if __name__=="__main__": main()
