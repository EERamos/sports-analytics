#!/usr/bin/env python3
"""
Blitz x presión: la interacción — NFL 2022-2026 (nflverse CC-BY + FTN).
Verificación de campos: FTN charting trae 29 columnas (n_blitzers,
n_pass_rushers, is_throw_away, is_interception_worthy, is_qb_out_of_pocket,
is_contested_ball, read_thrown, is_qb_fault_sack) pero NINGÚN campo de
cobertura man/zone; el pbp (372 columnas) tampoco. Cobertura individual NO
es observable: no se afirma nada de man coverage. Presión al QB (54) y blitz
(74) fueron marginales; esta cruza blitz x estado de presión (sack / golpe
sin sack / limpio): ¿el blitz que no llega es el peor escenario?
Método: REG 2022-2026, qb_dropback sin spike/kneel, join FTN game+play,
n_blitzers 0-4, n_pass_rushers 1-8. EPA nflfastR por celda blitz x presión
y rushers x presión; throwaway/INT-worthy/fuera de bolsa/contestado por
celda; tasa de golpe+sack por rushers; QB 200+ dropbacks vs blitz limpio
contra blitz con golpe (encogido n/(n+100) en la diferencia).
Límites: presión = proxy qb_hit/sack (sin hurries); selección situacional
(el blitz se llama en 3º largo); 2026 en curso; sin cobertura man/zone.
Uso: python3 nfl/src/nfl_blitz_pressure_interaction.py
Salida: docs/data/nfl_blitz_pressure.json · Solo biblioteca estándar.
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
    att=[r for r in sel if r["att"]]
    return {"n":n,"epa":round(statistics.mean(r["epa"] for r in sel),3),
      "sack_pct":round(statistics.mean(r["sack"] for r in sel),4),
      "hit_pct":round(statistics.mean(r["hit"] for r in sel),4),
      "int_pct":round(statistics.mean(r["int"] for r in sel),4),
      "comp_pct":round(statistics.mean(r["complete"] for r in att),4) if att else None,
      "throwaway_pct":round(statistics.mean(r["throwaway"] for r in sel),4),
      "int_worthy_pct":round(statistics.mean(r["int_worthy"] for r in sel),4),
      "out_pocket_pct":round(statistics.mean(r["out"] for r in sel),4),
      "contested_pct":round(statistics.mean(r["contested"] for r in att),4) if att else None,
      "success_pct":round(statistics.mean(r["epa"]>0 for r in sel),4)}
def main():
    rows=[]; excluded=Counter()
    for year in range(2022,2027):
        ftn={}
        for r in csv.DictReader(open(CACHE/f"ftn_charting_{year}.csv",encoding="utf-8")):
            ftn[(r["nflverse_game_id"],r["nflverse_play_id"])]=r
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["qb_dropback"]!="1": continue
                if r["qb_spike"]=="1" or r["qb_kneel"]=="1": continue
                fr=ftn.get((r["game_id"],r["play_id"]))
                if fr is None: excluded["sin_ftn"]+=1; continue
                blitz=fnum(fr["n_blitzers"]); rush=fnum(fr["n_pass_rushers"])
                epa=fnum(r["epa"])
                if blitz is None or rush is None or epa is None or not 0<=blitz<=4 or not 1<=rush<=8:
                    excluded["rango"]+=1; continue
                sack=1 if r["sack"]=="1" else 0
                hit=1 if r["qb_hit"]=="1" else 0
                state="Sack" if sack else "Golpe sin sack" if hit else "Limpio"
                rows.append({"year":year,"qb":r["passer_player_name"],
                  "blitz":"Sin blitz" if blitz==0 else "Blitz 1" if blitz==1 else "Blitz 2+",
                  "rush":"≤3 rushers" if rush<=3 else "4 rushers" if rush==4 else "5 rushers" if rush==5 else "6+ rushers",
                  "state":state,"epa":epa,"sack":sack,"hit":hit,
                  "int":1 if r["interception"]=="1" else 0,
                  "att":1 if r["pass_attempt"]=="1" else 0,
                  "complete":1 if r["complete_pass"]=="1" else 0,
                  "throwaway":1 if fr["is_throw_away"]=="TRUE" else 0,
                  "int_worthy":1 if fr["is_interception_worthy"]=="TRUE" else 0,
                  "out":1 if fr["is_qb_out_of_pocket"]=="TRUE" else 0,
                  "contested":1 if fr["is_contested_ball"]=="TRUE" else 0})
    def cross(k1,order1,k2,order2):
        out=[]
        for a in order1:
            for b in order2:
                sel=[r for r in rows if r[k1]==a and r[k2]==b]
                if sel: out.append({"group":f"{a} · {b}",k1:a,k2:b,**agg(sel)})
        return out
    blitz_state=cross("blitz",["Sin blitz","Blitz 1","Blitz 2+"],"state",["Limpio","Golpe sin sack","Sack"])
    rush_state=cross("rush",["≤3 rushers","4 rushers","5 rushers","6+ rushers"],"state",["Limpio","Golpe sin sack","Sack"])
    pressure_by_rush=[]
    for a in ("≤3 rushers","4 rushers","5 rushers","6+ rushers"):
        sel=[r for r in rows if r["rush"]==a]
        pressure_by_rush.append({"group":a,**agg(sel),
          "pressure_pct":round(statistics.mean(1 if r["state"]!="Limpio" else 0 for r in sel),4)})
    qbs=[]
    mp=defaultdict(list)
    for r in rows:
        if r["qb"]: mp[r["qb"]].append(r)
    for qb,sel in mp.items():
        bc=[r for r in sel if r["blitz"]!="Sin blitz" and r["state"]=="Limpio"]
        bp=[r for r in sel if r["blitz"]!="Sin blitz" and r["state"]!="Limpio"]
        if len(sel)>=500 and len(bc)>=100 and len(bp)>=30:
            e_bc=statistics.mean(r["epa"] for r in bc); e_bp=statistics.mean(r["epa"] for r in bp)
            qbs.append({"name":qb,"n":len(sel),"n_blitz_clean":len(bc),"n_blitz_pressure":len(bp),
              "epa_blitz_clean":round(e_bc,3),"epa_blitz_pressure":round(e_bp,3),
              "diff_shrunk":round((e_bc-e_bp)*len(bp)/(len(bp)+100),3)})
    qbs.sort(key=lambda x:-x["epa_blitz_clean"])
    out={"meta":{"source":"nflverse (CC-BY 4.0): play_by_play + FTN charting 2022-2026; EPA nflfastR",
        "dropbacks":len(rows),"excluded":dict(excluded),
        "coverage_fields":"FTN 29 columnas y pbp 372: sin campo man/zone coverage; cobertura no observable",
        "limit_label":"Presión proxy qb_hit/sack sin hurries; selección situacional; 2026 en curso; sin cobertura man/zone."},
      "blitz_x_state":blitz_state,"rush_x_state":rush_state,
      "pressure_by_rush":pressure_by_rush,"qbs":qbs}
    dest=REPO/"docs/data/nfl_blitz_pressure.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for x in blitz_state: print(x)
    print(pressure_by_rush); print(qbs[:5])
if __name__=="__main__": main()
