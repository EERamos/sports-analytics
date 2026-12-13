#!/usr/bin/env python3
"""
Dominance Ratio ATP: puntos al resto contra puntos perdidos al saque.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados por partido.

Verificación de campos: w/l_svpt, 1stWon y 2ndWon permiten derivar
puntos ganados al saque (1stWon+2ndWon) y al resto (svpt rival menos
sus ganados al saque) por jugador-partido. Sin secuencia ni velocidad.

Método (propio, declarado)
--------------------------
- Dominance Ratio (DR) = % puntos ganados al resto / % puntos
  perdidos al saque. DR=1: gana al resto lo que pierde al saque;
  >1 domina el intercambio saque/resto. No es % de puntos totales:
  un sacador puede tener DR bajo y ganar igual (se contrasta).
- Persistencia anual jugador (20+ partidos): DR contra SPW, RPW y
  % puntos totales; quintiles año->siguiente (DR y victorias).
- Superficie/nivel/año (liga), jugadores 100+ partidos y 2024-2026
  40+, correlación DR-victorias entre jugadores y DR previo ->
  victorias del año siguiente. En el partido, DR del ganador vs
  perdedor es casi tautológico: se reporta solo como chequeo.
Límites: agregado CC BY-NC-SA corte 2026-05-25; RET/W/O excluidos;
DR resume saque+resto, no tiebreaks ni leverage de break points.
Uso: python3 tennis/src/atp_dominance_ratio.py
Salida: docs/data/atp_dominance_ratio.json · Solo biblioteca estándar.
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
def metrics(sel):
    sv=sum(r["svpt"] for r in sel); svw=sum(r["sv_won"] for r in sel)
    opp=sum(r["opp_svpt"] for r in sel); ret=sum(r["ret_won"] for r in sel)
    spw=svw/sv if sv else None; rpw=ret/opp if opp else None
    return {"matches":len(sel),"win_pct":round(statistics.mean(r["won"] for r in sel),4),
      "serve_won_pct":round(spw,4) if spw else None,
      "return_won_pct":round(rpw,4) if rpw else None,
      "dominance_ratio":round(rpw/(1-spw),3) if spw and spw<1 else None,
      "total_points_won_pct":round((svw+ret)/(sv+opp),4) if sv+opp else None,
      "serve_points":int(sv),"return_points":int(opp)}
def main():
    prows=[]; excluded=Counter(); seen=0; winner_dr_higher=0; matches_used=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            seen+=1; score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")):
                excluded["ret_wo_def"]+=1; continue
            vals={}
            ok=True
            for side in "wl":
                sv=fnum(r[f"{side}_svpt"]); w1=fnum(r[f"{side}_1stWon"]); w2=fnum(r[f"{side}_2ndWon"])
                if not sv or w1 is None or w2 is None or w1+w2>sv: ok=False; break
                vals[side]=(sv,w1+w2)
            if not ok: excluded["sin_svpt_won"]+=1; continue
            matches_used+=1; drs={}
            for side in "wl":
                opp="l" if side=="w" else "w"
                sv,svw=vals[side]; osv,osvw=vals[opp]
                spw=svw/sv; rpw=(osv-osvw)/osv
                drs[side]=rpw/(1-spw) if spw<1 else None
                prows.append({"player":r[f"{'winner' if side=='w' else 'loser'}_name"],
                  "year":year,"surface":r["surface"] or "Sin dato",
                  "level":r["tourney_level"] or "?","won":side=="w",
                  "svpt":sv,"sv_won":svw,"opp_svpt":osv,"ret_won":osv-osvw})
            if drs["w"] and drs["l"] and drs["w"]>drs["l"]: winner_dr_higher+=1
    def cut(key,order=None,min_n=200):
        by=defaultdict(list)
        for r in prows: by[r[key]].append(r)
        keys=order or sorted(by,key=lambda k:-len(by[k]))
        return [{"group":str(k),**metrics(by[k])} for k in keys
                if k in by and len(by[k])>=min_n]
    # persistencia anual
    py=defaultdict(list)
    for r in prows: py[(r["player"],r["year"])].append(r)
    annual={k:metrics(v) for k,v in py.items() if len(v)>=20}
    def pairs(field): return [(v[field],annual[(p,y+1)][field])
                              for (p,y),v in annual.items() if (p,y+1) in annual]
    quintiles=[]
    dr_pairs=sorted((v["dominance_ratio"],annual[(p,y+1)]["dominance_ratio"],
                     annual[(p,y+1)]["win_pct"])
                    for (p,y),v in annual.items() if (p,y+1) in annual)
    for q in range(5):
        chunk=dr_pairs[q*len(dr_pairs)//5:(q+1)*len(dr_pairs)//5]
        quintiles.append({"group":f"Q{q+1} DR año t","n":len(chunk),
          "dr_t":round(statistics.mean(a for a,_,_ in chunk),3),
          "dr_next":round(statistics.mean(b for _,b,_ in chunk),3),
          "win_pct_next":round(statistics.mean(c for _,_,c in chunk),4)})
    by_player=defaultdict(list)
    for r in prows: by_player[r["player"]].append(r)
    players=[{"player":k,**metrics(v)} for k,v in by_player.items() if len(v)>=100]
    players.sort(key=lambda x:-x["dominance_ratio"])
    recent_by=defaultdict(list)
    for r in prows:
        if r["year"]>=2024: recent_by[r["player"]].append(r)
    recent=[{"player":k,**metrics(v)} for k,v in recent_by.items() if len(v)>=40]
    recent.sort(key=lambda x:-x["dominance_ratio"])
    league=metrics(prows)
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25",
      "matches_seen":seen,"matches":matches_used,"excluded":dict(excluded),
      "player_matches":len(prows),"league":league,
      "winner_dr_higher_pct":round(winner_dr_higher/matches_used,4),
      "persistence":{"dr_r":corr(pairs("dominance_ratio")),
        "serve_won_r":corr(pairs("serve_won_pct")),
        "return_won_r":corr(pairs("return_won_pct")),
        "total_points_r":corr(pairs("total_points_won_pct")),
        "pairs":len(dr_pairs)},
      "corr_player_dr_win":corr([(p["dominance_ratio"],p["win_pct"]) for p in players]),
      "corr_player_total_win":corr([(p["total_points_won_pct"],p["win_pct"]) for p in players]),
      "corr_dr_next_win":corr([(a,c) for a,_,c in dr_pairs]),
      "limit_label":"DR = % puntos ganados al resto / % puntos perdidos al saque, derivado del agregado por partido (svpt, 1stWon, 2ndWon). Sin secuencia: no ve leverage ni tiebreaks. DR del ganador en el mismo partido es chequeo casi tautológico, no predicción. CC BY-NC-SA, corte 2026-05-25; RET/W/O excluidos.",
      "method":"DR/SPW/RPW liga por superficie/nivel/año; persistencia anual 20+ partidos y quintiles; jugadores 100+ y 2024-2026 40+."},
      "by_surface":cut("surface"),"by_level":cut("level"),
      "by_year":cut("year",order=list(range(2016,2027))),
      "quintiles":quintiles,"players":players[:30],
      "players_lowest":players[-15:][::-1],"recent":recent[:20]}
    dest=REPO/"docs/data/atp_dominance_ratio.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("seen",seen,"matches",matches_used,dict(excluded),"league",league)
    print("winner DR higher",out["meta"]["winner_dr_higher_pct"],out["meta"]["persistence"])
    print(out["by_surface"]);print(out["by_level"]);print(quintiles)
    print(players[:10]);print(players[-5:]);print(recent[:10]);print("->",dest)
if __name__=="__main__": main()
