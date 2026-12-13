#!/usr/bin/env python3
"""
Contacto duro permitido por tipo de lanzamiento: perfiles — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).

Verificación de campos: pitch_type/pitch_name (FF/SI/SL/CH/FC/ST/CU/
FS/KC/SV/EP/FA/KN/FO/CS), launch_speed (EV), launch_speed_angle
(6=barrel), estimated_woba_using_speedangle, events, pitcher (ID;
nombre vía pitch_arsenal_2026.csv). La caché es BIP-only: no hay
whiffs ni tomados, así que la «mezcla» por tipo es mezcla de
contactos, NO uso real del arsenal, y el contacto duro es
condicional a que el bateador conecte.

Método (propio, declarado)
--------------------------
- Contacto duro = EV >= 95 mph (umbral Statcast habitual).
- Liga por tipo (500+ BIP): % duro, barrel, xwOBA, HR, EV medio.
- Perfil por lanzador (300+ BIP): % duro total y por tipo con 80+
  BIP de ese tipo; delta contra la liga de ese tipo; su tipo más
  castigado y el menos (solo tipos con 80+ BIP).
- Persistencia split-half por fecha del % duro permitido total y
  en FF/SI/SL/CH (40+ BIP por mitad en ese tipo).
Límites: BIP-only 2026, condicional a contacto; sin whiff el tipo
que más se abanica parece peor de lo que es; una temporada.
Uso: python3 mlb/src/mlb_hard_hit_by_pitch.py
Salida: docs/data/mlb_hard_hit_pitch.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
ES={"FF":"Recta 4 costuras","SI":"Sinker","SL":"Slider","CH":"Cambio",
    "FC":"Cutter","ST":"Sweeper","CU":"Curva","FS":"Splitter",
    "KC":"Knuckle-curve","SV":"Slurve","EP":"Eephus","FA":"Otra",
    "KN":"Knuckleball","FO":"Forkball","CS":"Curva lenta"}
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
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"share":round(n/total,4),
      "hard_hit_pct":round(statistics.mean(r["ev"]>=95 for r in sel),4),
      "ev_mean":round(statistics.mean(r["ev"] for r in sel),1),
      "barrel_pct":round(statistics.mean(r["barrel"] for r in sel),4),
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "hr_pct":round(statistics.mean(r["event"]=="home_run" for r in sel),4),
      "hit_pct":round(statistics.mean(r["hit"] for r in sel),4)}
def main():
    pitcher_name={}
    try:
        for r in csv.DictReader(open(CACHE/"pitch_arsenal_2026.csv",encoding="utf-8")):
            pitcher_name[r["player_id"]]=r["last_name, first_name"]
    except FileNotFoundError:
        pass
    rows=[]; excluded=Counter()
    for path in sorted(glob.glob(str(CACHE/"statcast_2026-*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"]!="R": continue
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                ev=fnum(r["launch_speed"])
                if ev is None or not r["pitch_type"]:
                    excluded["sin_ev_o_tipo"]+=1; continue
                top=r["inning_topbot"]=="Top"
                rows.append({"date":r["game_date"],"pitcher":r["pitcher"],
                  "pitch_team":r["home_team"] if top else r["away_team"],
                  "type":r["pitch_type"],"event":r["events"],"ev":ev,
                  "xwoba":fnum(r["estimated_woba_using_speedangle"]),
                  "barrel":fnum(r["launch_speed_angle"])==6,
                  "hit":r["events"] in ("single","double","triple","home_run")})
    total=len(rows)
    by_type=defaultdict(list)
    for r in rows: by_type[r["type"]].append(r)
    league=[]
    for t,sel in by_type.items():
        if len(sel)<500: continue
        league.append({"type":t,"group":ES.get(t,t),**summ(sel,total)})
    league.sort(key=lambda x:-x["hard_hit_pct"])
    league_hh={x["type"]:x["hard_hit_pct"] for x in league}
    # perfiles por lanzador
    by_pitcher=defaultdict(list)
    for r in rows: by_pitcher[r["pitcher"]].append(r)
    pitchers=[]
    for pid,sel in by_pitcher.items():
        if len(sel)<300: continue
        types=defaultdict(list)
        for r in sel: types[r["type"]].append(r)
        profile=[]
        for t,tsel in types.items():
            if len(tsel)<80 or t not in league_hh: continue
            s=summ(tsel,len(sel))
            profile.append({"type":t,"label":ES.get(t,t),"n":len(tsel),
              "bip_share":round(len(tsel)/len(sel),4),
              "hard_hit_pct":s["hard_hit_pct"],
              "delta_vs_league":round(s["hard_hit_pct"]-league_hh[t],4),
              "xwoba":s["xwoba"],"barrel_pct":s["barrel_pct"]})
        if not profile: continue
        profile.sort(key=lambda x:-x["delta_vs_league"])
        s=summ(sel,total)
        pitchers.append({"pitcher":pitcher_name.get(pid,f"ID {pid}"),
          "team":Counter(r["pitch_team"] for r in sel).most_common(1)[0][0],
          "bip":len(sel),"hard_hit_pct":s["hard_hit_pct"],
          "xwoba_allowed":s["xwoba"],"barrel_pct":s["barrel_pct"],
          "worst_type":profile[0]["label"],"worst_delta":profile[0]["delta_vs_league"],
          "worst_n":profile[0]["n"],
          "best_type":profile[-1]["label"],"best_delta":profile[-1]["delta_vs_league"],
          "best_n":profile[-1]["n"],"profile":profile})
    pitchers.sort(key=lambda x:-x["hard_hit_pct"])
    # persistencia split-half por fecha
    dates=sorted(r["date"] for r in rows); median_date=dates[len(dates)//2]
    def persistence(type_filter=None,min_half=80):
        halves=defaultdict(lambda:{1:[],2:[]})
        for r in rows:
            if type_filter and r["type"]!=type_filter: continue
            halves[r["pitcher"]][1 if r["date"]<=median_date else 2].append(r["ev"]>=95)
        pairs=[(statistics.mean(v[1]),statistics.mean(v[2])) for v in halves.values()
               if len(v[1])>=min_half and len(v[2])>=min_half]
        return {"r":corr(pairs),"pitchers":len(pairs)}
    persist={"overall":persistence(min_half=150)}
    for t in ("FF","SI","SL","CH","FC","ST"):
        persist[t]=persistence(t,min_half=40)
    # tipos: qué fracción del contacto duro total viene de cada tipo
    hard=[r for r in rows if r["ev"]>=95]
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP 2026 (solo contacto)",
      "bip":total,"hard_hit":len(hard),
      "hard_hit_pct":round(len(hard)/total,4),
      "excluded":dict(excluded),"median_date":median_date,
      "pitchers_listed":len(pitchers),
      "pitcher_names_matched":sum(1 for p in pitchers if not p["pitcher"].startswith("ID ")),
      "persistence":persist,
      "limit_label":"Condicional a contacto: caché BIP-only 2026, sin whiffs ni tomados. La mezcla por tipo es mezcla de contactos, no uso del arsenal, y el tipo que más se abanica se ve peor de lo que es. Contacto duro = EV>=95 mph. Perfil por tipo solo con 80+ BIP de ese tipo; delta contra la liga de ese tipo. Una temporada.",
      "method":"Liga por tipo de lanzamiento (500+ BIP), perfiles de lanzador 300+ BIP con delta por tipo (80+ BIP), y persistencia split-half por fecha del % de contacto duro permitido total y por tipo principal."},
      "league_by_type":league,
      "pitchers_most_hard":pitchers[:20],
      "pitchers_least_hard":pitchers[-15:][::-1]}
    dest=REPO/"docs/data/mlb_hard_hit_pitch.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("bip",total,"hard",len(hard),round(len(hard)/total,4),dict(excluded))
    print(league);print(persist)
    print([(p["pitcher"],p["bip"],p["hard_hit_pct"],p["worst_type"],p["worst_delta"]) for p in pitchers[:10]])
    print([(p["pitcher"],p["bip"],p["hard_hit_pct"],p["best_type"],p["best_delta"]) for p in pitchers[-8:]])
    print("->",dest)
if __name__=="__main__": main()
