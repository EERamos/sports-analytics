#!/usr/bin/env python3
"""
Costo de la doble falta: modelo contable agregado — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados por partido, sin fecha exacta.

Verificación de campos: w_df/l_df, svpt, 1stIn, 1stWon, 2ndWon, ace,
SvGms, bpFaced/bpSaved por jugador-partido. Identidades derivables:
puntos de segundo saque = svpt - 1stIn (incluye dobles faltas);
segundo ganado sin DF = 2ndWon / (segundos - DF), porque toda DF es
punto de segundo perdido y ningún 2ndWon es DF. NO hay secuencia:
no se sabe en qué juego/marcador cayó cada DF (cero afirmaciones de
«DF en break point»); el costo es contable, no causal ni de leverage.

Método (propio, declarado)
--------------------------
- Costo por DF = probabilidad de ganar un segundo saque NO-DF del
  mismo corte (si esa DF hubiera sido un segundo promedio en juego,
  eso es lo que se deja de ganar en esperanza). Costo total en puntos
  esperados, por partido y por juego de saque.
- Sensibilidad: bajar la tasa DF 1 pp de los segundos solo paga si el
  % ganado sin DF no cae más que el umbral calculado (tabla).
- Cortes: superficie, nivel, año, ganador/perdedor; jugadores 5,000+
  puntos de saque; persistencia anual de DF/segundo (800+ segundos).
Límites: agregado CC BY-NC-SA corte 2026-05-25; contrafactual de
segundo promedio (un segundo más seguro no es el promedio: declarado);
sin marcador ni secuencia.
Uso: python3 tennis/src/atp_double_fault_cost.py
Salida: docs/data/atp_double_fault.json · Solo biblioteca estándar.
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
    svpt=sum(r["svpt"] for r in rows); first_in=sum(r["first_in"] for r in rows)
    second=svpt-first_in; df=sum(r["df"] for r in rows)
    second_won=sum(r["second_won"] for r in rows)
    non_df=second-df
    win_non_df=second_won/non_df if non_df else None
    cost=df*(win_non_df or 0)
    svg=sum(r["sv_games"] for r in rows); ace=sum(r["ace"] for r in rows)
    return {"player_matches":len(rows),"svpt":int(svpt),"second_pts":int(second),
      "df":int(df),"df_per_second_pct":round(df/second,4) if second else None,
      "df_per_svpt_pct":round(df/svpt,4) if svpt else None,
      "df_per_sv_game":round(df/svg,3) if svg else None,
      "first_in_pct":round(first_in/svpt,4) if svpt else None,
      "second_won_pct":round(second_won/second,4) if second else None,
      "second_won_non_df_pct":round(win_non_df,4) if win_non_df else None,
      "cost_per_df_pts":round(win_non_df,3) if win_non_df else None,
      "cost_pts_total":round(cost,1),
      "cost_pts_per_match":round(cost/len(rows),3) if rows else None,
      "cost_pts_per_sv_game":round(cost/svg,3) if svg else None,
      "ace_per_df":round(ace/df,2) if df else None,
      "df_share_lost_serve_pts":round(df/(svpt-sum(r["first_won"]+r["second_won"] for r in rows)),4)}
def main():
    rows=[]; excluded=Counter(); matches=0; anomalies=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if "W/O" in score or "DEF" in score: excluded["wo_def"]+=1; continue
            if "RET" in score: excluded["ret"]+=1; continue
            sets=[SET_RE.match(t) for t in score.split()]
            if not sets or not all(sets): excluded["score_no_parse"]+=1; continue
            vals={}; ok=True
            for side in "wl":
                for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms"):
                    v=fnum(r[f"{side}_{k}"])
                    if v is None: ok=False
                    vals[(side,k)]=v or 0
            if not ok or vals[("w","svpt")]+vals[("l","svpt")]==0:
                excluded["sin_stats_saque"]+=1; continue
            matches+=1
            for side in "wl":
                second=vals[(side,"svpt")]-vals[(side,"1stIn")]
                if vals[(side,"2ndWon")]>second-vals[(side,"df")]+0.5: anomalies+=1
                rows.append({"player":r[f"{'winner' if side=='w' else 'loser'}_name"],
                  "won":side=="w","year":year,"surface":r["surface"] or "Sin dato",
                  "level":r["tourney_level"] or "?",
                  "ace":vals[(side,"ace")],"df":vals[(side,"df")],
                  "svpt":vals[(side,"svpt")],"first_in":vals[(side,"1stIn")],
                  "first_won":vals[(side,"1stWon")],"second_won":vals[(side,"2ndWon")],
                  "sv_games":vals[(side,"SvGms")]})
    league=agg(rows)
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
    # sensibilidad: -1pp DF/segundo; cuánto puede caer win_non_df
    p_df=league["df_per_second_pct"]; w=league["second_won_non_df_pct"]
    sensitivity=[]
    for drop_pp in (0.5,1.0,2.0):
        d=drop_pp/100
        # nuevo segundo ganado = (1-(p-d))*(w-x) >= (1-p)*w  -> x max
        x_max=w-((1-p_df)*w)/(1-p_df+d)
        sensitivity.append({"group":f"DF −{drop_pp} pp de segundos",
          "df_drop_pp":drop_pp,"max_win_non_df_drop_pp":round(100*x_max,2),
          "gain_pts_per_100_second":round(100*d*w,2)})
    pl=defaultdict(list)
    for r in rows: pl[r["player"]].append(r)
    players=[]
    for name,sel in pl.items():
        a=agg(sel)
        if a["svpt"]<5000: continue
        players.append({"player":name,"matches":len(sel),**{k:a[k] for k in
          ("svpt","df","df_per_second_pct","df_per_sv_game","second_won_non_df_pct",
           "cost_pts_per_match","ace_per_df","first_in_pct")}})
    players.sort(key=lambda x:x["df_per_second_pct"])
    py=defaultdict(list)
    for r in rows: py[(r["player"],r["year"])].append(r)
    pairs=[]
    for (name,year),sel in py.items():
        nxt=py.get((name,year+1),[])
        a,b=agg(sel),agg(nxt) if nxt else None
        if b and a["second_pts"]>=800 and b["second_pts"]>=800:
            pairs.append((a["df_per_second_pct"],b["df_per_second_pct"]))
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25, agregados",
      "years":"2016-2026","matches":matches,"player_matches":len(rows),
      "excluded":dict(excluded),"identity_anomalies":anomalies,"league":league,
      "limit_label":"Costo contable agregado: cada DF cuesta el % de ganar un segundo NO-DF del corte. Sin secuencia ni marcador: no se sabe si cayó en break point. Un segundo más seguro no ganaría como el promedio; la sensibilidad lo acota. CC BY-NC-SA, corte 2026-05-25.",
      "method":"Segundos=svpt-1stIn; win sin DF=2ndWon/(segundos-DF); costo=DF x win sin DF; sensibilidad algebraica; jugadores 5,000+ svpt."},
      "by_surface":by_surface,"by_level":by_level,"by_year":by_year,
      "by_result":by_result,"sensitivity":sensitivity,
      "players_lowest_df":players[:25],"players_highest_df":players[-25:][::-1],
      "persistence":{"pairs":len(pairs),"df_rate_year_corr":corr(pairs)}}
    dest=REPO/"docs/data/atp_double_fault.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"excluded",dict(excluded),"anomalies",anomalies)
    print("league",league);print(by_surface);print(by_result);print(sensitivity)
    print(players[:6]);print(players[-6:]);print(out["persistence"]);print("->",dest)
if __name__=="__main__": main()
