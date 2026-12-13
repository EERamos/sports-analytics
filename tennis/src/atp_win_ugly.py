#!/usr/bin/env python3
"""
«Win ugly»: % de puntos ganados contra % de partidos ganados — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados por partido.

Verificación de campos: w/l_svpt, 1stWon y 2ndWon dan los puntos
ganados al saque de cada jugador; los del resto son svpt rival menos
sus ganados al saque. Con eso: % de puntos totales ganados (TPW) por
jugador-partido y por jugador-temporada. No hay secuencia: no se sabe
qué puntos fueron break points ni su orden.

Método (propio, declarado)
--------------------------
- Partido: ¿con qué frecuencia gana quien ganó menos puntos
  (TPW<50%)? Distribución del TPW del ganador.
- Jugador-temporada (20+ partidos): regresión lineal simple
  victorias% ~ TPW% entre temporadas-jugador; residuo = «índice
  win ugly» (positivo: gana más de lo que sus puntos predicen).
  Es descriptivo, no habilidad causal: el residuo mezcla tiebreaks,
  leverage, calendario y azar.
- Persistencia del residuo año->siguiente, quintiles de TPW y de
  residuo, superficie, jugadores 100+ partidos y 2024-2026 40+.
Límites: agregado CC BY-NC-SA corte 2026-05-25; RET/W/O excluidos;
2026 parcial; TPW trata igual un punto de break que uno 40-0.
Uso: python3 tennis/src/atp_win_ugly.py
Salida: docs/data/atp_win_ugly.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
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
def ols(xs,ys):
    mx,my=statistics.mean(xs),statistics.mean(ys)
    b=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    return my-b*mx,b
def agg(sel):
    pts=sum(r["pts_won"]+r["pts_lost"] for r in sel)
    return {"matches":len(sel),
      "win_pct":round(statistics.mean(r["won"] for r in sel),4),
      "tpw_pct":round(sum(r["pts_won"] for r in sel)/pts,4) if pts else None,
      "points":int(pts)}
def main():
    prows=[]; excluded=Counter(); seen=0; winner_tpw=[]
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            seen+=1; score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")):
                excluded["ret_wo_def"]+=1; continue
            vals={k:fnum(r[k]) for k in ("w_svpt","w_1stWon","w_2ndWon",
                                         "l_svpt","l_1stWon","l_2ndWon")}
            if any(v is None for v in vals.values()) or vals["w_svpt"]+vals["l_svpt"]<=0:
                excluded["sin_puntos"]+=1; continue
            w_svw=vals["w_1stWon"]+vals["w_2ndWon"]
            l_svw=vals["l_1stWon"]+vals["l_2ndWon"]
            w_pts=w_svw+(vals["l_svpt"]-l_svw)
            l_pts=l_svw+(vals["w_svpt"]-w_svw)
            total=w_pts+l_pts
            winner_tpw.append(w_pts/total)
            for name,won,pw,pl in ((r["winner_name"],1,w_pts,l_pts),
                                   (r["loser_name"],0,l_pts,w_pts)):
                prows.append({"player":name,"year":year,"won":won,
                  "pts_won":pw,"pts_lost":pl,"surface":r["surface"] or "?"})
    matches=len(winner_tpw)
    ugly=sum(1 for t in winner_tpw if t<0.5)
    dist=[]
    for lo,hi,label in ((0,0.45,"Ganador <45% puntos"),(0.45,0.48,"45-48%"),
                        (0.48,0.50,"48-50% (win ugly)"),(0.50,0.52,"50-52%"),
                        (0.52,0.55,"52-55%"),(0.55,0.60,"55-60%"),(0.60,2,"60%+")):
        n=sum(1 for t in winner_tpw if lo<=t<hi)
        dist.append({"group":label,"n":n,"share":round(n/matches,4)})
    # jugador-temporada
    by_py=defaultdict(list)
    for r in prows: by_py[(r["player"],r["year"])].append(r)
    seasons=[]
    for (player,year),sel in by_py.items():
        if len(sel)<20: continue
        a=agg(sel); seasons.append({"player":player,"year":year,**a})
    a_coef,b_coef=ols([s["tpw_pct"] for s in seasons],[s["win_pct"] for s in seasons])
    for s in seasons:
        s["expected_win_pct"]=round(a_coef+b_coef*s["tpw_pct"],4)
        s["win_ugly_index"]=round(s["win_pct"]-s["expected_win_pct"],4)
    # persistencia año -> siguiente
    idx={(s["player"],s["year"]):s for s in seasons}
    pairs=[(s,idx[(s["player"],s["year"]+1)]) for s in seasons
           if (s["player"],s["year"]+1) in idx and s["year"]<2026]
    persist={"pairs":len(pairs),
      "tpw_r":corr([(x["tpw_pct"],y["tpw_pct"]) for x,y in pairs]),
      "win_r":corr([(x["win_pct"],y["win_pct"]) for x,y in pairs]),
      "index_r":corr([(x["win_ugly_index"],y["win_ugly_index"]) for x,y in pairs]),
      "index_to_next_win_r":corr([(x["win_ugly_index"],y["win_pct"]) for x,y in pairs])}
    def quintiles(key):
        ordered=sorted(seasons,key=lambda s:s[key]); out=[]
        n=len(ordered)
        for q in range(5):
            sel=ordered[q*n//5:(q+1)*n//5]
            nxt=[idx[(s["player"],s["year"]+1)] for s in sel
                 if (s["player"],s["year"]+1) in idx and s["year"]<2026]
            out.append({"group":f"Q{q+1}","n":len(sel),
              "tpw_pct":round(statistics.mean(s["tpw_pct"] for s in sel),4),
              "win_pct":round(statistics.mean(s["win_pct"] for s in sel),4),
              "index":round(statistics.mean(s["win_ugly_index"] for s in sel),4),
              "next_win_pct":round(statistics.mean(s["win_pct"] for s in nxt),4) if nxt else None,
              "next_n":len(nxt)})
        return out
    surfaces=[]
    for surf in ("Hard","Clay","Grass"):
        sel=[r for r in prows if r["surface"]==surf]
        # partidos feos por superficie: ganador con TPW<50%
        surfaces.append({"group":surf,"player_matches":len(sel),
          "tpw_winner_mean":None})
    # win ugly por superficie desde partidos: recalcular rápido
    ugly_surf=Counter(); tot_surf=Counter()
    # (prows trae ambos jugadores; el ganador es won=1)
    for r in prows:
        if r["won"]:
            tot_surf[r["surface"]]+=1
            if r["pts_won"]<r["pts_lost"]: ugly_surf[r["surface"]]+=1
    surfaces=[{"group":s,"matches":tot_surf[s],
               "winner_fewer_points_pct":round(ugly_surf[s]/tot_surf[s],4)}
              for s in ("Hard","Clay","Grass") if tot_surf[s]]
    def player_table(min_matches,years=None):
        by_p=defaultdict(list)
        for r in prows:
            if years and r["year"] not in years: continue
            by_p[r["player"]].append(r)
        out=[]
        for player,sel in by_p.items():
            if len(sel)<min_matches: continue
            a=agg(sel)
            exp=a_coef+b_coef*a["tpw_pct"]
            out.append({"player":player,**a,
              "expected_win_pct":round(exp,4),
              "win_ugly_index":round(a["win_pct"]-exp,4)})
        out.sort(key=lambda x:-x["win_ugly_index"])
        return out
    players=player_table(100)
    recent=player_table(40,years=(2024,2025,2026))
    seasons_sorted=sorted(seasons,key=lambda s:-s["win_ugly_index"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "matches_seen":seen,"matches":matches,"excluded":dict(excluded),
      "winner_fewer_points":ugly,
      "winner_fewer_points_pct":round(ugly/matches,4),
      "winner_tpw_mean":round(statistics.mean(winner_tpw),4),
      "winner_tpw_median":round(statistics.median(winner_tpw),4),
      "player_seasons":len(seasons),
      "regression_intercept":round(a_coef,4),"regression_slope":round(b_coef,3),
      "corr_tpw_win_seasons":corr([(s["tpw_pct"],s["win_pct"]) for s in seasons]),
      "persistence":persist,
      "limit_label":"Índice descriptivo declarado: residuo de victorias% contra la recta victorias%~puntos% entre jugador-temporadas (20+ partidos). Mezcla tiebreaks, leverage de break points, calendario y azar; no es una habilidad causal medida. TPW trata igual todo punto. Agregados sin secuencia, CC BY-NC-SA corte 2026-05-25; RET/W/O excluidos; 2026 parcial.",
      "method":"TPW por jugador desde saque/resto agregados; ganador con menos puntos; regresión jugador-temporada y residuo win ugly; persistencia y quintiles año->siguiente; superficie; jugadores 100+ y 2024-2026 40+."},
      "winner_tpw_dist":dist,"surfaces":surfaces,
      "quintiles_tpw":quintiles("tpw_pct"),
      "quintiles_index":quintiles("win_ugly_index"),
      "players_efficient":players[:20],
      "players_inefficient":players[-15:][::-1],
      "players_recent":recent[:20],
      "seasons_efficient":seasons_sorted[:15]}
    dest=REPO/"docs/data/atp_win_ugly.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"ugly",ugly,round(ugly/matches,4),dict(excluded))
    print(dist);print(surfaces)
    print("reg",a_coef,b_coef,"corr",out["meta"]["corr_tpw_win_seasons"],"seasons",len(seasons))
    print(persist);print(out["quintiles_tpw"]);print(out["quintiles_index"])
    print(players[:10]);print(players[-8:]);print(recent[:8]);print(seasons_sorted[:8])
    print("->",dest)
if __name__=="__main__": main()
