#!/usr/bin/env python3
"""
Ritmo del partido: minutos por punto (proxy de tolerancia) — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados por partido, sin fecha exacta.

Verificación de campos / pivote: NO hay posición de resto, velocidad
ni dirección del saque, ni secuencia de puntos: la «agresividad al
resto de segundo saque» es imposible con este agregado (solo hay
2ndWon por jugador). Pivote declarado a ritmo: minutes (presente en
~86% de partidos) y puntos totales = w_svpt + l_svpt (cada punto
tiene un sacador). Minutos/punto incluye entre-punto, cambios de
lado, tiebreaks y pausas: NO es duración del peloteo. Se excluyen
RET/W/O/DEF, minutos ausentes y ritmo fuera de [0.15, 3.0] min/punto
(errores de captura), contando exclusiones.

Método (propio, declarado)
--------------------------
- Minutos/punto y segundos/punto por superficie, nivel, formato,
  año, nº de sets y tiebreaks; correlación ritmo vs puntos totales,
  aces% y breaks por juego de saque.
- Jugador: el ritmo del partido se atribuye a ambos (declarado);
  media ponderada por puntos, persistencia anual (15+ partidos/año),
  quintiles año->siguiente y extremos 100+ partidos. Correlación del
  ritmo del jugador con su ace% y % puntos ganados al resto.
Límites: agregado CC BY-NC-SA corte 2026-05-25; minutes con huecos
(posible sesgo por torneo); ritmo compartido por ambos jugadores.
Uso: python3 tennis/src/atp_minutes_per_point.py
Salida: docs/data/atp_minutes_point.json · Solo biblioteca estándar.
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
def summ(sel):
    n=len(sel); pts=sum(r["points"] for r in sel); mins=sum(r["minutes"] for r in sel)
    return {"n":n,"minutes":round(mins),"points":int(pts),
      "min_per_point":round(mins/pts,3),"sec_per_point":round(60*mins/pts,1),
      "median_min_per_point":round(statistics.median(r["mpp"] for r in sel),3),
      "points_per_match":round(pts/n,1),"minutes_per_match":round(mins/n,1),
      "ace_pct":round(sum(r["aces"] for r in sel)/pts,4),
      "breaks_per_sv_game":round(sum(r["breaks"] for r in sel)/sum(r["sv_games"] for r in sel),3)}
def main():
    rows=[]; prows=[]; excluded=Counter(); total_seen=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            total_seen+=1
            score=r["score"] or ""
            if "W/O" in score or "DEF" in score: excluded["wo_def"]+=1; continue
            if "RET" in score: excluded["ret"]+=1; continue
            sets=[SET_RE.match(t) for t in score.split()]
            if not sets or not all(sets): excluded["score_no_parse"]+=1; continue
            minutes=fnum(r["minutes"]); w_sv=fnum(r["w_svpt"]); l_sv=fnum(r["l_svpt"])
            if minutes is None or minutes<=0: excluded["sin_minutes"]+=1; continue
            if not w_sv or not l_sv: excluded["sin_svpt"]+=1; continue
            points=w_sv+l_sv; mpp=minutes/points
            if not (0.15<=mpp<=3.0): excluded["ritmo_fuera_rango"]+=1; continue
            aces=(fnum(r["w_ace"]) or 0)+(fnum(r["l_ace"]) or 0)
            breaks=((fnum(r["w_bpFaced"]) or 0)-(fnum(r["w_bpSaved"]) or 0)
                    +(fnum(r["l_bpFaced"]) or 0)-(fnum(r["l_bpSaved"]) or 0))
            sv_games=(fnum(r["w_SvGms"]) or 0)+(fnum(r["l_SvGms"]) or 0)
            row={"year":year,"surface":r["surface"] or "Sin dato",
              "level":r["tourney_level"] or "?","best_of":r["best_of"] or "?",
              "sets":len(sets),"tiebreaks":sum(1 for s in sets if s.group(3)),
              "minutes":minutes,"points":points,"mpp":mpp,"aces":aces,
              "breaks":breaks,"sv_games":sv_games}
            rows.append(row)
            for side in "wl":
                name=r[f"{'winner' if side=='w' else 'loser'}_name"]
                opp="l" if side=="w" else "w"
                sv=fnum(r[f"{side}_svpt"]) or 0; opp_sv=fnum(r[f"{opp}_svpt"]) or 0
                ret_won=opp_sv-((fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0))
                prows.append({"player":name,"year":year,"minutes":minutes,
                  "points":points,"mpp":mpp,"svpt":sv,
                  "ace":fnum(r[f"{side}_ace"]) or 0,
                  "ret_won":ret_won,"opp_svpt":opp_sv})
    n=len(rows)
    def cut(key,order=None,min_n=30):
        by=defaultdict(list)
        for r in rows: by[r[key]].append(r)
        keys=order or sorted(by,key=lambda k:-len(by[k]))
        return [{"group":str(k),**summ(by[k])} for k in keys if k in by and len(by[k])>=min_n]
    by_sets=[{"group":f"{k} sets",**summ([r for r in rows if r["sets"]==k])}
             for k in (2,3,4,5) if sum(r["sets"]==k for r in rows)>=30]
    by_tb=[{"group":f"{k} tiebreaks",**summ([r for r in rows if r["tiebreaks"]==k])}
           for k in (0,1,2,3) if sum(r["tiebreaks"]==k for r in rows)>=30]
    # jugador-año y persistencia
    py=defaultdict(list)
    for r in prows: py[(r["player"],r["year"])].append(r)
    def pace(sel): return sum(r["minutes"] for r in sel)/sum(r["points"] for r in sel)
    annual={}
    for (player,year),sel in py.items():
        if len(sel)>=15: annual[(player,year)]=(pace(sel),len(sel))
    pairs=[(v[0],annual[(p,y+1)][0]) for (p,y),v in annual.items() if (p,y+1) in annual]
    quintiles=[]
    if pairs:
        ordered=sorted(pairs)
        for q in range(5):
            chunk=ordered[q*len(ordered)//5:(q+1)*len(ordered)//5]
            quintiles.append({"group":f"Q{q+1} ritmo año t","n":len(chunk),
              "sec_per_point_t":round(60*statistics.mean(a for a,_ in chunk),1),
              "sec_per_point_next":round(60*statistics.mean(b for _,b in chunk),1)})
    by_player=defaultdict(list)
    for r in prows: by_player[r["player"]].append(r)
    players=[]
    for name,sel in by_player.items():
        if len(sel)<100: continue
        players.append({"player":name,"matches":len(sel),
          "sec_per_point":round(60*pace(sel),1),
          "ace_pct":round(sum(r["ace"] for r in sel)/sum(r["svpt"] for r in sel),4),
          "return_won_pct":round(sum(r["ret_won"] for r in sel)/sum(r["opp_svpt"] for r in sel),4)})
    players.sort(key=lambda x:-x["sec_per_point"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25",
      "matches_seen":total_seen,"matches":n,"excluded":dict(excluded),
      "minutes_coverage":round(n/total_seen,4),
      "league_sec_per_point":round(60*sum(r["minutes"] for r in rows)/sum(r["points"] for r in rows),1),
      "persistence_r":corr(pairs),"persistence_pairs":len(pairs),
      "corr_pace_points":corr([(r["mpp"],r["points"]) for r in rows]),
      "corr_pace_ace_pct":corr([(r["mpp"],r["aces"]/r["points"]) for r in rows]),
      "corr_player_pace_ace":corr([(p["sec_per_point"],p["ace_pct"]) for p in players]),
      "corr_player_pace_return":corr([(p["sec_per_point"],p["return_won_pct"]) for p in players]),
      "limit_label":"Pivote declarado: sin posición/velocidad de resto en el agregado, la agresividad al resto de 2º saque es imposible. Minutos/punto (minutes/(w_svpt+l_svpt)) incluye entre-punto y cambios: proxy de ritmo/tolerancia, no duración del peloteo. El ritmo se atribuye a ambos jugadores. CC BY-NC-SA, corte 2026-05-25.",
      "method":"Minutos por punto ponderado, cortes superficie/nivel/formato/sets/tiebreaks/año; persistencia anual jugador (15+ partidos) y extremos 100+."},
      "overall":summ(rows),"by_surface":cut("surface"),
      "by_level":cut("level"),"by_best_of":cut("best_of"),
      "by_year":cut("year",order=list(range(2016,2027))),
      "by_sets":by_sets,"by_tiebreaks":by_tb,"quintiles":quintiles,
      "slowest":players[:15],"fastest":players[-15:][::-1]}
    dest=REPO/"docs/data/atp_minutes_point.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("seen",total_seen,"n",n,"excluded",dict(excluded))
    print(out["overall"]);print(out["by_surface"]);print(out["by_level"])
    print(out["by_best_of"]);print(by_sets);print(by_tb)
    print("persist",out["meta"]["persistence_r"],len(pairs),quintiles)
    print("corr",out["meta"]["corr_pace_points"],out["meta"]["corr_pace_ace_pct"],
          out["meta"]["corr_player_pace_ace"],out["meta"]["corr_player_pace_return"])
    print(players[:8]);print(players[-8:]);print("->",dest)
if __name__=="__main__": main()
