#!/usr/bin/env python3
"""
Retiros y walkovers por ronda ATP 2015-2026 (Sackmann).
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (caché, corte
2026-05-25). Retiros generales ya en pieza 33: esta corta por ronda.
Verificación: round (R128..F, RR, BR), tourney_level (G/M/A/D), surface,
best_of y score con RET/W/O/DEF verificados en caché 2015-2026.
Método: RET sobre partidos empezados (total-W/O), W/O sobre programados,
no-completado (RET+W/O+DEF) sobre programados. Rondas en orden de cuadro;
grupos de ronda (temprana R128-R32, media R16-QF, final SF-F, RR/BR
aparte). Cruces ronda x nivel (Grand Slam/Masters/resto), superficie x
grupo de ronda, Bo5 vs Bo3 por grupo, tendencia anual temprana vs tardía,
cuota de todos los RET/W/O que cae en cada ronda (exposición: las rondas
tempranas tienen más partidos) y minutos medios del RET por ronda.
Límites: sin causa médica; agregados sin secuencia; 2026 parcial
(corte en meta); RR/BR son formatos distintos, no rondas de cuadro.
Uso: python3 tennis/src/atp_retirement_round.py
Salida: docs/data/atp_retirement_round.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ORDER=["R128","R64","R32","R16","QF","SF","F","RR","BR"]
LABEL={"R128":"R128","R64":"R64","R32":"R32","R16":"Octavos (R16)","QF":"Cuartos (QF)",
       "SF":"Semifinal (SF)","F":"Final (F)","RR":"Round robin (RR)","BR":"Bronce (BR)"}
def code_of(score):
    s=(score or "").upper()
    return "RET" if "RET" in s else "WO" if "W/O" in s else "DEF" if "DEF" in s else None
def group_of(rnd):
    if rnd in ("R128","R64","R32"): return "Temprana (R128–R32)"
    if rnd in ("R16","QF"): return "Media (R16–QF)"
    if rnd in ("SF","F"): return "Tardía (SF–F)"
    return "RR/BR (formato aparte)"
def agg(sel,total_ret,total_wo):
    n=len(sel); ret=sum(r["_code"]=="RET" for r in sel); wo=sum(r["_code"]=="WO" for r in sel)
    de=sum(r["_code"]=="DEF" for r in sel); started=n-wo
    mins=[r["_minutes"] for r in sel if r["_code"]=="RET" and r["_minutes"] is not None]
    return {"n":n,"started":started,"ret":ret,"wo":wo,"def":de,
      "ret_rate_started":round(ret/started,4) if started else None,
      "wo_rate_scheduled":round(wo/n,4) if n else None,
      "incomplete_rate":round((ret+wo+de)/n,4) if n else None,
      "share_of_all_ret":round(ret/total_ret,4) if total_ret else None,
      "share_of_all_wo":round(wo/total_wo,4) if total_wo else None,
      "ret_minutes_mean":round(statistics.mean(mins),1) if mins else None,
      "ret_minutes_n":len(mins)}
def main():
    rows=[]; sources=[]
    for p in sorted(CACHE.glob("atp_matches_*.csv")):
        src=p.with_suffix(".source.txt")
        sources.append(src.read_text(encoding="utf-8").strip() if src.exists() else p.name)
        with p.open(encoding="utf-8",newline="") as f:
            for r in csv.DictReader(f):
                r["_code"]=code_of(r["score"])
                try: r["_minutes"]=float(r["minutes"])
                except (TypeError,ValueError): r["_minutes"]=None
                rows.append(r)
    total=len(rows); codes=Counter(r["_code"] for r in rows)
    started=total-codes["WO"]; cutoff=max(r["tourney_date"] for r in rows)
    rounds_present=[r for r in ORDER if any(x["round"]==r for x in rows)]
    other=sorted({r["round"] for r in rows}-set(ORDER))
    by_round=[{"group":LABEL[r],"round":r,**agg([x for x in rows if x["round"]==r],codes["RET"],codes["WO"])}
              for r in rounds_present]
    groups=["Temprana (R128–R32)","Media (R16–QF)","Tardía (SF–F)","RR/BR (formato aparte)"]
    by_group=[{"group":g,**agg([x for x in rows if group_of(x["round"])==g],codes["RET"],codes["WO"])}
              for g in groups if any(group_of(x["round"])==g for x in rows)]
    level_label={"G":"Grand Slam (G)","M":"Masters 1000 (M)","A":"ATP 250/500 (A)","D":"Davis Cup (D)"}
    by_level_round=[]
    for lv in ("G","M","A","D"):
        for g in groups[:3]:
            sel=[x for x in rows if x["tourney_level"]==lv and group_of(x["round"])==g]
            if len(sel)>=100:
                by_level_round.append({"group":f"{level_label.get(lv,lv)} · {g}",
                                       **agg(sel,codes["RET"],codes["WO"])})
    by_surface_group=[]
    for surf in ("Hard","Clay","Grass","Carpet"):
        for g in groups[:3]:
            sel=[x for x in rows if x["surface"]==surf and group_of(x["round"])==g]
            if len(sel)>=200:
                by_surface_group.append({"group":f"{surf} · {g}",**agg(sel,codes["RET"],codes["WO"])})
    by_format=[]
    for bo in ("3","5"):
        for g in groups[:3]:
            sel=[x for x in rows if x["best_of"]==bo and group_of(x["round"])==g]
            if len(sel)>=100:
                by_format.append({"group":f"Bo{bo} · {g}",**agg(sel,codes["RET"],codes["WO"])})
    by_year=[]
    for y in sorted({r["tourney_date"][:4] for r in rows}):
        early=[x for x in rows if x["tourney_date"][:4]==y and group_of(x["round"])==groups[0]]
        late=[x for x in rows if x["tourney_date"][:4]==y and group_of(x["round"])==groups[2]]
        by_year.append({"group":y,"early":agg(early,codes["RET"],codes["WO"]),
                        "late":agg(late,codes["RET"],codes["WO"])})
    final=[x for x in rows if x["round"]=="F"]; semi=[x for x in rows if x["round"]=="SF"]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0",
      "sources_used":sorted(set(sources)),"matches_scheduled":total,"matches_started":started,
      "retirements":codes["RET"],"walkovers":codes["WO"],"defaults":codes["DEF"],
      "ret_rate_started":round(codes["RET"]/started,4),
      "wo_rate_scheduled":round(codes["WO"]/total,4),
      "cutoff_tourney_date":cutoff,"rounds_present":rounds_present,"other_rounds":other,
      "final_agg":agg(final,codes["RET"],codes["WO"]),"semi_agg":agg(semi,codes["RET"],codes["WO"]),
      "limit_label":"Sin causa médica en la fuente: RET mezcla lesión, enfermedad y abandono; W/O no se juega. Agregados sin secuencia. 2026 parcial (corte 2026-05-25). RR/BR no son rondas de cuadro y van aparte.",
      "method":"RET del score sobre empezados (total-W/O); W/O sobre programados; rondas R128-F en orden + RR/BR aparte; grupos temprana/media/tardía; cruces nivel, superficie, formato y año."},
      "by_round":by_round,"by_group":by_group,"by_level_group":by_level_round,
      "by_surface_group":by_surface_group,"by_format_group":by_format,"by_year":by_year}
    dest=REPO/"docs/data/atp_retirement_round.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,started,dict(codes),cutoff,rounds_present,other)
    for r in by_round: print(r)
    print(by_group); print(by_level_round); print(by_format)
    print("->",dest)
if __name__=="__main__": main()
