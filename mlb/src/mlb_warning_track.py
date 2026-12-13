#!/usr/bin/env python3
"""
Warning track: outs cerca del jonrón por parque — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).
Enlace editorial: pieza de jonrones y parques (docs/jonrones.html).

Verificación de campos: caché trae hit_distance_sc (distancia estimada
Statcast, pies), bb_type, events, launch_speed/angle, home_team,
player_name (bateador), pitcher (id). NO trae nombre de estadio ni
dimensiones de barda: parque = home_team (proxy, como pieza jonrones;
juegos neutrales quedan en el local nominal). «Warning track» es
umbral editorial declarado sobre distancia: fly out de 380+ pies
(sensibilidad 370/390), no una medición de dónde cayó respecto a la
barda de cada parque — por eso la comparación entre parques es de
distribución de distancia, no de «casi jonrón» literal.

Método (propio, declarado)
--------------------------
- Fly balls con distancia: bandas <300/300-349/350-374/375-389/
  390-404/405+ con HR%, out%, hit no-HR%, EV/ángulo medios.
- Percentiles de distancia: HR vs fly out vs hit no-HR.
- Por parque (home_team): flies, HR/100 flies, warning outs (fly out
  380+) por 100 flies, cuota HR entre flies 380+, distancia mediana
  de HR y de fly out; encogido n/(n+200) en cuota HR 380+.
- Bateadores con más warning outs; EV/ángulo en flies 380+.
Límites: BIP-only 2026, condicional a contacto; distancia estimada
por Statcast; parque proxy sin dimensiones/clima/roof; una temporada.
Uso: python3 mlb/src/mlb_warning_track.py
Salida: docs/data/mlb_warning_track.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def pctile(vals,q):
    vals=sorted(vals)
    if not vals: return None
    i=min(len(vals)-1,max(0,int(q*len(vals))))
    return round(vals[i],1)
def profile(sel):
    n=len(sel)
    return {"n":n,"hr_pct":round(statistics.mean(r["hr"] for r in sel),4),
      "out_pct":round(statistics.mean(r["out"] for r in sel),4),
      "hit_non_hr_pct":round(statistics.mean(r["hit_non_hr"] for r in sel),4),
      "ev_mean":round(statistics.mean(r["ev"] for r in sel),1),
      "la_mean":round(statistics.mean(r["la"] for r in sel if r["la"] is not None),1),
      "dist_median":round(statistics.median(r["dist"] for r in sel),1)}
def main():
    flies=[]; bip=0; fly_no_dist=0
    for path in sorted(glob.glob(str(CACHE/"statcast_2026-*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"]!="R" or r["events"]=="sac_bunt": continue
                ev=fnum(r["launch_speed"])
                if ev is None: continue
                bip+=1
                if r["bb_type"]!="fly_ball": continue
                dist=fnum(r["hit_distance_sc"])
                if dist is None: fly_no_dist+=1; continue
                flies.append({"park":r["home_team"],"batter":r["player_name"],
                  "dist":dist,"ev":ev,"la":fnum(r["launch_angle"]),
                  "hr":r["events"]=="home_run",
                  "out":r["events"] in ("field_out","sac_fly","force_out",
                                         "grounded_into_double_play","double_play"),
                  "hit_non_hr":r["events"] in ("single","double","triple"),
                  "event":r["events"]})
    bands=[]
    for lo,hi,label in ((0,300,"Fly <300 ft"),(300,350,"300–349 ft"),
                        (350,375,"350–374 ft"),(375,390,"375–389 ft"),
                        (390,405,"390–404 ft"),(405,10**9,"405+ ft")):
        sel=[r for r in flies if lo<=r["dist"]<hi]
        bands.append({"group":label,"share_of_flies":round(len(sel)/len(flies),4),
                      **profile(sel)})
    dist_groups=[]
    for label,pred in (("Jonrón",lambda r:r["hr"]),
                       ("Fly out",lambda r:r["out"]),
                       ("Hit sin jonrón (fly)",lambda r:r["hit_non_hr"])):
        sel=[r for r in flies if pred(r)]
        dist_groups.append({"group":label,"n":len(sel),
          "p10":pctile([r["dist"] for r in sel],.10),
          "p25":pctile([r["dist"] for r in sel],.25),
          "median":pctile([r["dist"] for r in sel],.50),
          "p75":pctile([r["dist"] for r in sel],.75),
          "p90":pctile([r["dist"] for r in sel],.90),
          "ev_mean":round(statistics.mean(r["ev"] for r in sel),1)})
    sensitivity=[]
    for thr in (370,380,390):
        deep=[r for r in flies if r["dist"]>=thr]
        warn=[r for r in deep if r["out"]]
        sensitivity.append({"group":f"Fly {thr}+ ft","threshold_ft":thr,
          "n":len(deep),"hr_pct":round(statistics.mean(r["hr"] for r in deep),4),
          "warning_outs":len(warn),
          "warning_per_100_flies":round(100*len(warn)/len(flies),2)})
    deep=[r for r in flies if r["dist"]>=380]
    league_hr_deep=statistics.mean(r["hr"] for r in deep)
    parks=[]
    by_park=defaultdict(list)
    for r in flies: by_park[r["park"]].append(r)
    for park,sel in by_park.items():
        d=[r for r in sel if r["dist"]>=380]
        warn=[r for r in d if r["out"]]
        hr=[r for r in sel if r["hr"]]; outs=[r for r in sel if r["out"]]
        raw_hr_deep=statistics.mean(r["hr"] for r in d) if d else None
        shrink=len(d)/(len(d)+200) if d else 0
        parks.append({"park":park,"flies":len(sel),
          "hr":len(hr),"hr_per_100_flies":round(100*len(hr)/len(sel),2),
          "deep_flies_380":len(d),"warning_outs":len(warn),
          "warning_per_100_flies":round(100*len(warn)/len(sel),2),
          "hr_share_deep_pct":round(raw_hr_deep,4) if raw_hr_deep is not None else None,
          "hr_share_deep_shrunk":round(league_hr_deep+shrink*(raw_hr_deep-league_hr_deep),4) if raw_hr_deep is not None else None,
          "hr_dist_median":round(statistics.median(r["dist"] for r in hr),1) if hr else None,
          "fly_out_dist_median":round(statistics.median(r["dist"] for r in outs),1) if outs else None})
    parks.sort(key=lambda x:-x["warning_per_100_flies"])
    bat=defaultdict(list)
    for r in flies: bat[r["batter"]].append(r)
    batters=[]
    for name,sel in bat.items():
        warn=[r for r in sel if r["dist"]>=380 and r["out"]]
        if len(warn)<4: continue
        batters.append({"batter":name,"flies":len(sel),"warning_outs":len(warn),
          "hr":sum(r["hr"] for r in sel),
          "deep_flies_380":sum(r["dist"]>=380 for r in sel),
          "warning_dist_median":round(statistics.median(r["dist"] for r in warn),1)})
    batters.sort(key=lambda x:(-x["warning_outs"],x["batter"]))
    ev_bands=[]
    for lo,hi,label in ((95,100,"Fly 380+ · EV 95–99"),(100,105,"Fly 380+ · EV 100–104"),
                        (105,10**9,"Fly 380+ · EV 105+"),(0,95,"Fly 380+ · EV <95")):
        sel=[r for r in deep if lo<=r["ev"]<hi]
        if sel: ev_bands.append({"group":label,**profile(sel)})
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP 2026 (solo contacto)",
      "bip":bip,"flies_with_dist":len(flies),"flies_no_dist":fly_no_dist,
      "warning_threshold_ft":380,
      "warning_outs":sum(r["dist"]>=380 and r["out"] for r in flies),
      "league_hr_share_deep_pct":round(league_hr_deep,4),
      "limit_label":"Warning track = fly out de 380+ ft (umbral editorial sobre hit_distance_sc estimado; sensibilidad 370/390). Parque = home_team proxy, sin dimensiones de barda/clima/roof: comparación de distribución de distancia, no de cercanía literal a cada barda. BIP-only 2026, condicional a contacto.",
      "method":"Bandas de distancia, percentiles HR/out/hit, parque con encogido n/(n+200), bateadores 4+ warning outs."},
      "bands":bands,"dist_groups":dist_groups,"sensitivity":sensitivity,
      "parks":parks,"batters":batters[:30],"ev_bands_deep":ev_bands}
    dest=REPO/"docs/data/mlb_warning_track.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("bip",bip,"flies",len(flies),"no_dist",fly_no_dist)
    print(bands);print(dist_groups);print(sensitivity)
    print(parks[:6]);print(parks[-6:]);print(batters[:8]);print(ev_bands)
    print("->",dest)
if __name__=="__main__": main()
