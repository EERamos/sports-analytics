#!/usr/bin/env python3
"""
Conversión de break point por estilo de restador (agregado) — ATP 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25, solo agregados de partido.
Verificación/pivote: break points (41) midió salvados contra el nivel de
saque propio del servidor; clutch (14) el delta agregado. Aquí el espejo
por el lado del restador: conversión = 1 - bpSaved/bpFaced del rival,
agrupada por estilo del restador. Sin secuencia punto a punto: no hay
estado 15-40/30-40, tipo de saque en el BP ni colocación del resto.
Método: filas restador-partido 2016-2026 (RET/W/O/DEF fuera, stats
completas). Estilo: altura del restador (winner_ht/loser_ht, cm),
mano, superficie, y cuartil de resto al segundo saque del jugador
(agregado 2016-2026, en muestra: correlación mecánica declarada).
Conversión contra % de puntos de resto ganados (brecha BP) por grupo;
jugadores con 500+ BP: conversión, resto ganado y residuo.
Límites: agregado, sin punto a punto; el estilo por cuartil se define
con los mismos partidos (no es predicción); altura falta en parte de
la caché (se reporta cobertura); corte 2026-05-25.
Uso: python3 tennis/src/atp_break_point_conversion_returner_style.py
Salida: docs/data/atp_bp_conversion_style.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF={"Hard":"Dura","Clay":"Arcilla","Grass":"Hierba"}
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    if not sel: return {"n":0}
    bp=sum(r["bp_faced_opp"] for r in sel); saved=sum(r["bp_saved_opp"] for r in sel)
    ret_pts=sum(r["ret_pts"] for r in sel); ret_won=sum(r["ret_won"] for r in sel)
    sec_pts=sum(r["sec_ret_pts"] for r in sel); sec_won=sum(r["sec_ret_won"] for r in sel)
    conv=1-saved/bp if bp else None; rw=ret_won/ret_pts if ret_pts else None
    return {"n":len(sel),"break_points":int(bp),
      "conversion_pct":round(conv,4) if conv is not None else None,
      "return_won_pct":round(rw,4) if rw is not None else None,
      "bp_gap_pp":round(100*(conv-rw),2) if conv is not None and rw is not None else None,
      "second_return_won_pct":round(sec_won/sec_pts,4) if sec_pts else None}
def height_band(h):
    if h is None: return None
    return "Bajo (<185 cm)" if h<185 else "Medio (185–192 cm)" if h<=192 else "Alto (193+ cm)"
def main():
    rows=[]; excluded=Counter(); matches=0; ht_present=0; ht_total=0
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                matches+=1; score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                if r["surface"] not in SURF: excluded["superficie"]+=1; continue
                # cada jugador como restador: stats del rival al saque
                for me,opp in (("winner","loser"),("loser","winner")):
                    pre="w" if opp=="winner" else "l"
                    v={k:fnum(r[f"{pre}_{k}"]) for k in
                       ("svpt","1stIn","1stWon","2ndWon","bpSaved","bpFaced")}
                    if any(x is None for x in v.values()) or v["svpt"]<=0:
                        excluded["stats_incompletas"]+=1; continue
                    ht=fnum(r[f"{me}_ht"]); ht_total+=1; ht_present+= ht is not None
                    first_pts=v["1stIn"]; sec_pts=v["svpt"]-v["1stIn"]
                    rows.append({"player":r[f"{me}_name"],"surface":SURF[r["surface"]],
                      "hand":"Zurdo" if r[f"{me}_hand"]=="L" else "Diestro" if r[f"{me}_hand"]=="R" else "?",
                      "height":height_band(ht),
                      "bp_faced_opp":v["bpFaced"],"bp_saved_opp":v["bpSaved"],
                      "ret_pts":v["svpt"],
                      "ret_won":(first_pts-v["1stWon"])+(sec_pts-v["2ndWon"]),
                      "sec_ret_pts":sec_pts,"sec_ret_won":sec_pts-v["2ndWon"]})
    # cuartil de resto al segundo por jugador (en muestra, declarado)
    pp=defaultdict(list)
    for r in rows: pp[r["player"]].append(r)
    style={}
    for p,sel in pp.items():
        sec=sum(r["sec_ret_pts"] for r in sel)
        if sec>=1500: style[p]=sum(r["sec_ret_won"] for r in sel)/sec
    vals=sorted(style.values())
    def quartile(v):
        q=[vals[len(vals)//4],vals[len(vals)//2],vals[3*len(vals)//4]]
        return "Q1 resto 2º débil" if v<=q[0] else "Q2" if v<=q[1] else "Q3" if v<=q[2] else "Q4 resto 2º fuerte"
    for r in rows:
        r["style_q"]=quartile(style[r["player"]]) if r["player"] in style else None
    def groups(sel,key,order,min_bp=1):
        mp=defaultdict(list)
        for r in sel:
            if r[key] is not None: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order
                if sum(x["bp_faced_opp"] for x in mp.get(k,[]))>=min_bp]
    surf_height=[]
    for s in ("Dura","Arcilla","Hierba"):
        for h in ("Bajo (<185 cm)","Medio (185–192 cm)","Alto (193+ cm)"):
            sel=[r for r in rows if r["surface"]==s and r["height"]==h]
            if sum(r["bp_faced_opp"] for r in sel)>=1000:
                surf_height.append({"group":f"{s} · {h}","surface":s,"height":h,**agg(sel)})
    players=[]
    for p,sel in pp.items():
        a=agg(sel)
        if a["break_points"]>=500:
            players.append({"name":p,"matches":len(sel),**a})
    players.sort(key=lambda x:-x["bp_gap_pp"])
    out={"meta":{"source":"Sackmann/Tennis Abstract CC BY-NC-SA 4.0, espejo corte 2026-05-25, agregados",
        "matches_read":matches,"returner_rows":len(rows),"excluded":dict(excluded),
        "height_coverage":round(ht_present/ht_total,4) if ht_total else None,
        "style_players":len(style),"overall":agg(rows),
        "limit_label":"Conversión por estilo del restador (41 fue salvados vs nivel propio); sin punto a punto ni estado del juego; cuartil de estilo en muestra; corte 2026-05-25."},
      "by_height":groups(rows,"height",["Bajo (<185 cm)","Medio (185–192 cm)","Alto (193+ cm)"]),
      "by_hand":groups(rows,"hand",["Diestro","Zurdo"]),
      "by_surface":groups(rows,"surface",["Dura","Arcilla","Hierba"]),
      "surface_x_height":surf_height,
      "by_style_quartile":groups(rows,"style_q",["Q1 resto 2º débil","Q2","Q3","Q4 resto 2º fuerte"]),
      "players":players}
    dest=REPO/"docs/data/atp_bp_conversion_style.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_height","by_hand","by_surface","surface_x_height","by_style_quartile"):
        print(k,out[k])
    print("players top gap",players[:5]); print("players bottom",players[-5:])
if __name__=="__main__": main()
