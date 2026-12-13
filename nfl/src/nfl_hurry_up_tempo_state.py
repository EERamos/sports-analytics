#!/usr/bin/env python3
"""
Hurry-up medido: tempo real por estado del partido — NFL 2021-2026.
Datos: nflverse play-by-play (CC-BY 4.0); EPA de nflfastR.
Verificación: end_clock_time (hora real de fin de jugada) existe 2022-2026
(0 en 2021) y play_clock viene en 0 siempre: el tempo real entre jugadas se
mide como diferencia de end_clock_time entre jugadas consecutivas del mismo
drive. No-huddle (pieza 90) ya midió la ETIQUETA y segundos de reloj de
juego; two-minute (pieza 32) la ventana <=2:00. Esta mide el ritmo real
(segundos de reloj de pared por jugada) según el estado: marcador x tiempo,
incluido quemar reloj ganando, y el resultado del drive según su ritmo.
Método: REG pass/run con EPA. Tempo = diferencia de end_clock_time con la
jugada anterior del mismo equipo/drive (2022-2026), recortado a 5-120 s
(fuera: timeouts/revisiones/lesiones, contados). Estados por score_differential
y game_seconds_remaining. Drive: ritmo medio del drive, resultado
(fixed_drive_result) y puntos proxy (TD=7, FG=3) por estado al inicio.
Límites: end_clock_time incluye la duración de la jugada anterior y paradas
cortas no marcadas; la mediana manda. Selección extrema por estado (quien
pierde acelera porque debe). 2026 en curso. Asociación, no causalidad.
Uso: python3 nfl/src/nfl_hurry_up_tempo_state.py
Salida: docs/data/nfl_hurry_up_tempo_state.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, datetime, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def state(diff,sec):
    if sec<=120 and diff<0: return "Perdiendo · últimos 2:00"
    if sec<=300 and -8<=diff<0: return "Perdiendo 1–8 · últimos 5:00"
    if sec<=900 and diff<=-9: return "Perdiendo 9+ · 4º cuarto"
    if sec<=300 and diff==0: return "Empatado · últimos 5:00"
    if sec<=300 and 1<=diff<=8: return "Ganando 1–8 · últimos 5:00"
    if sec<=900 and diff>=9: return "Ganando 9+ · 4º cuarto"
    if abs(diff)<=8: return "Neutral (|dif| ≤8)"
    return "Otra situación"
ORDER=["Perdiendo · últimos 2:00","Perdiendo 1–8 · últimos 5:00",
       "Perdiendo 9+ · 4º cuarto","Empatado · últimos 5:00",
       "Ganando 1–8 · últimos 5:00","Ganando 9+ · 4º cuarto",
       "Neutral (|dif| ≤8)","Otra situación"]
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    tempos=[r["tempo"] for r in sel if r["tempo"] is not None]
    return {"n":n,"tempo_n":len(tempos),
      "tempo_median":round(statistics.median(tempos),1) if tempos else None,
      "tempo_mean":round(fmean(tempos),1) if tempos else None,
      "fast_pct":round(fmean(t<=25 for t in tempos),4) if tempos else None,
      "epa_per_play":round(fmean(r["epa"] for r in sel),4),
      "success_pct":round(fmean(r["success"] for r in sel),4),
      "pass_rate":round(fmean(r["play_type"]=="pass" for r in sel),4),
      "no_huddle_pct":round(fmean(r["no_huddle"] for r in sel),4),
      "shotgun_pct":round(fmean(r["shotgun"] for r in sel),4),
      "yards_mean":round(fmean(r["yards"] for r in sel),2)}
def drive_agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    tempos=[r["tempo_median"] for r in sel if r["tempo_median"] is not None]
    return {"n":n,"plays_mean":round(fmean(r["plays"] for r in sel),1),
      "tempo_median":round(statistics.median(tempos),1) if tempos else None,
      "epa_per_play":round(sum(r["epa_mean"]*r["plays"] for r in sel)/sum(r["plays"] for r in sel),4),
      "td_pct":round(fmean(r["result"]=="Touchdown" for r in sel),4),
      "score_pct":round(fmean(r["result"] in ("Touchdown","Field goal")
                               for r in sel),4),
      "points_proxy":round(fmean(r["points"] for r in sel),2),
      "punt_pct":round(fmean(r["result"]=="Punt" for r in sel),4),
      "turnover_pct":round(fmean(r["result"] in
        ("Turnover","Turnover on downs") for r in sel),4)}
def main():
    rows=[]; drives=[]; excluded=Counter(); dates=[]
    for year in range(2021,2027):
        games=defaultdict(list)
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG": continue
                if r["play_type"] not in ("pass","run"): continue
                epa=fnum(r["epa"]); diff=fnum(r["score_differential"])
                sec=fnum(r["game_seconds_remaining"])
                if epa is None or diff is None or sec is None: continue
                if not r["posteam"] or not r["fixed_drive"]: continue
                dates.append(r["game_date"])
                wall=None
                if r.get("end_clock_time"):
                    try: wall=datetime.datetime.fromisoformat(
                        r["end_clock_time"].replace("Z","+00:00")).timestamp()
                    except ValueError: wall=None
                games[(r["game_id"],r["fixed_drive"])].append({
                  "year":year,"team":r["posteam"],"play_id":fnum(r["play_id"]) or 0,
                  "play_type":r["play_type"],"epa":epa,"diff":diff,"sec":sec,
                  "state":state(diff,sec),"wall":wall,
                  "success":1 if r["success"] in ("1","1.0") else 0,
                  "no_huddle":1 if r["no_huddle"] in ("1","1.0") else 0,
                  "shotgun":1 if r["shotgun"] in ("1","1.0") else 0,
                  "yards":fnum(r["yards_gained"]) or 0.0,
                  "result":r["fixed_drive_result"],
                  "qtr":int(float(r["qtr"])) if r["qtr"] else None})
        for key,plays in games.items():
            plays.sort(key=lambda r:r["play_id"])
            for i,p in enumerate(plays):
                p["tempo"]=None
                if i and p["wall"] is not None and plays[i-1]["wall"] is not None:
                    dt=p["wall"]-plays[i-1]["wall"]
                    if 5<=dt<=120: p["tempo"]=dt
                    else: excluded["tempo_fuera_5_120"]+=1
                rows.append(p)
            tempos=[p["tempo"] for p in plays if p["tempo"] is not None]
            first=plays[0]
            drives.append({"team":first["team"],"year":year,
              "state":first["state"],"plays":len(plays),
              "tempo_median":statistics.median(tempos) if tempos else None,
              "epa_mean":fmean(p["epa"] for p in plays),
              "result":first["result"],
              "points":7 if first["result"]=="Touchdown" else
                        3 if first["result"]=="Field goal" else 0})
    by_state=[{"group":s,**agg([r for r in rows if r["state"]==s])}
              for s in ORDER if any(r["state"]==s for r in rows)]
    by_tempo=[]
    for label,lo,hi in (("≤20 s/jugada",0,20),("20–25",20,25),("25–30",25,30),
                        ("30–40",30,40),("40+ s/jugada",40,999)):
        sel=[r for r in rows if r["tempo"] is not None and lo<r["tempo"]<=hi]
        if sel: by_tempo.append({"group":label,**agg(sel)})
    by_tempo_hurry=[]
    hurry=[r for r in rows if r["state"].startswith("Perdiendo")]
    for label,lo,hi in (("Perdiendo · ≤25 s",0,25),("Perdiendo · 25–35",25,35),
                        ("Perdiendo · 35+ s",35,999)):
        sel=[r for r in hurry if r["tempo"] is not None and lo<r["tempo"]<=hi]
        if sel: by_tempo_hurry.append({"group":label,**agg(sel)})
    by_drive_state=[{"group":s,**drive_agg([d for d in drives if d["state"]==s])}
                    for s in ORDER if any(d["state"]==s for d in drives)]
    by_drive_tempo=[]
    for label,lo,hi in (("Drive rápido ≤25 s",0,25),("25–32",25,32),
                        ("Drive lento 32+ s",32,999)):
        sel=[d for d in drives if d["tempo_median"] is not None
             and lo<d["tempo_median"]<=hi and d["plays"]>=4]
        if sel: by_drive_tempo.append({"group":label,**drive_agg(sel)})
    team_map=defaultdict(list)
    for r in rows:
        if r["state"].startswith("Perdiendo") and r["tempo"] is not None:
            team_map[r["team"]].append(r)
    teams=[{"team":t,**agg(sel)} for t,sel in team_map.items() if len(sel)>=200]
    teams.sort(key=lambda r:r["tempo_median"])
    by_year=[{"group":str(y),**agg([r for r in rows if r["year"]==y])}
             for y in range(2021,2027)]
    out={"meta":{"source":"nflverse play-by-play (CC-BY 4.0); EPA nflfastR",
      "seasons":[2021,2026],"date_min":min(dates),"date_max":max(dates),
      "plays":len(rows),"drives":len(drives),"excluded":dict(excluded),
      "tempo_plays":sum(1 for r in rows if r["tempo"] is not None),
      "overall":agg(rows),
      "limit_label":"Tempo = segundos de reloj de pared entre fin de jugada y fin de la siguiente del mismo drive (end_clock_time, solo 2022-2026; 2021 sin campo), recorte 5-120 s: incluye la jugada y paradas cortas, la mediana manda. No-huddle (pieza 90) es la etiqueta; esto es el ritmo medido por estado. Selección extrema: acelerar perdiendo es necesidad, no experimento. 2026 en curso.",
      "method":"REG pass/run 2021-2026: estado por marcador x tiempo restante; tempo real 2022-2026 entre jugadas del drive; EPA/éxito/pass/no-huddle por estado y banda de tempo; drives por estado inicial y ritmo (resultado y puntos proxy TD=7/FG=3)."},
      "by_state":by_state,"by_tempo":by_tempo,"by_tempo_hurry":by_tempo_hurry,
      "by_drive_state":by_drive_state,"by_drive_tempo":by_drive_tempo,
      "by_year":by_year,"teams_hurry":teams}
    dest=REPO/"docs/data/nfl_hurry_up_tempo_state.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),len(drives),out["meta"]["tempo_plays"],dict(excluded),agg(rows))
    print(by_state); print(by_tempo); print(by_tempo_hurry)
    print(by_drive_state); print(by_drive_tempo); print(by_year)
    print(teams[:5]); print(teams[-3:]); print("->",dest)
if __name__=="__main__": main()
