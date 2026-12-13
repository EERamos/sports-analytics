#!/usr/bin/env python3
"""
Segundo saque por estado del marcador (proxy agregado) — ATP 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25, solo agregados.
Verificación de campos: la caché trae 49 columnas (score, best_of, round,
w/l ace/df/svpt/1stIn/1stWon/2ndWon/SvGms/bpSaved/bpFaced...). NO hay
velocidad de saque, colocación ni secuencia punto a punto: no se puede
saber si un segundo cayó en 30-40 o en break point. Pivote declarado:
proxy de estado por el marcador final de sets (parseado de score):
rutina (sets corridos sin tiebreak), con tiebreak, set decisivo, y margen
del set final; segundo saque del partido entero en cada estado.
Distinto de: segundo saque global (pieza 23), hold en decisivo (105),
break points (41) y costo de doble falta (89): aquí la pregunta es si el
segundo se achica cuando el partido se aprieta.
Método: filas jugador-partido 2016-2026 (RET/W/O/DEF fuera, stats
completas, score parseable); segundos=svpt-1stIn (incluye DF);
2º ganado=2ndWon/segundos; DF%=df/segundos; 1º dentro=1stIn/svpt
(riesgo del primero como contexto). Grupos por estado, estado x
superficie, ganador/perdedor x estado; jugador: brecha 2º ganado
apretado (decisivo o tiebreak) contra rutina, 25+ partidos en cada
lado, encogida n/(n+25) sobre partidos del lado apretado.
Límites: proxy ex-post con selección (partido apretado = paridad y mejor
resto rival); agregado de partido entero, no punto a punto; sin velocidad
ni colocación; corte 2026-05-25.
Uso: python3 tennis/src/atp_second_serve_score_state_proxy.py
Salida: docs/data/atp_second_serve_score_state.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF={"Hard":"Dura","Clay":"Arcilla","Grass":"Hierba"}
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def parse_score(score,best_of):
    sets=[]
    for tok in (score or "").split():
        m=SET_RE.match(tok)
        if not m: return None
        sets.append((int(m.group(1)),int(m.group(2)),m.group(3) is not None))
    if not sets: return None
    deciding=len(sets)==(5 if best_of==5 else 3)
    tiebreaks=sum(1 for _,_,tb in sets if tb)
    if deciding: state="Set decisivo"
    elif tiebreaks: state="Con tiebreak, sin decisivo"
    else: state="Rutina (corridos, sin TB)"
    fw,fl,_=sets[-1]
    margin=abs(fw-fl)
    final="Final apretado (margen ≤2)" if margin<=2 else "Final claro (margen 3+)"
    return state,tiebreaks,final
def agg(sel):
    if not sel: return {"n":0}
    sv=sum(r["svpt"] for r in sel); sec=sum(r["second"] for r in sel)
    return {"n":len(sel),
      "first_in_pct":round(sum(r["first_in"] for r in sel)/sv,4),
      "second_won_pct":round(sum(r["second_won"] for r in sel)/sec,4) if sec else None,
      "df_pct_second":round(sum(r["df"] for r in sel)/sec,4) if sec else None,
      "ace_pct":round(sum(r["ace"] for r in sel)/sv,4),
      "bp_faced_per_game":round(sum(r["bp_faced"] for r in sel)/sum(r["sv_gms"] for r in sel),3)}
def main():
    rows=[]; excluded=Counter(); matches=0; header=None
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f); header=reader.fieldnames
            for r in reader:
                matches+=1; score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                if r["surface"] not in SURF: excluded["superficie"]+=1; continue
                parsed=parse_score(score,int(fnum(r["best_of"]) or 3))
                if parsed is None: excluded["score_no_parseable"]+=1; continue
                state,tiebreaks,final=parsed
                for pre,name,won in (("w",r["winner_name"],1),("l",r["loser_name"],0)):
                    v={k:fnum(r[f"{pre}_{k}"]) for k in
                       ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpFaced")}
                    if any(x is None for x in v.values()) or v["svpt"]<=0 or v["SvGms"]<=0 \
                       or v["svpt"]-v["1stIn"]<=0:
                        excluded["sin_stats"]+=1; continue
                    rows.append({"name":name,"won":won,"surface":SURF[r["surface"]],
                      "state":state,"tiebreaks":tiebreaks,"final":final,
                      "svpt":v["svpt"],"first_in":v["1stIn"],"second":v["svpt"]-v["1stIn"],
                      "second_won":v["2ndWon"],"df":v["df"],"ace":v["ace"],
                      "bp_faced":v["bpFaced"],"sv_gms":v["SvGms"]})
    states=["Rutina (corridos, sin TB)","Con tiebreak, sin decisivo","Set decisivo"]
    by_state=[{"group":s,**agg([r for r in rows if r["state"]==s])} for s in states]
    by_tb=[{"group":f"Tiebreaks en el partido: {k}",
            **agg([r for r in rows if min(r["tiebreaks"],2)==k])} for k in (0,1,2)]
    by_final=[{"group":s,**agg([r for r in rows if r["final"]==s])}
              for s in ("Final apretado (margen ≤2)","Final claro (margen 3+)")]
    state_surface=[]
    for surf in ("Dura","Arcilla","Hierba"):
        for s in states:
            sel=[r for r in rows if r["surface"]==surf and r["state"]==s]
            if len(sel)>=300:
                state_surface.append({"group":f"{surf} · {s}","surface":surf,"state":s,**agg(sel)})
    state_won=[]
    for label,won in (("Ganador",1),("Perdedor",0)):
        for s in states:
            sel=[r for r in rows if r["won"]==won and r["state"]==s]
            state_won.append({"group":f"{label} · {s}",**agg(sel)})
    players=[]
    mp=defaultdict(lambda:{"tight":[],"routine":[]})
    for r in rows:
        mp[r["name"]]["routine" if r["state"].startswith("Rutina") else "tight"].append(r)
    for name,d in mp.items():
        if len(d["tight"])>=25 and len(d["routine"])>=25:
            t,ro=agg(d["tight"]),agg(d["routine"])
            diff=100*(t["second_won_pct"]-ro["second_won_pct"])
            players.append({"name":name,"n_tight":len(d["tight"]),"n_routine":len(d["routine"]),
              "second_tight_pct":t["second_won_pct"],"second_routine_pct":ro["second_won_pct"],
              "diff_pp":round(diff,2),
              "diff_shrunk_pp":round(diff*len(d["tight"])/(len(d["tight"])+25),2),
              "df_tight_pct":t["df_pct_second"],"df_routine_pct":ro["df_pct_second"]})
    players.sort(key=lambda x:-x["diff_shrunk_pp"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25; solo agregados",
        "columns":len(header or []),"matches_seen":matches,"player_rows":len(rows),
        "excluded":dict(excluded),"overall":agg(rows),
        "speed_fields":"49 columnas sin velocidad/colocación de saque ni secuencia punto a punto",
        "limit_label":"Proxy ex-post por marcador de sets: sin velocidad, sin 30-40/break point observable; selección por paridad; corte 2026-05-25."},
      "by_state":by_state,"by_tiebreaks":by_tb,"by_final_margin":by_final,
      "state_x_surface":state_surface,"state_x_won":state_won,"players":players}
    dest=REPO/"docs/data/atp_second_serve_score_state.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_state","by_tiebreaks","by_final_margin","state_x_surface","state_x_won"):
        print(k,out[k])
    print("players top",players[:5]); print("players bottom",players[-5:])
if __name__=="__main__": main()
