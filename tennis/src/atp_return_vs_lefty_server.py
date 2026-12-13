#!/usr/bin/env python3
"""
Resto contra sacador zurdo, agregado — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido.
Verificación/pivote: la posición de resto y la dirección del saque NO
existen en la caché (49 columnas: sin coordenadas, sin wide/body/T, sin
punto a punto), así que no se estima ninguna de las dos. Pivote
agregado declarado: ¿cuánto cuesta restar contra un sacador ZURDO (la
dirección natural de su saque es otra, pero eso no se observa)?
Zurdos-altura (29) fue el jugador zurdo en general y estilos (25) el
residuo de victorias zurdo/diestro; conversión BP (157) fue la mano del
RESTADOR. Aquí es la mano del SACADOR sobre el resto: puntos de resto
ganados (1º/2º), breaks por game de resto y conversión de BP, por
superficie y mano del restador.
Límites: agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; sin
ajuste por calidad del sacador (los zurdos que sobreviven al circuito
no son una muestra aleatoria); el punto de resto al 2º incluye la
doble falta rival; asociación.
Uso: python3 tennis/src/atp_return_vs_lefty_server.py
Salida: docs/data/atp_return_lefty_server.json · Solo biblioteca estándar.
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
    second_pts=svpt-first_in; svgms=sum(r["svgms"] for r in sel)
    bpf=sum(r["bp_faced"] for r in sel); breaks=sum(r["breaks"] for r in sel)
    return {"n":len(sel),"return_pts":int(svpt),
      "return_won_pct":round(sum(r["ret_won"] for r in sel)/svpt,4),
      "return_vs_1st_pct":round(sum(r["ret1_won"] for r in sel)/first_in,4) if first_in else None,
      "return_vs_2nd_pct":round(sum(r["ret2_won"] for r in sel)/second_pts,4) if second_pts else None,
      "break_per_game":round(breaks/svgms,4) if svgms else None,
      "bp_conversion_pct":round(breaks/bpf,4) if bpf else None,
      "ace_against_pct":round(sum(r["ace_against"] for r in sel)/svpt,4)}
def main():
    rows=[]; excluded=Counter(); matches=0; hands=Counter()
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")): excluded["ret_wo_def"]+=1; continue
            if r["surface"] not in ("Hard","Clay","Grass"):
                excluded["superficie_otra"]+=1; continue
            ok=True; sides=[]
            for ret,opp in (("w","l"),("l","w")):
                server_hand=r[f"{'winner' if opp=='w' else 'loser'}_hand"]
                returner_hand=r[f"{'winner' if ret=='w' else 'loser'}_hand"]
                hands[server_hand]+=1
                vals={k:fnum(r[f"{opp}_{k}"]) for k in
                      ("ace","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if server_hand not in ("L","R") or returner_hand not in ("L","R") \
                   or any(v is None for v in vals.values()) \
                   or vals["svpt"]<=0 or vals["SvGms"]<=0 or vals["1stIn"]>vals["svpt"]:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0: ok=False; break
                sides.append({"returner":r[f"{'winner' if ret=='w' else 'loser'}_name"],
                  "server_hand":server_hand,"returner_hand":returner_hand,
                  "surface":r["surface"],"svpt":vals["svpt"],
                  "first_in":vals["1stIn"],
                  "ret_won":vals["svpt"]-vals["1stWon"]-vals["2ndWon"],
                  "ret1_won":vals["1stIn"]-vals["1stWon"],
                  "ret2_won":(vals["svpt"]-vals["1stIn"])-vals["2ndWon"],
                  "svgms":vals["SvGms"],"bp_faced":vals["bpFaced"],
                  "breaks":breaks,"ace_against":vals["ace"]})
            if not ok: excluded["sin_mano_o_stats"]+=1; continue
            matches+=1; rows.extend(sides)
    def sel(hand=None,surf=None,rhand=None):
        return [r for r in rows if (hand is None or r["server_hand"]==hand)
                and (surf is None or r["surface"]==surf)
                and (rhand is None or r["returner_hand"]==rhand)]
    by_server=[{"group":"Contra sacador zurdo",**agg(sel("L"))},
               {"group":"Contra sacador diestro",**agg(sel("R"))}]
    cross=[]; gaps={}
    for surf,es in SURF:
        left,right=agg(sel("L",surf)),agg(sel("R",surf))
        gaps[es]=round(100*(left["return_won_pct"]-right["return_won_pct"]),2)
        cross.append({"group":f"{es} · contra zurdo","surface":es,**left})
        cross.append({"group":f"{es} · contra diestro","surface":es,**right})
    by_hands=[]
    for rh,rl in (("R","Restador diestro"),("L","Restador zurdo")):
        for sh,sl in (("L","contra zurdo"),("R","contra diestro")):
            by_hands.append({"group":f"{rl} {sl}",**agg(sel(sh,rhand=rh))})
    groups=defaultdict(list)
    for r in rows:
        if r["server_hand"]=="L": groups[r["returner"]].append(r)
    players=[{"player":name,**agg(s)} for name,s in groups.items() if len(s)>=40]
    players.sort(key=lambda r:-r["return_won_pct"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0. Datos agregados por partido.",
      "matches":matches,"returner_rows":len(rows),"excluded":dict(excluded),
      "server_hand_counts":dict(hands),"years":"2016-2026 (2026 parcial, corte 2026-05-25)",
      "return_gap_pp_by_surface":gaps,
      "unavailable":"Posición de resto y dirección del saque no existen en las 49 columnas de la caché (sin coordenadas ni wide/body/T ni punto a punto): no se estiman.",
      "limit_label":"Agregado por partido CC BY-NC-SA, corte 2026-05-25. Sin ajuste por calidad del sacador: los zurdos del circuito son supervivientes seleccionados. El resto al 2º incluye la doble falta rival. Asociación, no el efecto de la dirección del saque (inobservable).",
      "method":"Filas restador-partido 2016-2026; resto ganado 1º/2º, breaks/game y conversión BP por mano del sacador x superficie y mano del restador."},
      "by_server_hand":by_server,"cross_surface":cross,"by_hands":by_hands,
      "returners_vs_lefty":players[:25],"returners_vs_lefty_bottom":players[-10:][::-1]}
    dest=REPO/"docs/data/atp_return_lefty_server.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"rows",len(rows),"gaps",gaps,"hands",dict(hands))
    print(by_server); print(cross); print(by_hands); print(players[:5],players[-3:])
    print("->",dest)
if __name__=="__main__": main()
