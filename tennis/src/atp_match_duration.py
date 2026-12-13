#!/usr/bin/env python3
"""
Duración exacta del partido ATP: distribución y cola larga — 2015-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25, solo agregados.
Verificación de campos: NO hay puntos por ronda ni puntos otorgados (solo
winner/loser_rank_points, foto previa al partido) -> defensa de puntos NO
calculable, pivote declarado. SÍ hay minutes exacto (~91% de cobertura en
completados) y score por sets: duración exacta, no proxy. Minutos por punto
(ritmo) ya es la pieza 97: esta mide la duración total, su cola y cuánto la
explican juegos/sets (proxy validado contra el exacto).
Método: completados sin RET/W/O/DEF con minutes>0 y score parseable.
Minutos media/mediana/p90/p99, cuotas >120/>150/>180, juegos y sets medios,
minutos por juego. Cortes: formato Bo3/Bo5, superficie, nivel, ronda, era,
sets jugados y juegos por bandas. Proxy: regresión minutos ~ juegos (y
juegos+sets) con R2 y error absoluto medio, dentro de Bo3 y Bo5.
Límites: minutes falta en ~9% (¿aleatorio? no verificable: declarado);
incluye cambios de lado y pausas, no es tiempo de peloteo; 2026 parcial al
corte 2026-05-25; la ronda mezcla nivel y supervivencia (quien llega lejos
juega contra mejores).
Uso: python3 tennis/src/atp_match_duration.py
Salida: docs/data/atp_match_duration.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\(\d+\))?$")
def pctile(vals,q):
    s=sorted(vals); return s[min(len(s)-1,int(q*len(s)))]
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    mins=[r["minutes"] for r in sel]
    return {"n":n,"minutes_mean":round(fmean(mins),1),
      "minutes_median":round(statistics.median(mins),1),
      "minutes_p90":pctile(mins,0.90),"minutes_p99":pctile(mins,0.99),
      "over120_pct":round(fmean(m>120 for m in mins),4),
      "over150_pct":round(fmean(m>150 for m in mins),4),
      "over180_pct":round(fmean(m>180 for m in mins),4),
      "games_mean":round(fmean(r["games"] for r in sel),1),
      "sets_mean":round(fmean(r["sets"] for r in sel),2),
      "min_per_game":round(sum(mins)/sum(r["games"] for r in sel),2),
      "tiebreaks_mean":round(fmean(r["tiebreaks"] for r in sel),2)}
def ols(rows,feats):
    # mínimos cuadrados con intercepto, ecuaciones normales (2-3 parámetros)
    X=[[1.0]+[float(r[f]) for f in feats] for r in rows]; y=[r["minutes"] for r in rows]
    k=len(X[0]); A=[[sum(X[i][a]*X[i][b] for i in range(len(X))) for b in range(k)] for a in range(k)]
    v=[sum(X[i][a]*y[i] for i in range(len(X))) for a in range(k)]
    for c in range(k):
        piv=max(range(c,k),key=lambda r:abs(A[r][c])); A[c],A[piv]=A[piv],A[c]; v[c],v[piv]=v[piv],v[c]
        for r in range(k):
            if r!=c and A[c][c]:
                f=A[r][c]/A[c][c]
                for cc in range(k): A[r][cc]-=f*A[c][cc]
                v[r]-=f*v[c]
    beta=[v[i]/A[i][i] for i in range(k)]
    pred=[sum(b*x for b,x in zip(beta,row)) for row in X]
    ss_res=sum((a-b)**2 for a,b in zip(y,pred)); ss_tot=sum((a-fmean(y))**2 for a in y)
    return {"n":len(rows),"features":feats,"intercept":round(beta[0],1),
      "coef":[round(b,2) for b in beta[1:]],"r2":round(1-ss_res/ss_tot,3),
      "mae":round(fmean(abs(a-b) for a,b in zip(y,pred)),1)}
def main():
    rows=[]; excluded=Counter(); seen=0
    for year in range(2015,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            seen+=1; score=(r["score"] or "").strip()
            if any(x in score for x in ("W/O","DEF")): excluded["wo_def"]+=1; continue
            if "RET" in score: excluded["ret"]+=1; continue
            sets=[]
            for tok in score.split():
                mm=SET_RE.match(tok)
                if not mm: sets=None; break
                sets.append((int(mm.group(1)),int(mm.group(2))))
            if not sets or len(sets)<2: excluded["score_no_parseable"]+=1; continue
            try: minutes=float(r["minutes"])
            except (TypeError,ValueError): minutes=None
            if not minutes or minutes<=0: excluded["sin_minutes"]+=1; continue
            if minutes<20 or minutes>600: excluded["minutes_fuera_rango"]+=1; continue
            rows.append({"year":year,"minutes":minutes,
              "games":sum(a+b for a,b in sets),"sets":len(sets),
              "tiebreaks":sum(1 for a,b in sets if {a,b}=={7,6}),
              "best_of":int(r["best_of"]) if r["best_of"] in ("3","5") else None,
              "surface":r["surface"] or "sin dato","level":r["tourney_level"] or "?",
              "round":r["round"] or "?"})
    completed=seen-excluded["wo_def"]-excluded["ret"]
    def groups(key,order=None,min_n=50):
        mp=defaultdict(list)
        for r in rows: mp[r[key]].append(r)
        keys=order or sorted(mp)
        return [{"group":str(k),**agg(mp[k])} for k in keys if k in mp and len(mp[k])>=min_n]
    by_format=groups("best_of",[3,5])
    for g in by_format: g["group"]="Best-of-3" if g["group"]=="3" else "Best-of-5"
    by_games=[]
    for label,lo,hi in (("≤16 juegos",0,17),("17–20",17,21),("21–24",21,25),
                        ("25–30",25,31),("31–40",31,41),("41+ juegos",41,999)):
        sel=[r for r in rows if lo<=r["games"]<hi]
        if sel: by_games.append({"group":label,**agg(sel)})
    by_era=[]
    for label,lo,hi in (("2015–2019",2015,2020),("2020–2022",2020,2023),("2023–2026*",2023,2027)):
        sel=[r for r in rows if lo<=r["year"]<hi]
        if sel: by_era.append({"group":label,**agg(sel)})
    proxy={"bo3_games":ols([r for r in rows if r["best_of"]==3],["games"]),
           "bo3_games_sets_tb":ols([r for r in rows if r["best_of"]==3],["games","sets","tiebreaks"]),
           "bo5_games":ols([r for r in rows if r["best_of"]==5],["games"]),
           "all_games":ols(rows,["games"])}
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25, agregados",
      "matches_seen":seen,"matches":len(rows),"excluded":dict(excluded),
      "minutes_coverage_completed":round(len(rows)/completed,4) if completed else None,
      "overall":agg(rows),"proxy":proxy,
      "limit_label":"Pivote declarado: no hay puntos por ronda en la fuente (solo rank_points previo), la defensa de puntos no es calculable. minutes es duración exacta reportada (~91% de completados; el faltante puede no ser aleatorio) e incluye cambios/pausas. Ritmo minutos/punto ya es la pieza 97. 2026 parcial al corte 2026-05-25. CC BY-NC-SA, agregados.",
      "method":"Completados sin RET/W/O/DEF con minutes 20-600 y score parseable: media/mediana/p90/p99, cola >120/150/180, minutos por juego; cortes formato/superficie/nivel/ronda/era/juegos; proxy OLS minutos~juegos validado contra el exacto."},
      "by_format":by_format,"by_surface":groups("surface",["Hard","Clay","Grass"]),
      "by_level":groups("level",["G","M","A","F","D"]),
      "by_round":groups("round",["R128","R64","R32","R16","QF","SF","F","RR"]),
      "by_sets":groups("sets",[2,3,4,5]),"by_games":by_games,"by_era":by_era,
      "by_year":groups("year")}
    dest=REPO/"docs/data/atp_match_duration.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(seen,len(rows),dict(excluded),agg(rows)); print(by_format)
    print(out["by_surface"]); print(out["by_level"]); print(out["by_round"])
    print(by_games); print(by_era); print(proxy); print("->",dest)
if __name__=="__main__": main()
