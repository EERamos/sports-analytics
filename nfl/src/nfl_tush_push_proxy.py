#!/usr/bin/env python3
"""
Tush push (proxy) y carrera de corto yardaje — NFL 2022-2026.
Datos: nflverse pbp (CC-BY 4.0) + FTN charting 2022-2026. EPA nflfastR.
Verificación: FTN trae is_qb_sneak, qb_location (U/S/P), n_offense_backfield
y n_defense_box; pbp trae down, ydstogo, yardline_100, goal_to_go, epa,
first_down, touchdown. NO hay personnel ni empujadores observados: el
"tush push" no se puede identificar directamente, solo un proxy rotulado.
La pieza goal-line ya cubrió dentro de la 3: esta es corto yardaje en todo
el campo (3ª/4ª y 1-2).
Método: REG 2022-2026 con FTN, down 3/4, ydstogo 1-2, run/pass sin
kneel/spike. Categorías: proxy tush push = sneak + under center (U) +
backfield>=2; sneak resto; carrera sin sneak; pase. Conversión =
first_down o touchdown. Cruces: ydstogo 1 vs 2, down, zona (goal<=2,
roja, abierto), año, box defensivo en sneaks, equipos (sneak 20+).
Límites: proxy sin personnel/empujadores (un sneak U con 2 atrás no prueba
empuje); selección situacional (quien hace sneak elige cuándo); EPA modelo;
2026 en curso.
Uso: python3 nfl/src/nfl_tush_push_proxy.py
Salida: docs/data/nfl_tush_push.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def summarise(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"epa":round(statistics.mean(r["epa"] for r in sel),3),
      "conv_pct":round(statistics.mean(r["conv"] for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4),
      "success_pct":round(statistics.mean(r["epa"]>0 for r in sel),4),
      "stuff_pct":round(statistics.mean(r["yards"]<=0 for r in sel),4),
      "turnover_pct":round(statistics.mean(r["to"] for r in sel),4),
      "yards_mean":round(statistics.mean(r["yards"] for r in sel),2)}
def main():
    ftn={}
    for year in range(2022,2027):
        with open(CACHE/f"ftn_charting_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ftn[(r["nflverse_game_id"],r["nflverse_play_id"])]=r
    plays=[]; sneak_forms=Counter()
    for year in range(2022,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG": continue
                if r["down"] not in ("3","4") or r["ydstogo"] not in ("1","2"): continue
                if r["play_type"] not in ("run","pass"): continue
                if r["qb_kneel"]=="1" or r["qb_spike"]=="1": continue
                epa=fnum(r["epa"]); yl=fnum(r["yardline_100"])
                if epa is None or yl is None: continue
                fr=ftn.get((r["game_id"],r["play_id"]))
                if not fr: continue
                sneak=fr.get("is_qb_sneak")=="TRUE"
                backfield=int(fr["n_offense_backfield"]) if (fr.get("n_offense_backfield") or "").isdigit() else None
                box=int(fr["n_defense_box"]) if (fr.get("n_defense_box") or "").isdigit() else None
                if sneak: sneak_forms[(fr.get("qb_location"),backfield)]+=1
                if sneak and fr.get("qb_location")=="U" and (backfield or 0)>=2:
                    cat="Proxy tush push (sneak U + 2+ atrás)"
                elif sneak: cat="QB sneak (resto)"
                elif r["play_type"]=="run": cat="Carrera sin sneak"
                else: cat="Pase"
                plays.append({"year":year,"team":r["posteam"],"cat":cat,"type":r["play_type"],
                  "down":int(r["down"]),"ydstogo":int(r["ydstogo"]),"yardline":yl,"epa":epa,
                  "conv":r["first_down"]=="1" or r["touchdown"]=="1",
                  "td":r["touchdown"]=="1",
                  "to":r["interception"]=="1" or r["fumble_lost"]=="1",
                  "yards":fnum(r["yards_gained"]) or 0.0,"sneak":sneak,"box":box,
                  "qb_loc":fr.get("qb_location"),"backfield":backfield,
                  "goal_to_go":r["goal_to_go"]=="1"})
    cats=["Proxy tush push (sneak U + 2+ atrás)","QB sneak (resto)","Carrera sin sneak","Pase"]
    by_cat=[{"group":c,"share":round(sum(p["cat"]==c for p in plays)/len(plays),4),
             **summarise([p for p in plays if p["cat"]==c])} for c in cats]
    by_dist=[]
    for d in (1,2):
        for c in cats:
            sel=[p for p in plays if p["ydstogo"]==d and p["cat"]==c]
            if sel: by_dist.append({"group":f"y {d} · {c}","ydstogo":d,**summarise(sel)})
    by_down=[]
    for dn in (3,4):
        for c in cats:
            sel=[p for p in plays if p["down"]==dn and p["cat"]==c]
            if sel: by_down.append({"group":f"{dn}ª · {c}","down":dn,**summarise(sel)})
    zones=[]
    for label,pred in (("Goal (yarda ≤2)",lambda p:p["yardline"]<=2),
                       ("Zona roja (3–20)",lambda p:3<=p["yardline"]<=20),
                       ("Campo abierto (21+)",lambda p:p["yardline"]>=21)):
        for c in cats:
            sel=[p for p in plays if pred(p) and p["cat"]==c]
            if len(sel)>=30: zones.append({"group":f"{label} · {c}",**summarise(sel)})
    box_rows=[]
    sneaks=[p for p in plays if p["sneak"]]
    for label,pred in (("Sneak vs box ≤6",lambda p:p["box"] is not None and p["box"]<=6),
                       ("Sneak vs box 7",lambda p:p["box"]==7),
                       ("Sneak vs box 8+",lambda p:p["box"] is not None and p["box"]>=8)):
        sel=[p for p in sneaks if pred(p)]
        if sel: box_rows.append({"group":label,**summarise(sel)})
    by_year=[]
    for y in range(2022,2027):
        sel=[p for p in plays if p["year"]==y]
        proxy=[p for p in sel if p["cat"].startswith("Proxy")]
        by_year.append({"group":str(y),"year":y,"n":len(sel),
          "sneak_share":round(sum(p["sneak"] for p in sel)/len(sel),4) if sel else None,
          "proxy_share":round(len(proxy)/len(sel),4) if sel else None,
          "proxy_conv":round(statistics.mean(p["conv"] for p in proxy),4) if proxy else None,
          "proxy_epa":round(statistics.mean(p["epa"] for p in proxy),3) if proxy else None,
          **{k:v for k,v in summarise(sel).items() if k!="n"}})
    teams=[]
    for team in sorted(set(p["team"] for p in plays)):
        sel=[p for p in plays if p["team"]==team]
        sn=[p for p in sel if p["sneak"]]; proxy=[p for p in sel if p["cat"].startswith("Proxy")]
        if len(sn)<20: continue
        teams.append({"team":team,"n":len(sel),"sneaks":len(sn),"proxy_n":len(proxy),
          "sneak_share":round(len(sn)/len(sel),4),
          "sneak_conv":round(statistics.mean(p["conv"] for p in sn),4),
          "sneak_epa":round(statistics.mean(p["epa"] for p in sn),3),
          "proxy_conv":round(statistics.mean(p["conv"] for p in proxy),4) if proxy else None,
          "overall_conv":round(statistics.mean(p["conv"] for p in sel),4)})
    teams.sort(key=lambda r:-r["sneak_share"])
    out={"meta":{"source":"nflverse play-by-play 2022-2026 (CC-BY 4.0) + FTN charting; EPA nflfastR",
      "plays":len(plays),"sneaks":len(sneaks),
      "sneak_forms":{f"{k[0]}|backfield{k[1]}":v for k,v in sneak_forms.most_common()},
      "limit_label":"Proxy rotulado: sneak under center con 2+ en el backfield (FTN). Sin personnel ni empujadores observados, no prueba que hubiera empuje. Selección situacional; EPA de nflfastR; 2026 en curso.",
      "method":"REG 2022-2026 con FTN, 3ª/4ª y 1-2, run/pass sin kneel/spike; proxy tush push vs sneak resto vs carrera vs pase; conversión=first down o TD; cruces distancia/down/zona/año/box/equipo."},
      "by_cat":by_cat,"by_dist":by_dist,"by_down":by_down,"zones":zones,
      "box":box_rows,"by_year":by_year,"teams":teams}
    dest=REPO/"docs/data/nfl_tush_push.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(plays),len(sneaks),sneak_forms.most_common())
    print(by_cat); print(by_dist); print(by_down); print(zones); print(box_rows); print(by_year)
    print(teams[:8]); print("->",dest)
if __name__=="__main__": main()
