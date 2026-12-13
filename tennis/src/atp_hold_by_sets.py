#!/usr/bin/env python3
"""
Mantener el saque (hold %) por duración del partido — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados por partido.

Verificación de campos / pivote declarado: NO hay secuencia de puntos
ni de juegos: el «break-back» (romper justo después de ser roto) es
IMPOSIBLE en esta fuente y el hold por número de set también (no hay
SvGms por set; score solo trae juegos por set y no quién sacó primero).
Cero afirmaciones de orden. Lo más cercano soportado: hold % por sets
JUGADOS (duración total: 2 vs 3 en Bo3, 3/4/5 en Bo5), que mezcla
selección (partido largo = parejo) y no es el set decisivo aislado.
Hold derivable exacto del agregado: breaks sufridos = bpFaced-bpSaved
(cada juego roto convierte exactamente un break point); hold =
1 - breaks/SvGms. SvGms excluye el tiebreak (suma de SvGms < juegos
del score en partidos con TB), declarado.

Método (propio, declarado)
--------------------------
- 2016-2026 (2015 fuera por consistencia con piezas previas), partidos
  completos con SvGms/bp de ambos; retiros/W-O fuera y contados.
- Unidad jugador-partido: hold %, break % al resto (breaks logrados /
  juegos de saque rivales), bp salvados %, puntos de saque ganados.
- Cortes: sets jugados x best_of, superficie, nivel (G/M/A), año,
  ganador vs perdedor (selección declarada).
- Jugadores 300+ juegos de saque: hold/break, encogido n/(n+200);
  persistencia hold año a año (150+ SvGms por año, pares consecutivos).
Límites: agregados CC BY-NC-SA corte 2026-05-25; sin orden de juegos
(break-back imposible); sets jugados != número de set; asociación.
Uso: python3 tennis/src/atp_hold_by_sets.py
Salida: docs/data/atp_hold_sets.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")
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
def agg(rows):
    sv=sum(r["sv"] for r in rows); br=sum(r["breaks_suffered"] for r in rows)
    rsv=sum(r["return_games"] for r in rows); rbr=sum(r["breaks_made"] for r in rows)
    bp_f=sum(r["bp_faced"] for r in rows); bp_s=sum(r["bp_saved"] for r in rows)
    svpt=sum(r["svpt"] for r in rows); svwon=sum(r["sv_won"] for r in rows)
    return {"player_matches":len(rows),"sv_games":sv,
      "hold_pct":round(1-br/sv,4) if sv else None,
      "break_pct_return":round(rbr/rsv,4) if rsv else None,
      "bp_saved_pct":round(bp_s/bp_f,4) if bp_f else None,
      "bp_faced_per_sv_game":round(bp_f/sv,3) if sv else None,
      "serve_points_won_pct":round(svwon/svpt,4) if svpt else None}
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if "W/O" in score or "DEF" in score: excluded["wo_def"]+=1; continue
            if "RET" in score: excluded["ret"]+=1; continue
            sets=[SET_RE.match(t) for t in score.split()]
            if not sets or not all(sets): excluded["score_no_parse"]+=1; continue
            vals={}
            ok=True
            for side in "wl":
                for k in ("SvGms","bpFaced","bpSaved","svpt","1stWon","2ndWon"):
                    v=fnum(r[f"{side}_{k}"])
                    if v is None: ok=False
                    vals[(side,k)]=v or 0
            if not ok or vals[("w","SvGms")]+vals[("l","SvGms")]==0:
                excluded["sin_stats_saque"]+=1; continue
            matches+=1
            for side,opp in (("w","l"),("l","w")):
                rows.append({"player":r[f"{'winner' if side=='w' else 'loser'}_name"],
                  "won":side=="w","year":year,"best_of":int(fnum(r["best_of"]) or 3),
                  "sets_played":len(sets),"surface":r["surface"] or "Sin dato",
                  "level":r["tourney_level"] or "?",
                  "sv":vals[(side,"SvGms")],
                  "breaks_suffered":vals[(side,"bpFaced")]-vals[(side,"bpSaved")],
                  "return_games":vals[(opp,"SvGms")],
                  "breaks_made":vals[(opp,"bpFaced")]-vals[(opp,"bpSaved")],
                  "bp_faced":vals[(side,"bpFaced")],"bp_saved":vals[(side,"bpSaved")],
                  "svpt":vals[(side,"svpt")],
                  "sv_won":vals[(side,"1stWon")]+vals[(side,"2ndWon")]})
    by_sets=[]
    for bo in (3,5):
        for sp in sorted({r["sets_played"] for r in rows if r["best_of"]==bo}):
            sel=[r for r in rows if r["best_of"]==bo and r["sets_played"]==sp]
            if len(sel)>=100:
                by_sets.append({"group":f"Bo{bo} · {sp} sets","best_of":bo,"sets_played":sp,**agg(sel)})
    def cut(key,labels=None,min_n=200):
        out=[]
        for v in sorted({r[key] for r in rows},key=str):
            sel=[r for r in rows if r[key]==v]
            if len(sel)>=min_n:
                out.append({"group":(labels or {}).get(v,str(v)),key:v,**agg(sel)})
        return out
    by_surface=cut("surface",{"Hard":"Dura","Clay":"Arcilla","Grass":"Hierba","Carpet":"Carpeta"})
    by_level=cut("level",{"G":"Grand Slam","M":"Masters 1000","A":"Tour (A)","F":"Finales","D":"Davis"})
    by_year=cut("year",min_n=100)
    by_result=[{"group":"Ganador del partido",**agg([r for r in rows if r["won"]])},
               {"group":"Perdedor del partido",**agg([r for r in rows if not r["won"]])}]
    # jugadores
    league_hold=agg(rows)["hold_pct"]
    pl=defaultdict(list)
    for r in rows: pl[r["player"]].append(r)
    players=[]
    for name,sel in pl.items():
        a=agg(sel)
        if a["sv_games"]<300: continue
        shrink=a["sv_games"]/(a["sv_games"]+200)
        players.append({"player":name,"matches":len(sel),"sv_games":a["sv_games"],
          "hold_pct":a["hold_pct"],"break_pct_return":a["break_pct_return"],
          "bp_saved_pct":a["bp_saved_pct"],
          "hold_shrunk":round(league_hold+shrink*(a["hold_pct"]-league_hold),4)})
    players.sort(key=lambda x:-x["hold_shrunk"])
    # persistencia año a año
    py=defaultdict(list)
    for r in rows: py[(r["player"],r["year"])].append(r)
    pairs=[]
    for (name,year),sel in py.items():
        nxt=py.get((name,year+1),[])
        a,b=agg(sel),agg(nxt) if nxt else None
        if b and a["sv_games"]>=150 and b["sv_games"]>=150:
            pairs.append((a["hold_pct"],b["hold_pct"]))
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25, agregados",
      "years":"2016-2026","matches":matches,"player_matches":len(rows),
      "excluded":dict(excluded),"league":agg(rows),
      "limit_label":"Break-back y hold por número de set IMPOSIBLES: sin secuencia de puntos/juegos ni SvGms por set (pivote declarado a sets jugados). Hold exacto del agregado: breaks=bpFaced-bpSaved; SvGms excluye tiebreak. Agregados CC BY-NC-SA, corte 2026-05-25.",
      "method":"Jugador-partido; hold/break por sets jugados x Bo, superficie, nivel, año; jugadores 300+ SvGms encogidos n/(n+200); persistencia anual 150+."},
      "by_sets":by_sets,"by_surface":by_surface,"by_level":by_level,
      "by_year":by_year,"by_result":by_result,"players":players[:40],
      "players_lowest":players[-15:][::-1],
      "persistence":{"pairs":len(pairs),"hold_year_corr":corr(pairs)}}
    dest=REPO/"docs/data/atp_hold_sets.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"excluded",dict(excluded),"league",agg(rows))
    print(by_sets);print(by_surface);print(by_level);print(by_result)
    print(players[:8]);print(players[-5:]);print(out["persistence"]);print("->",dest)
if __name__=="__main__": main()
