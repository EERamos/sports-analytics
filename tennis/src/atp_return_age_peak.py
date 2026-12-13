#!/usr/bin/env python3
"""
Edad pico del resto ATP: puntos de resto ganados y breaks por edad.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido.
Verificación: el resto se deriva del saque rival (svpt, 1stWon, 2ndWon,
SvGms, bpSaved, bpFaced del oponente) + winner_age/loser_age. Sin velocidad
ni posición del restador: resultado, no técnica. Complementa la pieza 113
(edad pico del saque).
Método: filas restador-partido 2016-2026 (RET/W/O fuera); return pts won =
1 - puntos de saque ganados por el rival; break% = breaks/juegos de resto;
conversión BP = breaks/bpFaced rival; resto vs 1º y vs 2º saque por separado.
Edad entera/bandas/superficie; jugadores 100+ partidos: edad de su mejor año
de resto (30+ partidos/año) y 25-29 vs 32+. Supervivencia declarada.
Límites: agregado CC BY-NC-SA corte 2026-05-25; 2026 parcial; el resto mezcla
calidad del sacador rival (sin ajuste por rival).
Uso: python3 tennis/src/atp_return_age_peak.py
Salida: docs/data/atp_return_age.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    svpt=sum(r["opp_svpt"] for r in sel); games=sum(r["opp_svgms"] for r in sel)
    first_in=sum(r["opp_first_in"] for r in sel); bp=sum(r["opp_bp_faced"] for r in sel)
    breaks=sum(r["breaks"] for r in sel)
    if not svpt: return {"n":len(sel)}
    return {"n":len(sel),"return_pts":int(svpt),
      "return_pts_won":round(1-sum(r["opp_first_won"]+r["opp_second_won"] for r in sel)/svpt,4),
      "vs_first_won":round(1-sum(r["opp_first_won"] for r in sel)/first_in,4) if first_in else None,
      "vs_second_won":round(1-sum(r["opp_second_won"] for r in sel)/(svpt-first_in),4) if svpt>first_in else None,
      "break_pct":round(breaks/games,4) if games else None,
      "bp_conversion":round(breaks/bp,4) if bp else None,
      "bp_per_return_game":round(bp/games,3) if games else None}
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")): excluded["ret_wo_def"]+=1; continue
            ok=True; sides=[]
            for pre,opp,age_key,name in (("w","l","winner_age",r["winner_name"]),("l","w","loser_age",r["loser_name"])):
                age=fnum(r[age_key])
                vals={k:fnum(r[f"{opp}_{k}"]) for k in ("svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if age is None or any(v is None for v in vals.values()) or vals["svpt"]<=0 or vals["SvGms"]<=0:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0 or breaks>vals["SvGms"]: ok=False; break
                sides.append({"player":name,"year":year,"age":age,"surface":r["surface"] or "?",
                  "opp_svpt":vals["svpt"],"opp_first_in":vals["1stIn"],
                  "opp_first_won":vals["1stWon"],"opp_second_won":vals["2ndWon"],
                  "opp_svgms":vals["SvGms"],"opp_bp_faced":vals["bpFaced"],"breaks":breaks})
            if not ok: excluded["sin_edad_o_saque_rival"]+=1; continue
            matches+=1; rows.extend(sides)
    ages=[]
    for a in range(17,41):
        sel=[r for r in rows if int(r["age"])==a]
        if len(sel)>=100: ages.append({"group":f"{a} años","age":a,**agg(sel)})
    bands=[]
    for label,lo,hi in (("17–20",17,21),("21–24",21,25),("25–28",25,29),("29–32",29,33),("33–36",33,37),("37+",37,99)):
        sel=[r for r in rows if lo<=r["age"]<hi]
        bands.append({"group":label,**agg(sel)})
    surfaces=[]
    for surf in ("Hard","Clay","Grass"):
        for label,lo,hi in (("21–24",21,25),("25–28",25,29),("29–32",29,33),("33+",33,99)):
            sel=[r for r in rows if r["surface"]==surf and lo<=r["age"]<hi]
            if sel: surfaces.append({"group":f"{surf} · {label}",**agg(sel)})
    peak_pts=max(ages,key=lambda x:x["return_pts_won"]); peak_break=max(ages,key=lambda x:x["break_pct"] or 0)
    peak_vs2=max(ages,key=lambda x:x["vs_second_won"] or 0)
    by_player=defaultdict(list)
    for r in rows: by_player[r["player"]].append(r)
    players=[]
    for name,sel in by_player.items():
        if len(sel)<100: continue
        by_year=defaultdict(list)
        for r in sel: by_year[r["year"]].append(r)
        yearly=[]
        for y,ys in by_year.items():
            if len(ys)>=30:
                yearly.append({"year":y,"age":round(statistics.mean(r["age"] for r in ys),1),**agg(ys)})
        if len(yearly)<4: continue
        best=max(yearly,key=lambda x:x["return_pts_won"])
        prime=[r for r in sel if 25<=r["age"]<30]; old=[r for r in sel if r["age"]>=32]
        players.append({"player":name,"matches":len(sel),"best_return_age":best["age"],
          "best_return_year":best["year"],"best_return_pct":best["return_pts_won"],
          "return_prime_25_29":agg(prime)["return_pts_won"] if prime else None,
          "return_32plus":agg(old)["return_pts_won"] if len(old)>=30 else None,
          "break_prime_25_29":agg(prime)["break_pct"] if prime else None,
          "break_32plus":agg(old)["break_pct"] if len(old)>=30 else None})
    players.sort(key=lambda x:-x["matches"])
    best_ages=[p["best_return_age"] for p in players]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "matches":matches,"player_rows":len(rows),"excluded":dict(excluded),
      "peak_return_age":peak_pts["age"],"peak_return_pct":peak_pts["return_pts_won"],
      "peak_break_age":peak_break["age"],"peak_break_pct":peak_break["break_pct"],
      "peak_vs_second_age":peak_vs2["age"],"peak_vs_second_pct":peak_vs2["vs_second_won"],
      "median_best_return_age_players":round(statistics.median(best_ages),1) if best_ages else None,
      "players_qualified":len(players),"overall":agg(rows),
      "limit_label":"Agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial. El resto se deriva del saque rival sin ajuste por calidad del sacador ni posición/velocidad. Sesgo de supervivencia: a 33+ solo quedan élites, la curva transversal subestima la caída individual. RET/W/O excluidos.",
      "method":"Filas restador-partido 2016-2026; return pts won/break%/conversión BP/vs 1º/vs 2º desde agregados del rival; edad entera (100+) y bandas; superficie x banda; mejor año de resto por jugador (100+ partidos, años 30+)."},
      "ages":ages,"bands":bands,"surfaces":surfaces,"players":players[:30]}
    dest=REPO/"docs/data/atp_return_age.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,len(rows),dict(excluded)); print(ages); print(bands); print(surfaces)
    print(peak_pts,peak_break,peak_vs2,statistics.median(best_ages) if best_ages else None,len(players))
    print(players[:10]); print("->",dest)
if __name__=="__main__": main()
