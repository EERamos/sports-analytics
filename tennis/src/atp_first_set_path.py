#!/usr/bin/env python3
"""
Dependencia del primer set — ATP 2015-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25 (tourney_date = inicio del torneo, sin fechas exactas).
Verificación: score por sets, best_of, surface y Elo propio pre-partido
(K=32, inicio 1500, orden tourney_date/id/match_num, como piezas 6/125)
verificados. Remontada por ranking ya en pieza de remontadas y momentum
del set decisivo en otra: esta mide dependencia de camino contra la
expectativa Elo previa (residuo), margen del primer set y tasa de set
decisivo según quién ganó el primero.
Método: partidos completados (sin RET/W/O/DEF), sets parseados desde la
perspectiva del ganador. Orientación A = ganador del primer set.
Win% de A, expectativa Elo pre-partido de A, residuo observado-esperado,
set decisivo alcanzado y ganado por A. Cortes: formato Bo3/Bo5,
superficie, brecha Elo de A (favorito/no), margen del primer set
(6-0/1, 6-2/3, 6-4, 7-5, 7-6), nivel y era. Jugadores: win% tras ganar
y tras perder el primer set (mín. 80 en cada rama), con Elo medio rival.
Límites: ganar el primer set señala forma del día además de ventaja
estructural (selección): el residuo es dependencia + señal, no causal.
Elo general sin ajuste por superficie; 2015 arranca en 1500 (quemado
parcial) y 2026 es parcial; score agregado sin secuencia de juegos.
Uso: python3 tennis/src/atp_first_set_path.py
Salida: docs/data/atp_first_set_path.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\(\d+\))?$")
def expected(ra,rb): return 1.0/(1.0+10.0**(-(ra-rb)/400.0))
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    dec=[r for r in sel if r["deciding"]]
    return {"n":n,"a_win_pct":round(statistics.mean(r["a_won"] for r in sel),4),
      "a_expected":round(statistics.mean(r["a_expected"] for r in sel),4),
      "resid_pp":round(100*(statistics.mean(r["a_won"] for r in sel)
                             -statistics.mean(r["a_expected"] for r in sel)),1),
      "deciding_pct":round(statistics.mean(r["deciding"] for r in sel),4),
      "a_deciding_win_pct":round(statistics.mean(r["a_won"] for r in dec),4)
        if dec else None,
      "a_fav_pct":round(statistics.mean(r["a_elo_gap"]>=0 for r in sel),4),
      "sets_per_match":round(statistics.mean(r["sets"] for r in sel),2)}
def margin_label(gw,gl):
    hi,lo=max(gw,gl),min(gw,gl)
    if (hi,lo)==(7,6): return "7-6 (tiebreak)"
    if (hi,lo)==(7,5): return "7-5"
    if hi==6 and lo<=1: return "6-0/6-1"
    if hi==6 and lo<=3: return "6-2/6-3"
    return "6-4"
def main():
    matches=[]
    for year in range(2015,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            matches.append(r)
    matches.sort(key=lambda r:(r["tourney_date"],r["tourney_id"],int(r["match_num"] or 0)))
    elo=defaultdict(lambda:1500.0); rows=[]; excluded=Counter(); names={}
    player=defaultdict(Counter)
    for r in matches:
        score=(r["score"] or "").strip(); w,l=r["winner_id"],r["loser_id"]
        if not w or not l: excluded["sin_id"]+=1; continue
        if any(x in score for x in ("W/O","DEF")): excluded["wo_def"]+=1; continue
        ew,el=elo[w],elo[l]; exp_w=expected(ew,el)
        elo[w]=ew+32*(1-exp_w); elo[l]=el+32*(0-(1-exp_w))
        names[w]=r["winner_name"]; names[l]=r["loser_name"]
        if "RET" in score: excluded["ret"]+=1; continue
        sets=[]
        for tok in score.split():
            mm=SET_RE.match(tok)
            if not mm: sets=None; break
            sets.append((int(mm.group(1)),int(mm.group(2))))
        if not sets or len(sets)<2: excluded["score_no_parseable"]+=1; continue
        a_is_winner=sets[0][0]>sets[0][1]
        ea,eb=(ew,el) if a_is_winner else (el,ew)
        best_of=int(r["best_of"]) if r["best_of"] in ("3","5") else None
        deciding=1 if best_of and len(sets)==best_of else 0
        rows.append({"a_won":1 if a_is_winner else 0,
          "a_expected":expected(ea,eb),"a_elo_gap":ea-eb,
          "surface":r["surface"] or "?","best_of":r["best_of"],
          "level":r["tourney_level"],"year":int(r["tourney_date"][:4]),
          "margin":margin_label(*sets[0]),"deciding":deciding,
          "sets":len(sets)})
        for pid,opp_elo,won_first,won_match in (
                (w,el,1 if a_is_winner else 0,1),(l,ew,0 if a_is_winner else 1,0)):
            p=player[pid]
            branch="won_first" if won_first else "lost_first"
            p[branch+"_n"]+=1; p[branch+"_wins"]+=won_match
            p[branch+"_opp_elo"]+=opp_elo
    overall=agg(rows)
    by_format=[{"group":f"Bo{bo}",**agg([r for r in rows if r["best_of"]==bo])}
               for bo in ("3","5")]
    by_surface=[{"group":s,**agg([r for r in rows if r["surface"]==s])}
                for s in ("Hard","Clay","Grass")
                if any(r["surface"]==s for r in rows)]
    by_gap=[]
    for label,lo,hi in (("A no favorito Elo -200-",-9999,-200),
                        ("A no favorito -199..-100",-200,-100),
                        ("A no favorito -99..-1",-100,0),
                        ("A favorito Elo 0..99",0,100),
                        ("A favorito 100..199",100,200),
                        ("A favorito 200+",200,9999)):
        sel=[r for r in rows if lo<=r["a_elo_gap"]<hi]
        if sel: by_gap.append({"group":label,**agg(sel)})
    by_margin=[{"group":m,**agg([r for r in rows if r["margin"]==m])}
               for m in ("6-0/6-1","6-2/6-3","6-4","7-5","7-6 (tiebreak)")]
    by_format_surface=[]
    for bo in ("3","5"):
        for s in ("Hard","Clay","Grass"):
            sel=[r for r in rows if r["best_of"]==bo and r["surface"]==s]
            if len(sel)>=300:
                by_format_surface.append({"group":f"Bo{bo} · {s}",**agg(sel)})
    by_level=[{"group":lv,**agg([r for r in rows if r["level"]==lv])}
              for lv in ("G","M","A","F","D")
              if sum(r["level"]==lv for r in rows)>=200]
    by_era=[{"group":lab,**agg([r for r in rows if lo<=r["year"]<=hi])}
            for lab,lo,hi in (("2015–2018",2015,2018),("2019–2022",2019,2022),
                              ("2023–2026",2023,2026))]
    players=[]
    for pid,p in player.items():
        if p["won_first_n"]>=80 and p["lost_first_n"]>=80:
            players.append({"player":names[pid],
              "won_first_n":int(p["won_first_n"]),
              "win_after_won_first":round(p["won_first_wins"]/p["won_first_n"],4),
              "lost_first_n":int(p["lost_first_n"]),
              "win_after_lost_first":round(p["lost_first_wins"]/p["lost_first_n"],4),
              "gap":round(p["won_first_wins"]/p["won_first_n"]
                          -p["lost_first_wins"]/p["lost_first_n"],4),
              "opp_elo_won_first":round(p["won_first_opp_elo"]/p["won_first_n"]),
              "opp_elo_lost_first":round(p["lost_first_opp_elo"]/p["lost_first_n"])})
    players.sort(key=lambda x:-x["win_after_lost_first"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25; Elo propio K=32",
      "matches":len(rows),"excluded":dict(excluded),"overall":overall,
      "players_qualified":len(players),
      "limit_label":"Agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; tourney_date es inicio del torneo. Ganar el primer set señala forma del día: el residuo contra Elo es dependencia + señal, no causal. Elo general sin ajuste por superficie, arranque 1500 en 2015. RET/W/O excluidos; score agregado sin secuencia.",
      "method":"Completados 2015-2026; A=ganador del primer set; win% de A contra expectativa Elo pre-partido (residuo pp), set decisivo alcanzado/ganado; formato, superficie, brecha Elo de A, margen del primer set, nivel, era; jugadores 80+ en cada rama."},
      "by_format":by_format,"by_surface":by_surface,"by_gap":by_gap,
      "by_margin":by_margin,"by_format_surface":by_format_surface,
      "by_level":by_level,"by_era":by_era,
      "players_comeback":players[:25],
      "players_front":sorted(players,key=lambda x:-x["win_after_won_first"])[:25]}
    dest=REPO/"docs/data/atp_first_set_path.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),overall,dict(excluded),len(players))
    print(by_format); print(by_surface); print(by_gap); print(by_margin)
    print(by_format_surface); print(by_level); print(by_era)
    print(players[:8]); print(out["players_front"][:5]); print("->",dest)
if __name__=="__main__": main()
