#!/usr/bin/env python3
"""
Zurdo contra zurdo, agregado por tipo de duelo — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido (49 columnas, sin punto a punto
ni dirección del saque).
Verificación/pivote: resto contra zurdo (165) miró al restador en
duelos mixtos; hold zurdo por superficie (169) al sacador zurdo contra
cualquiera; zurdos-altura (29) al jugador. Ninguna aisló el duelo
zurdo-zurdo como tipo de partido. Aquí: partidos LL vs mixto LR vs RR,
con saque agregado de AMBOS jugadores (hold, BP/game, aces, dobles,
puntos de saque 1º/2º), duración y sets, por superficie; y filas de
jugador zurdo en LL contra LR (¿desaparece su saque?) con control
diestro en RR contra LR.
Límites: agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; LL es
raro y seleccionado (los zurdos del circuito son supervivientes);
sin ajuste por calidad; asociación.
Uso: python3 tennis/src/atp_lefty_vs_lefty_matchup.py
Salida: docs/data/atp_lefty_vs_lefty.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF=[("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg_matches(sel):
    if not sel: return {"n":0}
    svpt=sum(r["svpt"] for r in sel); first_in=sum(r["first_in"] for r in sel)
    svgms=sum(r["svgms"] for r in sel); bpf=sum(r["bp_faced"] for r in sel)
    breaks=sum(r["breaks"] for r in sel)
    mins=[r["minutes"] for r in sel if r["minutes"]]
    return {"n":len(sel),"serve_games":int(svgms),"serve_pts":int(svpt),
      "hold_pct":round(1-breaks/svgms,4) if svgms else None,
      "bp_faced_per_game":round(bpf/svgms,4) if svgms else None,
      "bp_saved_pct":round(1-breaks/bpf,4) if bpf else None,
      "serve_pts_won_pct":round(sum(r["won"] for r in sel)/svpt,4),
      "first_in_pct":round(first_in/svpt,4),
      "first_won_pct":round(sum(r["first_won"] for r in sel)/first_in,4) if first_in else None,
      "second_won_pct":round(sum(r["second_won"] for r in sel)/(svpt-first_in),4) if svpt>first_in else None,
      "ace_pct":round(sum(r["ace"] for r in sel)/svpt,4),
      "df_pct":round(sum(r["df"] for r in sel)/svpt,4),
      "minutes_mean":round(statistics.mean(mins),1) if mins else None,
      "sets_mean":round(statistics.mean(r["sets"] for r in sel),2),
      "serve_pts_per_game":round(svpt/svgms,2) if svgms else None}
def main():
    matches=[]; player_rows=[]; excluded=Counter()
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")):
                excluded["ret_wo_def"]+=1; continue
            if r["surface"] not in ("Hard","Clay","Grass"):
                excluded["superficie_otra"]+=1; continue
            hands=(r["winner_hand"],r["loser_hand"])
            if any(h not in ("L","R") for h in hands):
                excluded["sin_mano"]+=1; continue
            ok=True; sides=[]
            for srv in ("w","l"):
                vals={k:fnum(r[f"{srv}_{k}"]) for k in
                      ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if any(v is None for v in vals.values()) or vals["svpt"]<=0 \
                   or vals["SvGms"]<=0 or vals["1stIn"]>vals["svpt"]:
                    ok=False; break
                breaks=vals["bpFaced"]-vals["bpSaved"]
                if breaks<0: ok=False; break
                sides.append({"name":r[f"{'winner' if srv=='w' else 'loser'}_name"],
                  "hand":r[f"{'winner' if srv=='w' else 'loser'}_hand"],
                  "svpt":vals["svpt"],"first_in":vals["1stIn"],
                  "first_won":vals["1stWon"],"second_won":vals["2ndWon"],
                  "won":vals["1stWon"]+vals["2ndWon"],"svgms":vals["SvGms"],
                  "bp_faced":vals["bpFaced"],"breaks":breaks,
                  "ace":vals["ace"],"df":vals["df"]})
            if not ok: excluded["sin_stats"]+=1; continue
            kind="LL" if hands==("L","L") else "RR" if hands==("R","R") else "LR"
            sets=len([s for s in score.split() if "-" in s])
            m={"kind":kind,"surface":r["surface"],"sets":sets,
               "minutes":fnum(r["minutes"])}
            for k in ("svpt","first_in","first_won","second_won","won",
                      "svgms","bp_faced","breaks","ace","df"):
                m[k]=sum(s[k] for s in sides)
            matches.append(m)
            for s in sides:
                player_rows.append({**s,"kind":kind,"surface":r["surface"],
                                    "sets":sets,"minutes":None})
    labels={"LL":"Zurdo vs zurdo (LL)","LR":"Mixto (LR)","RR":"Diestro vs diestro (RR)"}
    by_kind=[{"group":labels[k],"kind":k,
              **agg_matches([m for m in matches if m["kind"]==k])}
             for k in ("LL","LR","RR")]
    cross=[]
    for surf,es in SURF:
        for k in ("LL","LR","RR"):
            sel=[m for m in matches if m["kind"]==k and m["surface"]==surf]
            if sel: cross.append({"group":f"{es} · {k}","surface":es,"kind":k,
                                  **agg_matches(sel)})
    def prow(hand,kind,label):
        sel=[r for r in player_rows if r["hand"]==hand and r["kind"]==kind]
        return {"group":label,"hand":hand,"kind":kind,**agg_matches(sel)}
    player_context=[prow("L","LL","Zurdo en LL"),prow("L","LR","Zurdo en LR"),
                    prow("R","LR","Diestro en LR"),prow("R","RR","Diestro en RR")]
    groups=defaultdict(list)
    for r in player_rows:
        if r["hand"]=="L" and r["kind"]=="LL": groups[r["name"]].append(r)
    players=[{"player":name,**agg_matches(s)} for name,s in groups.items() if len(s)>=15]
    players.sort(key=lambda r:-r["n"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0. Datos agregados por partido.",
      "matches":len(matches),"excluded":dict(excluded),
      "years":"2016-2026 (2026 parcial, corte 2026-05-25)",
      "ll_share":round(by_kind[0]["n"]/len(matches),4),
      "limit_label":"Agregado por partido CC BY-NC-SA, corte 2026-05-25. Saque agregado de ambos jugadores por tipo de duelo; hold = 1 - breaks/games de saque. LL es raro y seleccionado; sin ajuste por calidad ni dirección del saque. Asociación.",
      "method":"Partidos LL/LR/RR 2016-2026; hold, BP/game, aces/dobles, duración y sets por duelo y superficie; filas de jugador zurdo LL vs LR con control diestro."},
      "by_kind":by_kind,"cross_surface":cross,
      "player_context":player_context,"lefties_in_ll":players}
    dest=REPO/"docs/data/atp_lefty_vs_lefty.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",len(matches),dict(excluded))
    print(by_kind); print(cross); print(player_context); print(players)
    print("->",dest)
if __name__=="__main__": main()
