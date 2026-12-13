#!/usr/bin/env python3
"""
Daño en la primera entrada (condicional a contacto) — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).

Verificación de campos: inning/inning_topbot, events, xwOBA
(estimated_woba_using_speedangle), woba_value, delta_run_exp,
launch_speed/angle, launch_speed_angle (6=barrel), at_bat_number,
pitch_number, n_thruorder_pitcher, n_priorpa_thisgame_player_at_bat,
game_pk y pitcher (ID; nombre vía pitch_arsenal_2026.csv si consta).
La caché es BIP-only: sin ponches ni bases por bolas, así que «daño»
es condicional a que haya contacto, no carreras por entrada.

Método (propio, declarado)
--------------------------
- 1ª entrada (alta/baja) contra 2-3, 4-6, 7-9 y extra: xwOBA,
  hit/HR/extra-base, EV 95+, barrel, delta_run_exp por BIP.
- Primer BIP del partido y de cada mitad (orden BIP, no turno:
  faltan K/BB), primer lanzamiento, vuelta del orden.
- Equipos bateando/lanzando en la 1ª; abridor proxy (lanza en la 1ª)
  1ª contra 2ª-6ª y persistencia split-half del xwOBA permitido en
  la 1ª (mitades por fecha, 40+ BIP por mitad).
Límites: BIP-only 2026, condicional a contacto; una temporada.
Uso: python3 mlb/src/mlb_first_inning_damage.py
Salida: docs/data/mlb_first_inning.json · Solo biblioteca estándar.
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
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"share":round(n/total,4),
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "woba_value":round(statistics.mean(r["woba_value"] for r in sel),3),
      "hit_pct":round(statistics.mean(r["hit"] for r in sel),4),
      "hr_pct":round(statistics.mean(r["event"]=="home_run" for r in sel),4),
      "xbh_pct":round(statistics.mean(r["event"] in ("double","triple","home_run") for r in sel),4),
      "ev95_pct":round(statistics.mean(r["ev"]>=95 for r in sel),4),
      "barrel_pct":round(statistics.mean(r["barrel"] for r in sel),4),
      "ev_mean":round(statistics.mean(r["ev"] for r in sel),1),
      "delta_run_exp":round(statistics.mean(r["dre"] for r in sel
        if r["dre"] is not None),3)}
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
                inning=fnum(r["inning"]); ev=fnum(r["launch_speed"])
                if inning is None or ev is None:
                    excluded["sin_inning_ev"]+=1; continue
                top=r["inning_topbot"]=="Top"
                rows.append({"date":r["game_date"],"game":r["game_pk"],
                  "inning":int(inning),"top":top,
                  "bat_team":r["away_team"] if top else r["home_team"],
                  "pitch_team":r["home_team"] if top else r["away_team"],
                  "batter":r["player_name"],"pitcher":r["pitcher"],
                  "event":r["events"],"ev":ev,
                  "xwoba":fnum(r["estimated_woba_using_speedangle"]),
                  "woba_value":fnum(r["woba_value"]) or 0.0,
                  "dre":fnum(r["delta_run_exp"]),
                  "barrel":fnum(r["launch_speed_angle"])==6,
                  "hit":r["events"] in ("single","double","triple","home_run"),
                  "at_bat":fnum(r["at_bat_number"]) or 0,
                  "pitch_number":fnum(r["pitch_number"]),
                  "thru":fnum(r["n_thruorder_pitcher"]),
                  "prior_pa":fnum(r["n_priorpa_thisgame_player_at_bat"])})
    total=len(rows)
    # orden BIP dentro de mitad/partido
    by_half=defaultdict(list)
    for r in rows: by_half[(r["game"],r["inning"],r["top"])].append(r)
    for sel in by_half.values():
        sel.sort(key=lambda x:x["at_bat"])
        for i,r in enumerate(sel): r["bip_order_half"]=i+1
    by_game=defaultdict(list)
    for r in rows: by_game[r["game"]].append(r)
    for sel in by_game.values():
        sel.sort(key=lambda x:x["at_bat"])
        for i,r in enumerate(sel): r["bip_order_game"]=i+1
    def band(r):
        i=r["inning"]
        return ("1ª entrada" if i==1 else "2ª-3ª" if i<=3 else
                "4ª-6ª" if i<=6 else "7ª-9ª" if i<=9 else "Extra")
    bands=[{"group":g,**summ([r for r in rows if band(r)==g],total)}
           for g in ("1ª entrada","2ª-3ª","4ª-6ª","7ª-9ª","Extra")]
    first=[r for r in rows if r["inning"]==1]
    halves=[{"group":g,**summ(sel,total)} for g,sel in (
        ("Alta de la 1ª",[r for r in first if r["top"]]),
        ("Baja de la 1ª",[r for r in first if not r["top"]]))]
    order_groups=[]
    for label,sel in (
        ("1er BIP del partido",[r for r in rows if r["bip_order_game"]==1]),
        ("BIP 2-3 del partido",[r for r in rows if 2<=r["bip_order_game"]<=3]),
        ("1er BIP de la mitad (1ª ent.)",[r for r in first if r["bip_order_half"]==1]),
        ("BIP 4+ de la mitad (1ª ent.)",[r for r in first if r["bip_order_half"]>=4]),
        ("1er lanzamiento · 1ª ent.",[r for r in first if r["pitch_number"]==1]),
        ("1er lanzamiento · resto",[r for r in rows if r["inning"]>1 and r["pitch_number"]==1]),
        ("Sin turno previo · 1ª ent.",[r for r in first if r["prior_pa"]==0])):
        order_groups.append({"group":label,**summ(sel,total)})
    thru=[]
    for t in (1,2,3):
        sel=[r for r in rows if r["thru"]==t]
        if sel: thru.append({"group":f"Vuelta {t} del orden",**summ(sel,total)})
    teams=[]
    for team in sorted(set(r["bat_team"] for r in rows)):
        bat=[r for r in first if r["bat_team"]==team]
        pit=[r for r in first if r["pitch_team"]==team]
        if len(bat)<100: continue
        teams.append({"team":team,"bat_bip":len(bat),
          "bat_xwoba":summ(bat,total)["xwoba"],"bat_hr_pct":summ(bat,total)["hr_pct"],
          "pitch_bip":len(pit),"pitch_xwoba_allowed":summ(pit,total)["xwoba"],
          "pitch_hr_pct_allowed":summ(pit,total)["hr_pct"]})
    teams.sort(key=lambda x:-x["bat_xwoba"])
    # abridor proxy: lanza en la 1ª de ese partido
    starters=set((r["game"],r["pitcher"]) for r in first)
    starter_first=[r for r in first if (r["game"],r["pitcher"]) in starters]
    starter_later=[r for r in rows if 2<=r["inning"]<=6
                   and (r["game"],r["pitcher"]) in starters]
    by_pitcher=defaultdict(list)
    for r in first: by_pitcher[r["pitcher"]].append(r)
    pitchers=[]
    for pid,sel in by_pitcher.items():
        if len(sel)<60: continue
        later=[r for r in rows if r["pitcher"]==pid and 2<=r["inning"]<=6]
        pitchers.append({"pitcher":pitcher_name.get(pid,f"ID {pid}"),
          "team":Counter(r["pitch_team"] for r in sel).most_common(1)[0][0],
          "bip_first":len(sel),"xwoba_first":summ(sel,total)["xwoba"],
          "hr_pct_first":summ(sel,total)["hr_pct"],
          "bip_2_6":len(later),
          "xwoba_2_6":summ(later,total)["xwoba"] if later else None})
    pitchers.sort(key=lambda x:-x["xwoba_first"])
    # persistencia split-half por fecha
    dates=sorted(r["date"] for r in first); median_date=dates[len(dates)//2]
    halves_p=defaultdict(lambda:{1:[],2:[]})
    for r in first:
        if r["xwoba"] is not None:
            halves_p[r["pitcher"]][1 if r["date"]<=median_date else 2].append(r["xwoba"])
    pairs=[(statistics.mean(v[1]),statistics.mean(v[2])) for v in halves_p.values()
           if len(v[1])>=40 and len(v[2])>=40]
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP 2026 (solo contacto)",
      "bip":total,"excluded":dict(excluded),"first_inning_bip":len(first),
      "first_share":round(len(first)/total,4),"games":len(by_game),
      "pitcher_names_matched":sum(1 for p in pitchers if not p["pitcher"].startswith("ID ")),
      "pitchers_listed":len(pitchers),
      "starter_first_xwoba":summ(starter_first,total)["xwoba"],
      "starter_2_6_xwoba":summ(starter_later,total)["xwoba"],
      "persistence_r":corr(pairs),"persistence_pitchers":len(pairs),
      "median_date":median_date,
      "limit_label":"Condicional a contacto: caché BIP-only 2026, sin ponches ni bases por bolas, así que no mide carreras por entrada ni el daño total de la 1ª. Orden BIP no es orden de turno (faltan K/BB). Abridor proxy = lanza en la 1ª de ese partido. Una temporada.",
      "method":"1ª entrada contra bandas de entradas, alta/baja, orden BIP, primer lanzamiento, vuelta del orden, equipos y abridores proxy con persistencia split-half."},
      "bands":bands,"halves":halves,"order_groups":order_groups,"thru_order":thru,
      "teams":teams,"pitchers_most_damage":pitchers[:20],
      "pitchers_least_damage":pitchers[-15:][::-1]}
    dest=REPO/"docs/data/mlb_first_inning.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("bip",total,"first",len(first),dict(excluded),"games",len(by_game))
    print(bands);print(halves);print(order_groups);print(thru)
    print(teams[:6]);print(teams[-4:]);print(pitchers[:8]);print(pitchers[-5:])
    print("persist",out["meta"]["persistence_r"],len(pairs),
          "starter",out["meta"]["starter_first_xwoba"],out["meta"]["starter_2_6_xwoba"])
    print("->",dest)
if __name__=="__main__": main()
