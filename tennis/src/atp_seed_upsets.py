#!/usr/bin/env python3
"""
Protección de semillas y sorpresas por ronda ATP 2015-2026 (Sackmann).
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (caché, corte
2026-05-25). Entrada al cuadro (Q/WC/LL) ya en pieza 65: esta mide la
semilla. Verificación: winner_seed/loser_seed, round, tourney_level,
surface, best_of y score verificados en caché 2015-2026; Davis Cup (D)
no trae semillas y Finals (F, RR) es otro formato: alcance G/M/A.
Método: partidos jugados (W/O excluido; RET cuenta como resultado y se
declara). Sorpresa tipo A: no sembrado vence a sembrado. Sorpresa tipo B:
sembrado de número mayor vence a sembrado de número menor. Tasas por
ronda (R128-F), grupo de ronda, nivel x grupo, banda de semilla contra
no sembrado (1-4/5-8/9-16/17-32), superficie, formato y año (rondas
tempranas). Semilla del campeón en finales jugadas.
Límites: la semilla es ranking al sorteo, no forma ni Elo; en rondas
tardías el no sembrado ya ganó partidos (supervivencia: no es el mismo
no sembrado de R128); agregados sin secuencia; 2026 parcial.
Uso: python3 tennis/src/atp_seed_upsets.py
Salida: docs/data/atp_seed_upsets.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ORDER=["R128","R64","R32","R16","QF","SF","F"]
LABEL={"R128":"R128","R64":"R64","R32":"R32","R16":"Octavos (R16)","QF":"Cuartos (QF)",
       "SF":"Semifinal (SF)","F":"Final (F)"}
def seed(v):
    try: return int(v)
    except (TypeError,ValueError): return None
def group_of(rnd):
    if rnd in ("R128","R64","R32"): return "Temprana (R128–R32)"
    if rnd in ("R16","QF"): return "Media (R16–QF)"
    return "Tardía (SF–F)"
def agg(sel):
    su=[r for r in sel if (r["_ws"] is None)!=(r["_ls"] is None)]
    up=[r for r in su if r["_ls"] is not None]
    ss=[r for r in sel if r["_ws"] is not None and r["_ls"] is not None]
    ss_up=[r for r in ss if r["_ws"]>r["_ls"]]
    return {"n":len(sel),"seed_vs_unseeded":len(su),"upsets_unseeded":len(up),
      "upset_rate":round(len(up)/len(su),4) if su else None,
      "seed_hold_rate":round(1-len(up)/len(su),4) if su else None,
      "seed_vs_seed":len(ss),"upsets_lower_seed":len(ss_up),
      "lower_seed_win_rate":round(len(ss_up)/len(ss),4) if ss else None,
      "ret_share":round(statistics.mean("RET" in r["score"].upper() for r in sel),4) if sel else None}
def main():
    rows=[]; sources=[]; excluded=Counter()
    for p in sorted(CACHE.glob("atp_matches_*.csv")):
        src=p.with_suffix(".source.txt")
        sources.append(src.read_text(encoding="utf-8").strip() if src.exists() else p.name)
        with p.open(encoding="utf-8",newline="") as f:
            for r in csv.DictReader(f):
                if r["tourney_level"] not in ("G","M","A"):
                    excluded[f"nivel_{r['tourney_level']}"]+=1; continue
                if "W/O" in r["score"].upper():
                    excluded["walkover"]+=1; continue
                if r["round"] not in ORDER:
                    excluded[f"ronda_{r['round']}"]+=1; continue
                r["_ws"]=seed(r["winner_seed"]); r["_ls"]=seed(r["loser_seed"])
                rows.append(r)
    cutoff=max(r["tourney_date"] for r in rows)
    by_round=[{"group":LABEL[r],"round":r,"ord":i,**agg([x for x in rows if x["round"]==r])}
              for i,r in enumerate(ORDER)]
    groups=["Temprana (R128–R32)","Media (R16–QF)","Tardía (SF–F)"]
    by_group=[{"group":g,**agg([x for x in rows if group_of(x["round"])==g])} for g in groups]
    level_label={"G":"Grand Slam (G)","M":"Masters 1000 (M)","A":"ATP 250/500 (A)"}
    by_level=[]
    for lv in ("G","M","A"):
        for g in groups:
            sel=[x for x in rows if x["tourney_level"]==lv and group_of(x["round"])==g]
            if len(sel)>=100:
                by_level.append({"group":f"{level_label[lv]} · {g}",**agg(sel)})
    bands=[]
    for label,lo,hi in (("Semilla 1–4 vs no sembrado",1,4),("Semilla 5–8 vs no sembrado",5,8),
                        ("Semilla 9–16 vs no sembrado",9,16),("Semilla 17–32 vs no sembrado",17,33)):
        sel=[]
        for r in rows:
            s=r["_ws"] if r["_ls"] is None else r["_ls"] if r["_ws"] is None else None
            if s is not None and lo<=s<=hi: sel.append(r)
        if sel: bands.append({"group":label,**agg(sel)})
    by_surface=[]
    for surf in ("Hard","Clay","Grass"):
        for g in groups:
            sel=[x for x in rows if x["surface"]==surf and group_of(x["round"])==g]
            if len(sel)>=200:
                by_surface.append({"group":f"{surf} · {g}",**agg(sel)})
    by_format=[{"group":f"Bo{bo} · {g}",
                **agg([x for x in rows if x["best_of"]==bo and group_of(x["round"])==g])}
               for bo in ("3","5") for g in groups
               if len([x for x in rows if x["best_of"]==bo and group_of(x["round"])==g])>=100]
    by_year=[]
    for y in sorted({r["tourney_date"][:4] for r in rows}):
        early=[x for x in rows if x["tourney_date"][:4]==y and group_of(x["round"])==groups[0]]
        by_year.append({"group":y,**agg(early)})
    finals=[r for r in rows if r["round"]=="F"]
    champ=Counter()
    for r in finals:
        champ["no sembrado" if r["_ws"] is None else
              "1–4" if r["_ws"]<=4 else "5–8" if r["_ws"]<=8 else
              "9–16" if r["_ws"]<=16 else "17–32"]+=1
    overall=agg(rows)
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
      "sources_used":sorted(set(sources)),"matches_played":len(rows),
      "excluded":dict(excluded),"overall":overall,"cutoff_tourney_date":cutoff,
      "finals":len(finals),"champion_seed":dict(champ),
      "champion_unseeded_pct":round(champ["no sembrado"]/len(finals),4) if finals else None,
      "limit_label":"Alcance G/M/A jugados (W/O fuera; RET cuenta). Davis Cup sin semillas y Finals RR son otro formato. La semilla es ranking al sorteo, no Elo ni forma. En rondas tardías el no sembrado ya sobrevivió partidos: la sorpresa tardía no es comparable con la de R128 sin ese sesgo. 2026 parcial (corte 2026-05-25).",
      "method":"Sorpresa A: no sembrado vence a sembrado; sorpresa B: semilla de número mayor vence a menor. Por ronda R128-F, grupo, nivel, banda de semilla vs no sembrado, superficie, formato y año temprano; semilla del campeón."},
      "by_round":by_round,"by_group":by_group,"by_level_group":by_level,
      "by_seed_band":bands,"by_surface_group":by_surface,"by_format_group":by_format,
      "by_year_early":by_year}
    dest=REPO/"docs/data/atp_seed_upsets.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),dict(excluded),overall,cutoff)
    for r in by_round: print(r)
    print(by_group); print(bands); print(by_level); print("champ",dict(champ),len(finals))
    print("->",dest)
if __name__=="__main__": main()
