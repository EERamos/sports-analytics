#!/usr/bin/env python3
"""
Saque en partidos que llegan al set decisivo (proxy agregado) — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido.
Verificación/pivote: el marcador permite saber si hubo set decisivo
(3 sets en Bo3, 5 en Bo5), pero SvGms/bpSaved/bpFaced/ace/df son del
partido entero: NO se puede aislar el hold del set decisivo ni de los
anteriores. Proxy declarado: hold de todo el partido en partidos con
decisivo contra partidos sin decisivo (selección incluida: llegar al
decisivo ya implica paridad). Hold = 1-(bpFaced-bpSaved)/SvGms.
Método: grupos por decisivo/Bo3/Bo5/superficie/ganador-perdedor;
jugadores 30+ partidos con decisivo (hold con/sin decisivo y brecha);
persistencia de la brecha entre mitades temporales (2016-2020/2021-2026).
Límites: agregado CC BY-NC-SA corte 2026-05-25; RET/W/O excluidos;
2026 parcial; el proxy mezcla sets y selección, no fatiga causal.
Uso: python3 tennis/src/atp_deciding_set_serve_proxy.py
Salida: docs/data/atp_deciding_serve.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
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
def agg(sel):
    svg=sum(r["svgms"] for r in sel); svpt=sum(r["svpt"] for r in sel)
    breaks=sum(r["bp_faced"]-r["bp_saved"] for r in sel)
    return {"n":len(sel),"hold_pct":round(1-breaks/svg,4) if svg else None,
      "bp_faced_per_svgm":round(sum(r["bp_faced"] for r in sel)/svg,3) if svg else None,
      "bp_save_pct":round(sum(r["bp_saved"] for r in sel)/sum(r["bp_faced"] for r in sel),4) if sum(r["bp_faced"] for r in sel) else None,
      "first_in_pct":round(sum(r["first_in"] for r in sel)/svpt,4) if svpt else None,
      "serve_pts_won":round(sum(r["sv_won"] for r in sel)/svpt,4) if svpt else None,
      "ace_per_svpt":round(sum(r["ace"] for r in sel)/svpt,4) if svpt else None,
      "df_per_svpt":round(sum(r["df"] for r in sel)/svpt,4) if svpt else None,
      "svgms":int(svg)}
def main():
    rows=[]; excluded=Counter(); matches=0; dec_matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")):
                excluded["ret_wo_def"]+=1; continue
            sets=len(re.findall(r"\d+-\d+",score))
            best=int(r["best_of"]) if r["best_of"] in ("3","5") else None
            if not best or sets<2: excluded["sin_marcador"]+=1; continue
            deciding=sets==best
            ok=True; sides=[]
            for pre,name,won in (("w",r["winner_name"],1),("l",r["loser_name"],0)):
                vals={k:fnum(r[f"{pre}_{k}"]) for k in
                      ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if any(v is None for v in vals.values()) or vals["SvGms"]<=0 or vals["svpt"]<=0:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0 or breaks>vals["SvGms"]: ok=False; break
                sides.append({"player":name,"year":year,"won":won,"deciding":deciding,
                  "best_of":best,"surface":r["surface"] or "?",
                  "svgms":vals["SvGms"],"svpt":vals["svpt"],"ace":vals["ace"],"df":vals["df"],
                  "first_in":vals["1stIn"],"sv_won":vals["1stWon"]+vals["2ndWon"],
                  "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"]})
            if not ok: excluded["sin_saque_valido"]+=1; continue
            matches+=1; dec_matches+=deciding; rows.extend(sides)
    groups=[]
    for label,sel in (("Con set decisivo (partido entero)",[r for r in rows if r["deciding"]]),
                      ("Sin set decisivo",[r for r in rows if not r["deciding"]]),
                      ("Bo3 con decisivo",[r for r in rows if r["deciding"] and r["best_of"]==3]),
                      ("Bo3 sin decisivo",[r for r in rows if not r["deciding"] and r["best_of"]==3]),
                      ("Bo5 con decisivo (5 sets)",[r for r in rows if r["deciding"] and r["best_of"]==5]),
                      ("Bo5 sin decisivo",[r for r in rows if not r["deciding"] and r["best_of"]==5]),
                      ("Ganador, con decisivo",[r for r in rows if r["deciding"] and r["won"]]),
                      ("Perdedor, con decisivo",[r for r in rows if r["deciding"] and not r["won"]]),
                      ("Ganador, sin decisivo",[r for r in rows if not r["deciding"] and r["won"]]),
                      ("Perdedor, sin decisivo",[r for r in rows if not r["deciding"] and not r["won"]])):
        groups.append({"group":label,**agg(sel)})
    surfaces=[]
    for surf in ("Hard","Clay","Grass"):
        for dec,label in ((True,"con decisivo"),(False,"sin decisivo")):
            sel=[r for r in rows if r["surface"]==surf and r["deciding"]==dec]
            if sel: surfaces.append({"group":f"{surf} · {label}",**agg(sel)})
    by_player=defaultdict(list)
    for r in rows: by_player[r["player"]].append(r)
    players=[]
    for name,sel in by_player.items():
        dec=[r for r in sel if r["deciding"]]; no=[r for r in sel if not r["deciding"]]
        if len(dec)<30 or len(no)<30: continue
        a,b=agg(dec),agg(no)
        players.append({"player":name,"dec_matches":len(dec),"no_dec_matches":len(no),
          "hold_dec":a["hold_pct"],"hold_no_dec":b["hold_pct"],
          "gap_pp":round(100*(a["hold_pct"]-b["hold_pct"]),2),
          "bp_save_dec":a["bp_save_pct"],"serve_pts_dec":a["serve_pts_won"],
          "win_pct_dec":round(statistics.mean(r["won"] for r in dec),4)})
    players.sort(key=lambda x:-x["gap_pp"])
    # persistencia brecha mitades
    gaps=[]
    for name,sel in by_player.items():
        vals=[]
        for lo,hi in ((2016,2020),(2021,2026)):
            dec=[r for r in sel if r["deciding"] and lo<=r["year"]<=hi]
            no=[r for r in sel if not r["deciding"] and lo<=r["year"]<=hi]
            if len(dec)<15 or len(no)<15: vals.append(None); continue
            vals.append(agg(dec)["hold_pct"]-agg(no)["hold_pct"])
        if None not in vals: gaps.append(tuple(vals))
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "matches":matches,"deciding_matches":dec_matches,
      "deciding_share":round(dec_matches/matches,4),"player_rows":len(rows),
      "excluded":dict(excluded),"gap_persistence_pairs":len(gaps),
      "gap_persistence_r":corr(gaps),
      "limit_label":"Proxy agregado declarado: el marcador dice si hubo set decisivo, pero SvGms/break points son del partido entero; el hold del set decisivo aislado NO se puede calcular con esta fuente. Comparar partidos con/sin decisivo mezcla selección (paridad, superficie, formato) con cualquier efecto de fatiga. RET/W/O excluidos; 2026 parcial al corte 2026-05-25.",
      "method":"Hold=1-(bpFaced-bpSaved)/SvGms del partido entero; decisivo=3 sets en Bo3 o 5 en Bo5 según marcador; grupos por formato/superficie/resultado; jugadores 30+ con y sin decisivo; persistencia de brecha 2016-2020 vs 2021-2026."},
      "groups":groups,"surfaces":surfaces,"players":players[:30],
      "players_bottom":players[-10:]}
    dest=REPO/"docs/data/atp_deciding_serve.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,dec_matches,dict(excluded));print(groups);print(surfaces)
    print(players[:10]);print(players[-5:]);print("gap persist",len(gaps),corr(gaps))
    print("->",dest)
if __name__=="__main__": main()
