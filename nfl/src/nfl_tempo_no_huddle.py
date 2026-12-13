#!/usr/bin/env python3
"""
Tempo y no-huddle: EPA y segundos entre jugadas (proxy) — NFL.

Datos: nflverse pbp (CC-BY 4.0), EPA modelo nflfastR. 2026 en curso
(semanas 1-14 en caché).

Verificación de campos: pbp trae no_huddle (0/1 por jugada), shotgun,
game_seconds_remaining, drive/fixed_drive, order_sequence, qtr,
score_differential, down/ydstogo, play_type, epa, timeout,
incomplete_pass, out_of_bounds. play_clock existe pero viene en 0 en
la práctica (se cuenta y se declara: NO se usa). «Segundos entre
jugadas» = proxy propio: diferencia de game_seconds_remaining entre
jugadas consecutivas del mismo equipo/drive/cuarto. Es reloj de
juego, no reloj real: tras incompleto/fuera el reloj se detiene y el
proxy subestima el tiempo real de preparación; por eso el corte
principal de tempo exige jugada previa con reloj corriendo
(completa o carrera, sin timeout entre medias según campos).
No-huddle es etiqueta de la fuente, no velocidad medida.

Método (propio, declarado)
--------------------------
- REG 2021-2026, pase/carrera sin spike/kneel.
- No-huddle vs huddle: EPA crudo y residuo contra celda
  down x banda de distancia x tipo de jugada; por situación
  (neutral / perdiendo tarde / ganando tarde / two-minute).
- Tempo proxy en bandas de segundos de reloj (solo reloj corriendo).
- Equipos: cuota no-huddle en neutral y residuo; persistencia anual.
Límites: selección situacional enorme (se declara; neutral es el
corte honesto); EPA nflfastR; 2026 incompleto; asociación.
Uso: python3 nfl/src/nfl_tempo_no_huddle.py
Salida: docs/data/nfl_tempo.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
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
def dist_band(d):
    return "1-3" if d<=3 else "4-6" if d<=6 else "7-9" if d<=9 else "10+"
def situation(r):
    if r["half_sec"]<=120: return "Two-minute (≤2:00 de mitad)"
    if r["score_diff"]<=-9 and r["game_sec"]<=900: return "Perdiendo 9+ en el 4º"
    if r["score_diff"]>=9 and r["game_sec"]<=900: return "Ganando 9+ en el 4º"
    if abs(r["score_diff"])<=8: return "Neutral (|dif| ≤8)"
    return "Otra situación"
def summ(sel):
    n=len(sel)
    return {"n":n,"epa":round(statistics.mean(r["epa"] for r in sel),3),
      "resid_epa":round(statistics.mean(r["resid"] for r in sel),3),
      "pass_share":round(statistics.mean(r["play"]=="pass" for r in sel),4),
      "success_pct":round(statistics.mean(r["success"] for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4)}
def main():
    rows=[]; excluded=Counter(); play_clock_nonzero=0; play_clock_total=0
    for year in YEARS:
        games=defaultdict(list)
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"]!="REG": continue
                pc=fnum(r.get("play_clock"))
                if pc is not None:
                    play_clock_total+=1; play_clock_nonzero+=pc!=0
                if r["play_type"] not in ("pass","run"):
                    excluded[f"play_type_{r['play_type']}"]+=1; continue
                if fnum(r.get("qb_spike")) or fnum(r.get("qb_kneel")):
                    excluded["spike_kneel"]+=1; continue
                epa=fnum(r["epa"]); down=fnum(r["down"]); dist=fnum(r["ydstogo"])
                if None in (epa,down,dist): excluded["sin_epa_down_dist"]+=1; continue
                row={"year":year,"game":r["game_id"],"drive":r["fixed_drive"] or r["drive"],
                  "order":fnum(r.get("order_sequence")) or fnum(r["play_id"]) or 0,
                  "team":r["posteam"],"qtr":int(fnum(r["qtr"]) or 0),
                  "game_sec":fnum(r["game_seconds_remaining"]) or 0,
                  "half_sec":fnum(r["half_seconds_remaining"]) or 0,
                  "score_diff":fnum(r["score_differential"]) or 0,
                  "down":int(down),"dist":int(dist),"play":r["play_type"],
                  "no_huddle":bool(fnum(r.get("no_huddle"))),
                  "shotgun":bool(fnum(r.get("shotgun"))),"epa":epa,
                  "success":bool(fnum(r.get("success"))),
                  "td":bool(fnum(r.get("touchdown"))),
                  "incomplete":bool(fnum(r.get("incomplete_pass"))),
                  "out_bounds":bool(fnum(r.get("out_of_bounds"))),
                  "timeout":bool(fnum(r.get("timeout")))}
                row["situation"]=situation(row)
                games[row["game"]].append(row); rows.append(row)
        # proxy segundos entre jugadas dentro del partido
        for sel in games.values():
            sel.sort(key=lambda r:r["order"])
            prev=None
            for r in sel:
                r["gap_clock"]=None; r["prev_running"]=False
                if (prev and prev["team"]==r["team"] and prev["drive"]==r["drive"]
                        and prev["qtr"]==r["qtr"]):
                    gap=prev["game_sec"]-r["game_sec"]
                    if 0<=gap<=90:
                        r["gap_clock"]=gap
                        r["prev_running"]=not (prev["incomplete"] or prev["out_bounds"]
                                               or prev["timeout"] or r["timeout"])
                prev=r
    # esperado por celda down x banda x tipo
    cells=defaultdict(list)
    for r in rows: cells[(r["down"],dist_band(r["dist"]),r["play"])].append(r["epa"])
    expected={k:statistics.mean(v) for k,v in cells.items()}
    for r in rows: r["resid"]=r["epa"]-expected[(r["down"],dist_band(r["dist"]),r["play"])]
    by_huddle=[{"group":"No-huddle",**summ([r for r in rows if r["no_huddle"]])},
               {"group":"Huddle",**summ([r for r in rows if not r["no_huddle"]])}]
    by_situation=[]
    for sit in ("Neutral (|dif| ≤8)","Two-minute (≤2:00 de mitad)",
                "Perdiendo 9+ en el 4º","Ganando 9+ en el 4º","Otra situación"):
        for nh,label in ((True,"no-huddle"),(False,"huddle")):
            sel=[r for r in rows if r["situation"]==sit and r["no_huddle"]==nh]
            if len(sel)>=100:
                base=[r for r in rows if r["situation"]==sit]
                by_situation.append({"group":f"{sit} · {label}","situation":sit,
                  "share_of_situation":round(len(sel)/len(base),4),**summ(sel)})
    by_down=[]
    for d in (1,2,3,4):
        for nh,label in ((True,"no-huddle"),(False,"huddle")):
            sel=[r for r in rows if r["down"]==d and r["no_huddle"]==nh]
            if len(sel)>=100:
                by_down.append({"group":f"{d}º down · {label}","down":d,**summ(sel)})
    tempo=[r for r in rows if r["gap_clock"] is not None and r["prev_running"]]
    by_tempo=[]
    for lo,hi,label in ((0,15,"≤15 s de reloj"),(16,25,"16–25 s"),(26,35,"26–35 s"),
                        (36,90,"36+ s")):
        sel=[r for r in tempo if lo<=r["gap_clock"]<=hi]
        by_tempo.append({"group":label,"share":round(len(sel)/len(tempo),4),
          "no_huddle_share":round(statistics.mean(r["no_huddle"] for r in sel),4),
          **summ(sel)})
    by_tempo_neutral=[]
    tempo_n=[r for r in tempo if r["situation"]=="Neutral (|dif| ≤8)"]
    for lo,hi,label in ((0,15,"Neutral · ≤15 s"),(16,25,"Neutral · 16–25 s"),
                        (26,35,"Neutral · 26–35 s"),(36,90,"Neutral · 36+ s")):
        sel=[r for r in tempo_n if lo<=r["gap_clock"]<=hi]
        if sel: by_tempo_neutral.append({"group":label,
          "share":round(len(sel)/len(tempo_n),4),**summ(sel)})
    gaps_nh=[r["gap_clock"] for r in tempo if r["no_huddle"]]
    gaps_h=[r["gap_clock"] for r in tempo if not r["no_huddle"]]
    by_year=[]
    for y in YEARS:
        sel=[r for r in rows if r["year"]==y]
        nh=[r for r in sel if r["no_huddle"]]
        by_year.append({"group":str(y),"n":len(sel),
          "no_huddle_share":round(len(nh)/len(sel),4),
          "epa_no_huddle":round(statistics.mean(r["epa"] for r in nh),3),
          "epa_huddle":round(statistics.mean(r["epa"] for r in sel if not r["no_huddle"]),3)})
    neutral=[r for r in rows if r["situation"]=="Neutral (|dif| ≤8)"]
    teams=[]
    tg=defaultdict(list)
    for r in neutral: tg[r["team"]].append(r)
    for team,sel in tg.items():
        nh=[r for r in sel if r["no_huddle"]]
        teams.append({"team":team,"neutral_plays":len(sel),
          "no_huddle_share_neutral":round(len(nh)/len(sel),4),
          "resid_no_huddle":round(statistics.mean(r["resid"] for r in nh),3) if nh else None,
          "epa_neutral":round(statistics.mean(r["epa"] for r in sel),3)})
    teams.sort(key=lambda x:-x["no_huddle_share_neutral"])
    tsy=defaultdict(list)
    for r in neutral: tsy[(r["team"],r["year"])].append(r)
    pairs=[]
    for (team,year),sel in tsy.items():
        nxt=tsy.get((team,year+1),[])
        if len(sel)>=300 and len(nxt)>=300:
            pairs.append((statistics.mean(r["no_huddle"] for r in sel),
                          statistics.mean(r["no_huddle"] for r in nxt)))
    out={"meta":{"source":"nflverse pbp CC-BY 4.0, REG 2021-2026 (2026 semanas 1-14 en caché); EPA nflfastR",
      "plays":len(rows),"excluded":dict(excluded),
      "no_huddle_plays":sum(r["no_huddle"] for r in rows),
      "play_clock_nonzero":play_clock_nonzero,"play_clock_total":play_clock_total,
      "tempo_proxy_plays":len(tempo),
      "gap_median_no_huddle_s":statistics.median(gaps_nh) if gaps_nh else None,
      "gap_median_huddle_s":statistics.median(gaps_h) if gaps_h else None,
      "limit_label":"no_huddle es etiqueta de la fuente; play_clock viene en 0 (contado, no usado). Segundos = reloj de juego entre snaps del mismo drive/cuarto tras jugada con reloj corriendo (proxy: no es tiempo real). Selección situacional enorme: el corte neutral es el honesto. Residuo ajusta down x banda de distancia x tipo. 2026 incompleto.",
      "method":"No-huddle vs huddle por situación/down con residuo por celda; tempo proxy en bandas; equipos en neutral."},
      "by_huddle":by_huddle,"by_situation":by_situation,"by_down":by_down,
      "by_tempo":by_tempo,"by_tempo_neutral":by_tempo_neutral,
      "by_year":by_year,"teams":teams,
      "persistence":{"pairs":len(pairs),"no_huddle_share_year_corr":corr(pairs)}}
    dest=REPO/"docs/data/nfl_tempo.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("plays",len(rows),"nh",out["meta"]["no_huddle_plays"],
          "play_clock nonzero",play_clock_nonzero,"/",play_clock_total)
    print(by_huddle);print(by_situation);print(by_down);print(by_tempo)
    print(by_tempo_neutral);print(by_year);print(teams[:6],teams[-4:])
    print(out["persistence"]);print("->",dest)
if __name__=="__main__": main()
