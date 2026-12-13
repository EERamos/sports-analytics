#!/usr/bin/env python3
"""
Hold del sacador zurdo por superficie — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido.
Verificación/pivote: resto contra zurdo (165) miró al RESTADOR (puntos
de resto ganados); zurdos-altura (29) al jugador zurdo en general;
hold-altura-superficie (161) descompuso hold por altura, no por mano.
Esta pieza es el espejo del SACADOR a nivel game: hold% = 1 -
breaks/games de saque, por mano del sacador x superficie, descompuesto
en BP enfrentados por game y BP salvados, más puntos de saque ganados
1º/2º, aces y dobles faltas. Hold es no lineal en puntos ganados: por
eso no es el simple reverso de la 165. Cruce con mano del restador.
Límites: agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; sin
ajuste por calidad (los zurdos del circuito son supervivientes
seleccionados); sin dirección del saque ni punto a punto; asociación.
Uso: python3 tennis/src/atp_lefty_server_hold_surface.py
Salida: docs/data/atp_lefty_hold_surface.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF=[("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    if not sel: return {"n":0}
    svpt=sum(r["svpt"] for r in sel); first_in=sum(r["first_in"] for r in sel)
    svgms=sum(r["svgms"] for r in sel); bpf=sum(r["bp_faced"] for r in sel)
    breaks=sum(r["breaks"] for r in sel)
    return {"n":len(sel),"serve_games":int(svgms),"serve_pts":int(svpt),
      "hold_pct":round(1-breaks/svgms,4) if svgms else None,
      "bp_faced_per_game":round(bpf/svgms,4) if svgms else None,
      "bp_saved_pct":round(1-breaks/bpf,4) if bpf else None,
      "serve_pts_won_pct":round(sum(r["won"] for r in sel)/svpt,4),
      "first_in_pct":round(first_in/svpt,4),
      "first_won_pct":round(sum(r["first_won"] for r in sel)/first_in,4) if first_in else None,
      "second_won_pct":round(sum(r["second_won"] for r in sel)/(svpt-first_in),4) if svpt>first_in else None,
      "ace_pct":round(sum(r["ace"] for r in sel)/svpt,4),
      "df_pct":round(sum(r["df"] for r in sel)/svpt,4)}
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")):
                excluded["ret_wo_def"]+=1; continue
            if r["surface"] not in ("Hard","Clay","Grass"):
                excluded["superficie_otra"]+=1; continue
            ok=True; sides=[]
            for srv,opp in (("w","l"),("l","w")):
                hand=r[f"{'winner' if srv=='w' else 'loser'}_hand"]
                ohand=r[f"{'winner' if opp=='w' else 'loser'}_hand"]
                vals={k:fnum(r[f"{srv}_{k}"]) for k in
                      ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if hand not in ("L","R") or ohand not in ("L","R") \
                   or any(v is None for v in vals.values()) \
                   or vals["svpt"]<=0 or vals["SvGms"]<=0 or vals["1stIn"]>vals["svpt"]:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0: ok=False; break
                sides.append({"server":r[f"{'winner' if srv=='w' else 'loser'}_name"],
                  "hand":hand,"opp_hand":ohand,"surface":r["surface"],
                  "svpt":vals["svpt"],"first_in":vals["1stIn"],
                  "first_won":vals["1stWon"],"second_won":vals["2ndWon"],
                  "won":vals["1stWon"]+vals["2ndWon"],"svgms":vals["SvGms"],
                  "bp_faced":vals["bpFaced"],"breaks":breaks,
                  "ace":vals["ace"],"df":vals["df"]})
            if not ok: excluded["sin_mano_o_stats"]+=1; continue
            matches+=1; rows.extend(sides)
    def sel(hand=None,surf=None,opp=None):
        return [r for r in rows if (hand is None or r["hand"]==hand)
                and (surf is None or r["surface"]==surf)
                and (opp is None or r["opp_hand"]==opp)]
    by_hand=[{"group":"Sacador zurdo",**agg(sel("L"))},
             {"group":"Sacador diestro",**agg(sel("R"))}]
    cross=[]; gaps={}
    for surf,es in SURF:
        left,right=agg(sel("L",surf)),agg(sel("R",surf))
        gaps[es]=round(100*(left["hold_pct"]-right["hold_pct"]),2)
        cross.append({"group":f"{es} · zurdo","surface":es,**left})
        cross.append({"group":f"{es} · diestro","surface":es,**right})
    by_hands=[]
    for sh,sl in (("L","Zurdo"),("R","Diestro")):
        for oh,ol in (("R","contra diestro"),("L","contra zurdo")):
            by_hands.append({"group":f"{sl} {ol}",**agg(sel(sh,opp=oh))})
    groups=defaultdict(list)
    for r in rows:
        if r["hand"]=="L": groups[r["server"]].append(r)
    players=[{"player":name,**agg(s)} for name,s in groups.items() if len(s)>=80]
    players.sort(key=lambda r:-r["hold_pct"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0. Datos agregados por partido.",
      "matches":matches,"server_rows":len(rows),"excluded":dict(excluded),
      "years":"2016-2026 (2026 parcial, corte 2026-05-25)",
      "hold_gap_pp_by_surface":gaps,
      "limit_label":"Agregado por partido CC BY-NC-SA, corte 2026-05-25. Hold = 1 - breaks/games de saque. Sin ajuste por calidad: los zurdos del circuito son supervivientes seleccionados. Sin dirección del saque ni punto a punto. Asociación.",
      "method":"Filas sacador-partido 2016-2026; hold, BP/game, BP salvados y puntos de saque por mano x superficie y mano del restador."},
      "by_hand":by_hand,"cross_surface":cross,"by_hands":by_hands,
      "lefty_servers":players}
    dest=REPO/"docs/data/atp_lefty_hold_surface.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"rows",len(rows),"gaps",gaps)
    print(by_hand); print(cross); print(by_hands); print(players)
    print("->",dest)
if __name__=="__main__": main()
