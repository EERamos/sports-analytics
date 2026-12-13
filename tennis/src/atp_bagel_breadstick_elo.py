#!/usr/bin/env python3
"""
Bagels y breadsticks por brecha Elo — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Score por sets + Elo propio pre-partido (mismo sistema pieza 6:
inicio 1500, K=32, orden tourney_date/id/match_num, 2015-2026).
Verificación: score trae sets "6-0"/"6-1" desde la perspectiva del ganador
del partido (puede perder un set 0-6); RET/W/O se excluyen del conteo de
sets completos. Sin secuencia de juegos dentro del set.
Método: Elo general pre-partido de ambos (favorito = mayor Elo). Sets
completados parseados (tiebreak entre paréntesis ignorado). Bagel=6-0,
breadstick=6-1, a favor del favorito o del no favorito. Tasas por set y
por partido según brecha |Elo| (0-49...300+), superficie x brecha gruesa,
formato Bo3/Bo5, jugadores que más reparten/reciben (100+ sets, tasa por
set jugado) y probabilidad implícita del favorito por brecha vs victoria.
Límites: agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; Elo propio
sin ajuste por superficie en la brecha principal; sets de RET excluidos
(sesgo si el retiro sigue a un set aplastante, declarado); score agregado.
Uso: python3 tennis/src/atp_bagel_breadstick_elo.py
Salida: docs/data/atp_bagel_elo.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\(\d+\))?$")
def expected(ra,rb): return 1.0/(1.0+10.0**(-(ra-rb)/400.0))
def agg(sel):
    n=len(sel); sets=sum(r["sets"] for r in sel)
    if not n or not sets: return {"n":n,"sets":sets}
    bf=sum(r["bagel_fav"] for r in sel); bu=sum(r["bagel_dog"] for r in sel)
    rf=sum(r["bread_fav"] for r in sel); ru=sum(r["bread_dog"] for r in sel)
    return {"n":n,"sets":sets,"fav_win_pct":round(statistics.mean(r["fav_won"] for r in sel),4),
      "fav_expected":round(statistics.mean(r["fav_expected"] for r in sel),4),
      "bagel_fav":bf,"bagel_dog":bu,"bread_fav":rf,"bread_dog":ru,
      "bagel_per_set":round((bf+bu)/sets,4),"bread_per_set":round((rf+ru)/sets,4),
      "bagel_fav_per_set":round(bf/sets,4),"bagel_dog_per_set":round(bu/sets,4),
      "bread_fav_per_set":round(rf/sets,4),"bread_dog_per_set":round(ru/sets,4),
      "any_bagel_match_pct":round(statistics.mean(r["bagel_fav"]+r["bagel_dog"]>0 for r in sel),4),
      "any_bread_match_pct":round(statistics.mean(r["bread_fav"]+r["bread_dog"]>0 for r in sel),4),
      "sets_per_match":round(sets/n,2)}
def main():
    matches=[]
    for year in range(2015,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            matches.append(r)
    matches.sort(key=lambda r:(r["tourney_date"],r["tourney_id"],int(r["match_num"] or 0)))
    elo=defaultdict(lambda:1500.0); rows=[]; excluded=Counter()
    player=defaultdict(Counter); names={}
    for r in matches:
        score=(r["score"] or "").strip(); w,l=r["winner_id"],r["loser_id"]
        if not w or not l: excluded["sin_id"]+=1; continue
        if any(x in score for x in ("W/O","DEF")): excluded["wo_def"]+=1; continue
        ew,el=elo[w],elo[l]
        # actualizar Elo siempre (RET cuenta como jugado, como pieza 6)
        exp_w=expected(ew,el); elo[w]=ew+32*(1-exp_w); elo[l]=el+32*(0-(1-exp_w))
        if "RET" in score: excluded["ret_sets_excluidos"]+=1; continue
        sets=[]
        for tok in score.split():
            mm=SET_RE.match(tok)
            if not mm: sets=None; break
            sets.append((int(mm.group(1)),int(mm.group(2))))
        if not sets: excluded["score_no_parseable"]+=1; continue
        fav_is_winner=ew>=el
        bf=bu=rf=ru=0
        for gw,gl in sets:
            # ganador del set: winner del partido si gw>gl
            set_winner_is_fav=(gw>gl)==fav_is_winner
            hi,lo=max(gw,gl),min(gw,gl)
            if hi==6 and lo==0:
                if set_winner_is_fav: bf+=1
                else: bu+=1
            elif hi==6 and lo==1:
                if set_winner_is_fav: rf+=1
                else: ru+=1
        gap=abs(ew-el)
        rows.append({"gap":gap,"surface":r["surface"] or "?","best_of":r["best_of"],
          "sets":len(sets),"fav_won":fav_is_winner,"fav_expected":expected(max(ew,el),min(ew,el)),
          "bagel_fav":bf,"bagel_dog":bu,"bread_fav":rf,"bread_dog":ru,"year":int(r["tourney_date"][:4])})
        names[w]=r["winner_name"]; names[l]=r["loser_name"]
        for pid,given_b,recv_b,given_r,recv_r in (
            (w, sum(1 for gw,gl in sets if (gw,gl)==(6,0)), sum(1 for gw,gl in sets if (gw,gl)==(0,6)),
                sum(1 for gw,gl in sets if (gw,gl)==(6,1)), sum(1 for gw,gl in sets if (gw,gl)==(1,6))),
            (l, sum(1 for gw,gl in sets if (gw,gl)==(0,6)), sum(1 for gw,gl in sets if (gw,gl)==(6,0)),
                sum(1 for gw,gl in sets if (gw,gl)==(1,6)), sum(1 for gw,gl in sets if (gw,gl)==(6,1)))):
            p=player[pid]; p["matches"]+=1; p["sets"]+=len(sets)
            p["bagel_given"]+=given_b; p["bagel_recv"]+=recv_b
            p["bread_given"]+=given_r; p["bread_recv"]+=recv_r
    by_gap=[]
    for label,lo,hi in (("Elo 0–49",0,50),("50–99",50,100),("100–149",100,150),
                        ("150–199",150,200),("200–299",200,300),("300+",300,9999)):
        sel=[r for r in rows if lo<=r["gap"]<hi]
        if sel: by_gap.append({"group":label,**agg(sel)})
    by_surface=[]
    for surf in ("Hard","Clay","Grass"):
        for label,lo,hi in (("<100",0,100),("100–199",100,200),("200+",200,9999)):
            sel=[r for r in rows if r["surface"]==surf and lo<=r["gap"]<hi]
            if len(sel)>=200: by_surface.append({"group":f"{surf} · Elo {label}",**agg(sel)})
    by_format=[{"group":f"Bo{bo}",**agg([r for r in rows if r["best_of"]==bo])} for bo in ("3","5")]
    by_year=[{"group":str(y),**agg([r for r in rows if r["year"]==y])} for y in range(2016,2027)
             if any(r["year"]==y for r in rows)]
    players=[]
    for pid,p in player.items():
        if p["sets"]<300: continue
        players.append({"player":names[pid],"matches":int(p["matches"]),"sets":int(p["sets"]),
          "bagel_given":int(p["bagel_given"]),"bagel_recv":int(p["bagel_recv"]),
          "bread_given":int(p["bread_given"]),"bread_recv":int(p["bread_recv"]),
          "bagel_given_per_set":round(p["bagel_given"]/p["sets"],4),
          "bagel_recv_per_set":round(p["bagel_recv"]/p["sets"],4),
          "bread_given_per_set":round(p["bread_given"]/p["sets"],4),
          "net_bagel_per_set":round((p["bagel_given"]-p["bagel_recv"])/p["sets"],4)})
    players.sort(key=lambda x:-x["net_bagel_per_set"])
    overall=agg(rows)
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25; Elo propio K=32",
      "matches":len(rows),"sets":overall["sets"],"excluded":dict(excluded),"overall":overall,
      "players_qualified":len(players),
      "limit_label":"Agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial. Elo general pre-partido propio (K=32, desde 2015), sin ajuste por superficie en la brecha. Sets de partidos con RET excluidos del conteo. Score agregado por sets, sin secuencia de juegos.",
      "method":"2015-2026 orden cronológico; Elo pre-partido; favorito=mayor Elo; sets parseados del score (6-0 bagel, 6-1 breadstick, a favor de favorito o no); tasas por set y por partido por brecha/superficie/formato; jugadores 300+ sets."},
      "by_gap":by_gap,"by_surface":by_surface,"by_format":by_format,"by_year":by_year,
      "players":players[:40],"players_recv":sorted(players,key=lambda x:-x["bagel_recv_per_set"])[:15]}
    dest=REPO/"docs/data/atp_bagel_elo.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),overall,dict(excluded),len(players))
    print(by_gap); print(by_surface); print(by_format)
    print(players[:8]); print(out["players_recv"][:5]); print("->",dest)
if __name__=="__main__": main()
