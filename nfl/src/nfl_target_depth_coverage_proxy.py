#!/usr/bin/env python3
"""
Profundidad del target x proxy de cobertura — NFL 2022-2026.
Datos: nflverse (CC-BY 4.0): play_by_play + FTN charting + players.
Verificación de campos: pbp trae 372 columnas y FTN 29; NINGUNO trae
cobertura man/zone, shell (Cover 2/3/4) ni separación del receptor
(tracking no abierto). Declarado: la cobertura real NO es observable.
Proxies usados, rotulados como proxy: is_contested_ball de FTN (balón
disputado al llegar, lo más cercano a "marcado", pero es resultado del
lanzamiento, no separación pre-throw), n_defense_box (frente, no
secundaria), n_blitzers, pass_defense_1 acreditado en pbp, y
pass_location (middle contra outside).
Distinto de: tiro profundo (78, bandas de air yards marginales),
targets WR (20) y blitz x presión (150, sin cobertura): aquí la pregunta
es si la profundidad se paga distinto cuando el balón llega disputado.
Método: REG 2022-2026, pass_attempt con receiver y air_yards, join FTN.
Bandas de profundidad: detrás (<0), corto 0-9, intermedio 10-19,
profundo 20+. EPA/comp/INT/TD/CPOE por banda x disputado, banda x caja,
banda x ubicación; cuota disputada por banda; receptores 250+ targets
(cuota profunda, cuota disputada en profundo, EPA/target profundo).
Límites: proxy disputado endógeno (un mal pase crea disputa); caja no es
cobertura; selección situacional; 2026 en curso; sin separación.
Uso: python3 nfl/src/nfl_target_depth_coverage_proxy.py
Salida: docs/data/nfl_target_depth_coverage.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    cpoe=[r["cpoe"] for r in sel if r["cpoe"] is not None]
    return {"n":n,"epa":round(statistics.mean(r["epa"] for r in sel),3),
      "comp_pct":round(statistics.mean(r["complete"] for r in sel),4),
      "int_pct":round(statistics.mean(r["int"] for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4),
      "contested_pct":round(statistics.mean(r["contested"] for r in sel),4),
      "defended_pct":round(statistics.mean(r["defended"] for r in sel),4),
      "cpoe":round(statistics.mean(cpoe),2) if cpoe else None,
      "success_pct":round(statistics.mean(r["epa"]>0 for r in sel),4)}
def depth_band(air):
    return "Detrás de línea (<0)" if air<0 else "Corto (0–9)" if air<10 else \
           "Intermedio (10–19)" if air<20 else "Profundo (20+)"
BANDS=["Detrás de línea (<0)","Corto (0–9)","Intermedio (10–19)","Profundo (20+)"]
def main():
    pos={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"): pos[r["gsis_id"]]=r.get("position_group") or "?"
    rows=[]; excluded=Counter()
    for year in range(2022,2027):
        ftn={}
        for r in csv.DictReader(open(CACHE/f"ftn_charting_{year}.csv",encoding="utf-8")):
            ftn[(r["nflverse_game_id"],r["nflverse_play_id"])]=r
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["pass_attempt"]!="1": continue
                air=fnum(r["air_yards"]); epa=fnum(r["epa"])
                if air is None or epa is None or not r["receiver_player_id"]:
                    excluded["sin_air_receiver_epa"]+=1; continue
                fr=ftn.get((r["game_id"],r["play_id"]))
                if fr is None: excluded["sin_ftn"]+=1; continue
                box=fnum(fr["n_defense_box"]); blitz=fnum(fr["n_blitzers"])
                rows.append({"year":year,"receiver":r["receiver_player_name"],
                  "pos":pos.get(r["receiver_player_id"],"?"),
                  "band":depth_band(air),"air":air,"epa":epa,"cpoe":fnum(r["cpoe"]),
                  "complete":1 if r["complete_pass"]=="1" else 0,
                  "int":1 if r["interception"]=="1" else 0,
                  "td":1 if r["pass_touchdown"]=="1" else 0,
                  "contested":1 if fr["is_contested_ball"]=="TRUE" else 0,
                  "catchable":1 if fr["is_catchable_ball"]=="TRUE" else 0,
                  "defended":1 if r["pass_defense_1_player_id"] else 0,
                  "box":"Caja ligera (≤6)" if box is not None and box<=6 else
                        "Caja estándar (7)" if box==7 else
                        "Caja pesada (8+)" if box is not None else "Sin caja",
                  "blitz":"Blitz" if blitz and blitz>=1 else "Sin blitz",
                  "loc":"Middle" if r["pass_location"]=="middle" else
                        "Outside" if r["pass_location"] in ("left","right") else "Sin ubicación"})
    def cross(k1,order1,k2,order2,min_n=100):
        out=[]
        for a in order1:
            for b in order2:
                sel=[r for r in rows if r[k1]==a and r[k2]==b]
                if len(sel)>=min_n:
                    out.append({"group":f"{a} · {b}",k1:a,k2:b,**agg(sel)})
        return out
    by_band=[{"group":b,**agg([r for r in rows if r["band"]==b])} for b in BANDS]
    depth_contested=[]
    for b in BANDS:
        for label,val in (("Libre (proxy)",0),("Disputado (proxy)",1)):
            sel=[r for r in rows if r["band"]==b and r["contested"]==val]
            depth_contested.append({"group":f"{b} · {label}","band":b,"contested":label,**agg(sel)})
    receivers=[]
    mp=defaultdict(list)
    for r in rows:
        if r["receiver"]: mp[r["receiver"]].append(r)
    for name,sel in mp.items():
        deep=[r for r in sel if r["band"]=="Profundo (20+)"]
        if len(sel)>=250 and len(deep)>=40:
            receivers.append({"name":name,"pos":sel[0]["pos"],"n":len(sel),
              "deep_share":round(len(deep)/len(sel),4),
              "deep_contested_pct":round(statistics.mean(r["contested"] for r in deep),4),
              "deep_epa":round(statistics.mean(r["epa"] for r in deep),3),
              "epa_target":round(statistics.mean(r["epa"] for r in sel),3),
              "adot":round(statistics.mean(r["air"] for r in sel),1)})
    receivers.sort(key=lambda x:-x["deep_epa"])
    out={"meta":{"source":"nflverse (CC-BY 4.0): play_by_play + FTN charting 2022-2026; EPA/CPOE nflfastR",
        "targets":len(rows),"excluded":dict(excluded),"overall":agg(rows),
        "coverage_fields":"pbp 372 columnas y FTN 29: sin man/zone, sin shell, sin separación; proxies disputado/caja/blitz/ubicación",
        "limit_label":"Cobertura y separación NO observables: disputado es proxy endógeno del resultado; caja es frente, no secundaria; 2026 en curso."},
      "by_band":by_band,"depth_x_contested":depth_contested,
      "depth_x_box":cross("band",BANDS,"box",["Caja ligera (≤6)","Caja estándar (7)","Caja pesada (8+)"]),
      "depth_x_loc":cross("band",BANDS,"loc",["Middle","Outside"]),
      "depth_x_blitz":cross("band",BANDS,"blitz",["Sin blitz","Blitz"]),
      "receivers":receivers}
    dest=REPO/"docs/data/nfl_target_depth_coverage.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_band","depth_x_contested","depth_x_box","depth_x_loc","depth_x_blitz"):
        print(k,out[k])
    print("receivers top",receivers[:5]); print("receivers bottom",receivers[-3:])
if __name__=="__main__": main()
