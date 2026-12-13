#!/usr/bin/env python3
"""
Hold rate por altura x superficie — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido; sin velocidad ni punto a punto.
Verificación/pivote: altura-resto (121) midió la frontera saque/resto
con superficie en 4 bandas gruesas; hold-saque (85) fue por sets. Esta
aísla el HOLD (1 - breaks/games de saque) en 5 bandas de altura x 3
superficies y lo descompone en dos canales: break points enfrentados
por game de saque y % de BP salvados. Prima del alto dentro de cada
superficie contra <183 cm e interacción hierba-arcilla (diferencia de
primas). Filas jugador-partido 2016-2026, RET/W/O fuera, altura y
stats completas (misma base que 121).
Límites: agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; altura
redondeada con picos en la fuente; sin ajuste por calidad del restador
ni del cuadro (hierba = cuadros cortos y especialistas); supervivencia.
Uso: python3 tennis/src/atp_hold_height_surface.py
Salida: docs/data/atp_hold_height_surface.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
BANDS=[("<183 cm",0,183),("183–187",183,188),("188–192",188,193),
       ("193–197",193,198),("198+ cm",198,999)]
SURF=[("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def band(ht):
    for label,lo,hi in BANDS:
        if lo<=ht<hi: return label
    return None
def agg(sel):
    if not sel: return {"n":0}
    svgms=sum(r["svgms"] for r in sel); breaks=sum(r["breaks_against"] for r in sel)
    bpf=sum(r["bp_faced"] for r in sel); bps=sum(r["bp_saved"] for r in sel)
    svpt=sum(r["svpt"] for r in sel)
    return {"n":len(sel),"service_games":int(svgms),
      "hold_pct":round(1-breaks/svgms,4) if svgms else None,
      "bp_faced_per_game":round(bpf/svgms,3) if svgms else None,
      "bp_saved_pct":round(bps/bpf,4) if bpf else None,
      "ace_pct":round(sum(r["ace"] for r in sel)/svpt,4),
      "serve_pts_won":round(sum(r["sv_won"] for r in sel)/svpt,4)}
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")): excluded["ret_wo_def"]+=1; continue
            if r["surface"] not in ("Hard","Clay","Grass"):
                excluded["superficie_otra"]+=1; continue
            ok=True; sides=[]
            for pre,ht_key,name in (("w","winner_ht",r["winner_name"]),
                                    ("l","loser_ht",r["loser_name"])):
                ht=fnum(r[ht_key])
                vals={k:fnum(r[f"{pre}_{k}"]) for k in
                      ("ace","svpt","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if ht is None or any(v is None for v in vals.values()) or vals["SvGms"]<=0 or vals["svpt"]<=0:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0: ok=False; break
                sides.append({"player":name,"ht":ht,"band":band(ht),
                  "surface":r["surface"],"ace":vals["ace"],"svpt":vals["svpt"],
                  "sv_won":vals["1stWon"]+vals["2ndWon"],"svgms":vals["SvGms"],
                  "bp_faced":vals["bpFaced"],"bp_saved":vals["bpSaved"],
                  "breaks_against":breaks})
            if not ok: excluded["sin_altura_o_stats"]+=1; continue
            matches+=1; rows.extend(sides)
    cross=[]
    for surf,es in SURF:
        base=None
        for label,lo,hi in BANDS:
            sel=[r for r in rows if r["surface"]==surf and r["band"]==label]
            a=agg(sel)
            if label=="<183 cm": base=a["hold_pct"]
            cross.append({"group":f"{es} · {label}","surface":es,"band":label,
              "premium_pp":round(100*(a["hold_pct"]-base),2) if base is not None else None,**a})
    by_band=[{"group":label,**agg([r for r in rows if r["band"]==label])}
             for label,lo,hi in BANDS]
    by_surf=[{"group":es,**agg([r for r in rows if r["surface"]==surf])}
             for surf,es in SURF]
    prem={c["surface"]:c["premium_pp"] for c in cross if c["band"]=="198+ cm"}
    interaction=round(prem["Hierba"]-prem["Arcilla"],2)
    # jugadores: hold por superficie, 60+ partidos en la superficie
    groups=defaultdict(list)
    for r in rows: groups[(r["player"],r["surface"])].append(r)
    players=[]
    for (name,surf),sel in groups.items():
        if len(sel)<60: continue
        es=dict(SURF)[surf]
        players.append({"player":name,"surface":es,"ht":int(sel[0]["ht"]),**agg(sel)})
    players.sort(key=lambda r:-r["hold_pct"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0. Datos agregados por partido.",
      "matches":matches,"player_rows":len(rows),"excluded":dict(excluded),
      "years":"2016-2026 (2026 parcial, corte 2026-05-25)",
      "tall_premium_pp":prem,"grass_minus_clay_interaction_pp":interaction,
      "limit_label":"Hold = 1 - breaks/games de saque, ponderado por games. Altura redondeada en la fuente. Sin ajuste por calidad del restador ni del cuadro; hierba concentra especialistas y cuadros cortos. Agregado CC BY-NC-SA, corte 2026-05-25; sin velocidad ni punto a punto.",
      "method":"5 bandas de altura x 3 superficies; descomposición BP enfrentados/game y BP salvados; prima contra <183 cm dentro de superficie."},
      "cross":cross,"by_band":by_band,"by_surface":by_surf,"players":players[:40]}
    dest=REPO/"docs/data/atp_hold_height_surface.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"rows",len(rows),"prem",prem,"interaction",interaction)
    for c in cross: print(c)
    print(by_surf); print(players[:6]); print("->",dest)
if __name__=="__main__": main()
