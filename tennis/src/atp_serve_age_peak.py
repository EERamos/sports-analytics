#!/usr/bin/env python3
"""
Edad pico del saque ATP: ace%, puntos de saque ganados y hold por edad.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido.
Verificación/pivote: profundidad del resto por velocidad imposible (sin
velocidad/posición/dirección del saque ni del resto en Sackmann). Pivote:
winner_age/loser_age + w/l_ace,df,svpt,1stIn,1stWon,2ndWon,SvGms,bpSaved,
bpFaced presentes -> curva de edad del saque.
Método: filas sacador-partido 2016-2026 (RET/W/O fuera); edad entera y
bandas; ace/df por punto de saque, 1stIn%, 1stWon%, 2ndWon%, puntos de
saque ganados, hold=1-(bpFaced-bpSaved)/SvGms; por superficie en bandas;
jugadores con 100+ partidos: edad de su mejor ace% anual (30+ partidos/año)
y cambio 25-29 vs 32+ si aplica. Selección declarada: a edades altas solo
sobreviven élites (sesgo de supervivencia), la curva transversal no es
envejecimiento individual.
Límites: agregado CC BY-NC-SA corte 2026-05-25; 2026 parcial; sin velocidad.
Uso: python3 tennis/src/atp_serve_age_peak.py
Salida: docs/data/atp_serve_age.json · Solo biblioteca estándar.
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
    svpt=sum(r["svpt"] for r in sel); svg=sum(r["svgms"] for r in sel)
    first_in=sum(r["first_in"] for r in sel)
    if not svpt: return {"n":len(sel)}
    return {"n":len(sel),"svpt":int(svpt),
      "ace_pct":round(sum(r["ace"] for r in sel)/svpt,4),
      "df_pct":round(sum(r["df"] for r in sel)/svpt,4),
      "first_in_pct":round(first_in/svpt,4),
      "first_won_pct":round(sum(r["first_won"] for r in sel)/first_in,4) if first_in else None,
      "second_won_pct":round(sum(r["second_won"] for r in sel)/(svpt-first_in),4) if svpt>first_in else None,
      "serve_pts_won":round(sum(r["first_won"]+r["second_won"] for r in sel)/svpt,4),
      "hold_pct":round(1-sum(r["bp_faced"]-r["bp_saved"] for r in sel)/svg,4) if svg else None}
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")): excluded["ret_wo_def"]+=1; continue
            ok=True; sides=[]
            for pre,age_key,name in (("w","winner_age",r["winner_name"]),("l","loser_age",r["loser_name"])):
                age=fnum(r[age_key])
                vals={k:fnum(r[f"{pre}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if age is None or any(v is None for v in vals.values()) or vals["svpt"]<=0 or vals["SvGms"]<=0:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0 or breaks>vals["SvGms"]: ok=False; break
                sides.append({"player":name,"year":year,"age":age,"surface":r["surface"] or "?",
                  "ace":vals["ace"],"df":vals["df"],"svpt":vals["svpt"],"first_in":vals["1stIn"],
                  "first_won":vals["1stWon"],"second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                  "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"]})
            if not ok: excluded["sin_edad_o_saque"]+=1; continue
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
    peak_ace=max(ages,key=lambda x:x["ace_pct"]); peak_pts=max(ages,key=lambda x:x["serve_pts_won"])
    peak_hold=max(ages,key=lambda x:x["hold_pct"] or 0)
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
                a=agg(ys); yearly.append({"year":y,"age":round(statistics.mean(r["age"] for r in ys),1),**a})
        if len(yearly)<4: continue
        best=max(yearly,key=lambda x:x["ace_pct"])
        prime=[r for r in sel if 25<=r["age"]<30]; old=[r for r in sel if r["age"]>=32]
        players.append({"player":name,"matches":len(sel),"best_ace_age":best["age"],
          "best_ace_year":best["year"],"best_ace_pct":best["ace_pct"],
          "ace_prime_25_29":agg(prime)["ace_pct"] if prime else None,
          "ace_32plus":agg(old)["ace_pct"] if len(old)>=30 else None,
          "serve_pts_prime":agg(prime)["serve_pts_won"] if prime else None,
          "serve_pts_32plus":agg(old)["serve_pts_won"] if len(old)>=30 else None})
    players.sort(key=lambda x:-x["matches"])
    best_ages=[p["best_ace_age"] for p in players]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "matches":matches,"player_rows":len(rows),"excluded":dict(excluded),
      "peak_ace_age":peak_ace["age"],"peak_ace_pct":peak_ace["ace_pct"],
      "peak_serve_pts_age":peak_pts["age"],"peak_serve_pts":peak_pts["serve_pts_won"],
      "peak_hold_age":peak_hold["age"],"peak_hold":peak_hold["hold_pct"],
      "median_best_ace_age_players":round(statistics.median(best_ages),1) if best_ages else None,
      "players_qualified":len(players),
      "limit_label":"Agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial, sin velocidad/colocación del saque: ace% y puntos ganados son resultado, no velocidad. Sesgo de supervivencia: a 33+ solo quedan élites en el cuadro, así que la curva transversal subestima la caída individual. RET/W/O excluidos.",
      "method":"Filas sacador-partido 2016-2026 con edad y saque válidos; edad entera (100+ filas) y bandas; ace/df/1stIn/1stWon/2ndWon/puntos de saque/hold; superficie x banda; mejor año ace% por jugador (100+ partidos, años 30+)."},
      "ages":ages,"bands":bands,"surfaces":surfaces,"players":players[:30]}
    dest=REPO/"docs/data/atp_serve_age.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,len(rows),dict(excluded)); print(ages); print(bands); print(surfaces)
    print(peak_ace,peak_pts,peak_hold,statistics.median(best_ages) if best_ages else None,len(players))
    print(players[:10]); print("->",dest)
if __name__=="__main__": main()
