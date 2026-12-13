#!/usr/bin/env python3
"""
Calibración de win probability y remontadas — NFL 2021-2026.
Datos: nflverse pbp (CC-BY 4.0). WP de nflfastR (wp/home_wp/vegas_wp),
result = margen local final.
Verificación: wp (equipo con balón), home_wp, vegas_home_wp, score_differential,
game_seconds_remaining, qtr, result verificados en caché 2021-2026.
Método (auditoría, no modelo propio): snapshots independientes por partido
para no contar la misma remontada 100 veces: primera jugada con reloj <=
umbral en cada ventana (inicio Q2/Q3/Q4 aprox por segundos restantes
2700/1800/900, y 600/300/120/60 s). Calibración home_wp por decil en
snapshots Q4 (900 s) y todos los snapshots: media predicha vs frecuencia
local, Brier y log-loss; vegas_home_wp comparado en los mismos snapshots.
Remontada: equipo que pierde por banda de déficit al snapshot Q4/5min,
WP media del que pierde vs frecuencia real de remontar (ganar; empate
cuenta 0.5 y se declara). Por temporada y por déficit x tiempo.
Límites: WP es modelo de nflfastR (no propio); snapshots correlacionados
entre ventanas del mismo partido; empates raros; 2026 en curso; calibración
en muestra del modelo (nflfastR se entrenó con temporadas previas, no se
afirma fuera de muestra).
Uso: python3 nfl/src/nfl_wp_calibration.py
Salida: docs/data/nfl_wp_calibration.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
WINDOWS=[("Inicio Q2 (~2700 s)",2700),("Inicio Q3 (~1800 s)",1800),
         ("Inicio Q4 (~900 s)",900),("10 min (~600 s)",600),
         ("5 min (~300 s)",300),("2 min (~120 s)",120),("1 min (~60 s)",60)]
def calib(sel,key="home_wp"):
    n=len(sel)
    if not n: return {"n":0}
    def brier(k): return round(statistics.mean((r[k]-r["home_outcome"])**2 for r in sel),4)
    def logloss(k):
        return round(-statistics.mean(r["home_outcome"]*math.log(max(1e-6,min(1-1e-6,r[k])))
              +(1-r["home_outcome"])*math.log(1-max(1e-6,min(1-1e-6,r[k]))) for r in sel),4)
    out={"n":n,"pred_mean":round(statistics.mean(r[key] for r in sel),4),
      "actual_home":round(statistics.mean(r["home_outcome"] for r in sel),4),
      "brier":brier(key),"logloss":logloss(key)}
    if all(r["vegas_home_wp"] is not None for r in sel):
        out["vegas_pred_mean"]=round(statistics.mean(r["vegas_home_wp"] for r in sel),4)
        out["vegas_brier"]=brier("vegas_home_wp"); out["vegas_logloss"]=logloss("vegas_home_wp")
    return out
def main():
    snaps=[]; games=0; ties=0
    for year in range(2021,2027):
        by_game=defaultdict(list)
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG": continue
                gsr=fnum(r["game_seconds_remaining"]); hwp=fnum(r["home_wp"])
                result=fnum(r["result"])
                if gsr is None or hwp is None or result is None: continue
                by_game[r["game_id"]].append((gsr,r))
        for gid,plays in by_game.items():
            games+=1
            plays.sort(key=lambda x:-x[0])  # reloj descendente = cronológico
            result=fnum(plays[0][1]["result"])
            if result==0: ties+=1
            home_outcome=1.0 if result>0 else 0.5 if result==0 else 0.0
            for label,thr in WINDOWS:
                cand=[(g,r) for g,r in plays if g<=thr and r["posteam"]
                      and fnum(r["score_differential"]) is not None]
                if not cand: continue
                g,r=cand[0]  # primera jugada válida tras cruzar el umbral
                # marcador desde perspectiva local: score_differential es del posteam
                sd=fnum(r["score_differential"])
                home_diff=sd if r["posteam"]==r["home_team"] else -sd
                snaps.append({"year":year,"game_id":gid,"window":label,"thr":thr,
                  "gsr":g,"home_wp":fnum(r["home_wp"]),"vegas_home_wp":fnum(r["vegas_home_wp"]),
                  "home_diff":home_diff,"home_outcome":home_outcome,"result":result})
    by_window=[{"group":label,**calib([s for s in snaps if s["window"]==label])} for label,_ in WINDOWS]
    q4=[s for s in snaps if s["thr"]==900]
    bins=[]
    for lo in range(0,100,10):
        sel=[s for s in q4 if lo/100<=s["home_wp"]<(lo+10)/100 or (lo==90 and s["home_wp"]==1.0)]
        if sel: bins.append({"group":f"WP local {lo}–{lo+10}%",**calib(sel)})
    # remontadas: equipo que pierde al snapshot
    def comeback(sel):
        # sel: snapshots; convertir a perspectiva del equipo que pierde
        rows=[]
        for s in sel:
            if s["home_diff"]==0: continue
            if s["home_diff"]<0:  # pierde el local
                rows.append({"deficit":-s["home_diff"],"wp_trailing":s["home_wp"],
                             "outcome":s["home_outcome"]})
            else:  # pierde el visitante
                rows.append({"deficit":s["home_diff"],"wp_trailing":1-s["home_wp"],
                             "outcome":1-s["home_outcome"]})
        return rows
    def agg_comeback(rows):
        if not rows: return {"n":0}
        return {"n":len(rows),"wp_mean":round(statistics.mean(r["wp_trailing"] for r in rows),4),
          "comeback_pct":round(statistics.mean(r["outcome"] for r in rows),4),
          "brier":round(statistics.mean((r["wp_trailing"]-r["outcome"])**2 for r in rows),4)}
    comeback_rows=[]
    for thr,label in ((900,"Inicio Q4"),(600,"10 min"),(300,"5 min"),(120,"2 min")):
        rows=comeback([s for s in snaps if s["thr"]==thr])
        for dlabel,lo,hi in (("pierde por 1–3",1,3),("4–7",4,7),("8–10",8,10),
                             ("11–14",11,14),("15–21",15,21),("22+",22,999)):
            sel=[r for r in rows if lo<=r["deficit"]<=hi]
            if len(sel)>=20: comeback_rows.append({"group":f"{label} · {dlabel}",**agg_comeback(sel)})
    by_year=[]
    for y in range(2021,2027):
        sel=[s for s in q4 if s["year"]==y]
        if sel: by_year.append({"group":str(y),**calib(sel)})
    # error de calibración ponderado (ECE) en Q4 por deciles
    ece=sum(b["n"]*abs(b["pred_mean"]-b["actual_home"]) for b in bins)/sum(b["n"] for b in bins) if bins else None
    out={"meta":{"source":"nflverse play-by-play 2021-2026 REG (CC-BY 4.0); WP de nflfastR",
      "games":games,"ties":ties,"snapshots":len(snaps),"q4_snapshots":len(q4),
      "q4_calib":calib(q4),"all_calib":calib(snaps),"ece_q4_deciles":round(ece,4) if ece else None,
      "limit_label":"WP de nflfastR, no modelo propio; auditoría de calibración en snapshots (uno por partido y ventana). Ventanas del mismo partido correlacionadas entre sí. Empate cuenta 0.5. 2026 en curso. No se afirma calibración fuera de muestra del modelo original.",
      "method":"REG 2021-2026; snapshot = primera jugada con game_seconds_remaining<=umbral (2700/1800/900/600/300/120/60); calibración home_wp y vegas_home_wp (media vs frecuencia, Brier, log-loss, ECE por deciles en Q4); remontada = equipo que pierde al snapshot, por déficit y tiempo."},
      "by_window":by_window,"q4_bins":bins,"comeback":comeback_rows,"by_year_q4":by_year}
    dest=REPO/"docs/data/nfl_wp_calibration.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(games,ties,len(snaps),calib(q4),calib(snaps),"ECE",ece)
    print(by_window); print(bins); print(comeback_rows); print(by_year); print("->",dest)
if __name__=="__main__": main()
