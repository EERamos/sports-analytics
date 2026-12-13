#!/usr/bin/env python3
"""
Primetime y divisional: diferencial EPA — NFL 2021-2026.
Datos: nflverse pbp (CC-BY 4.0). Calibración spread/total ya en pieza
130: esta compara el juego, no la línea.
Verificación: start_time (M/D/YY, HH:MM:SS), game_date, div_game, epa,
posteam, play_type, result, total, spread_line/total_line verificados en
caché 2021-2026. No hay weekday/gametime: el día sale de game_date y
primetime es proxy declarado (inicio >=19:00 en start_time, hora del
Este en nflfastR; captura TNF/SNF/MNF y sábados nocturnos, no la
ventana tardía de domingo 16:25).
Método: partidos REG; jugadas pass/run con EPA. Por partido: EPA/jugada
ofensiva de cada equipo, diferencial local-visitante, EPA total del
partido, margen, puntos, partido cerrado (<=7). Grupos: primetime vs
no, divisional vs no, cruce 2x2, día de semana, temporada. Control de
selección: |spread| medio por grupo (primetime elige mejores partidos).
Equipos en primetime (mín. 8 partidos): diferencial EPA propio-rival.
Límites: proxy de horario, no ventana TV oficial; selección de partidos
no aleatoria (primetime/divisional no causan EPA); EPA de nflfastR;
2026 en curso; descripción, no causalidad.
Uso: python3 nfl/src/nfl_primetime_divisional_epa.py
Salida: docs/data/nfl_primetime_epa.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    plays=sum(r["plays"] for r in sel)
    return {"n":n,"plays":plays,
      "epa_per_play":round(sum(r["epa_sum"] for r in sel)/plays,4) if plays else None,
      "home_epa_pp":round(statistics.mean(r["home_epa_pp"] for r in sel),4),
      "away_epa_pp":round(statistics.mean(r["away_epa_pp"] for r in sel),4),
      "epa_diff_home":round(statistics.mean(r["home_epa_pp"]-r["away_epa_pp"] for r in sel),4),
      "abs_epa_diff":round(statistics.mean(abs(r["home_epa_pp"]-r["away_epa_pp"]) for r in sel),4),
      "home_win_pct":round(statistics.mean(r["result"]>0 for r in sel),4),
      "margin_abs_mean":round(statistics.mean(abs(r["result"]) for r in sel),2),
      "close_pct":round(statistics.mean(abs(r["result"])<=7 for r in sel),4),
      "one_score_pct":round(statistics.mean(abs(r["result"])<=8 for r in sel),4),
      "total_points_mean":round(statistics.mean(r["total"] for r in sel),2),
      "abs_spread_mean":round(statistics.mean(abs(r["spread"]) for r in sel
                              if r["spread"] is not None),2)
        if any(r["spread"] is not None for r in sel) else None,
      "total_line_mean":round(statistics.mean(r["total_line"] for r in sel
                              if r["total_line"] is not None),2)
        if any(r["total_line"] is not None for r in sel) else None,
      "pass_rate":round(sum(r["pass_plays"] for r in sel)/plays,4) if plays else None}
def main():
    games={}
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            rd=csv.reader(f); hdr=next(rd); ix={c:i for i,c in enumerate(hdr)}
            for row in rd:
                if row[ix["season_type"]]!="REG": continue
                gid=row[ix["game_id"]]
                g=games.get(gid)
                if g is None:
                    st=row[ix["start_time"]]
                    hour=None
                    if "," in st:
                        try: hour=int(st.split(",")[1].strip().split(":")[0])
                        except ValueError: hour=None
                    gd=row[ix["game_date"]]
                    try:
                        y,m,d=(int(x) for x in gd.split("-")); wd=DAYS[date(y,m,d).weekday()]
                    except ValueError: wd="?"
                    g=games[gid]={"year":year,"game_id":gid,"date":gd,"weekday":wd,
                      "start_hour":hour,"primetime":1 if (hour is not None and hour>=19) else 0,
                      "divisional":1 if row[ix["div_game"]]=="1" else 0,
                      "home":row[ix["home_team"]],"away":row[ix["away_team"]],
                      "week":row[ix["week"]],"result":fnum(row[ix["result"]]),
                      "total":fnum(row[ix["total"]]),"spread":fnum(row[ix["spread_line"]]),
                      "total_line":fnum(row[ix["total_line"]]),
                      "_epa":defaultdict(float),"_plays":Counter(),"pass_plays":0}
                if row[ix["play_type"]] in ("pass","run") and row[ix["posteam"]]:
                    epa=fnum(row[ix["epa"]])
                    if epa is None: continue
                    team=row[ix["posteam"]]
                    g["_epa"][team]+=epa; g["_plays"][team]+=1
                    if row[ix["play_type"]]=="pass": g["pass_plays"]+=1
    rows=[]
    for g in games.values():
        hp,ap=g["_plays"][g["home"]],g["_plays"][g["away"]]
        if not hp or not ap or g["result"] is None or g["total"] is None: continue
        rows.append({k:v for k,v in g.items() if not k.startswith("_")} | {
          "home_epa_pp":round(g["_epa"][g["home"]]/hp,4),
          "away_epa_pp":round(g["_epa"][g["away"]]/ap,4),
          "epa_sum":round(g["_epa"][g["home"]]+g["_epa"][g["away"]],3),
          "plays":hp+ap})
    overall=agg(rows)
    by_prime=[{"group":"Primetime (proxy ≥19:00 ET)",**agg([r for r in rows if r["primetime"]])},
              {"group":"No primetime",**agg([r for r in rows if not r["primetime"]])}]
    by_div=[{"group":"Divisional",**agg([r for r in rows if r["divisional"]])},
            {"group":"No divisional",**agg([r for r in rows if not r["divisional"]])}]
    cross=[]
    for label,p,d in (("Primetime · divisional",1,1),("Primetime · no divisional",1,0),
                      ("No primetime · divisional",0,1),("No primetime · no divisional",0,0)):
        sel=[r for r in rows if r["primetime"]==p and r["divisional"]==d]
        if sel: cross.append({"group":label,**agg(sel)})
    by_day=[]
    for day in ("Jueves","Sábado","Domingo","Lunes","Viernes","Miércoles","Martes"):
        sel=[r for r in rows if r["weekday"]==day]
        if len(sel)>=10: by_day.append({"group":day,**agg(sel)})
    by_year=[]
    for y in range(2021,2027):
        sel=[r for r in rows if r["year"]==y]
        if sel:
            by_year.append({"group":str(y),**agg(sel),
              "primetime_n":sum(r["primetime"] for r in sel),
              "primetime_epa_pp":agg([r for r in sel if r["primetime"]]).get("epa_per_play"),
              "nonprime_epa_pp":agg([r for r in sel if not r["primetime"]]).get("epa_per_play")})
    team_map=defaultdict(list)
    for r in rows:
        if not r["primetime"]: continue
        team_map[r["home"]].append((r["home_epa_pp"]-r["away_epa_pp"],r["result"]>0))
        team_map[r["away"]].append((r["away_epa_pp"]-r["home_epa_pp"],r["result"]<0))
    teams=[{"team":t,"primetime_games":len(v),
            "epa_diff":round(statistics.mean(x[0] for x in v),4),
            "win_pct":round(statistics.mean(x[1] for x in v),4)}
           for t,v in team_map.items() if len(v)>=8]
    teams.sort(key=lambda r:-r["epa_diff"])
    out={"meta":{"source":"nflverse play-by-play 2021-2026 (CC-BY 4.0); EPA de nflfastR",
      "games_reg":len(rows),"overall":overall,
      "primetime_games":sum(r["primetime"] for r in rows),
      "divisional_games":sum(r["divisional"] for r in rows),
      "start_hour_counts":dict(sorted(Counter(r["start_hour"] for r in rows).items(),
                                     key=lambda kv:(kv[0] is None,kv[0]))),
      "limit_label":"Primetime es proxy por hora de inicio >=19:00 ET en start_time, no la ventana TV oficial; la ventana tardía de domingo (16:25) queda fuera. La selección no es aleatoria: primetime elige partidos atractivos y el divisional repite rival; nada de esto causa EPA. 2026 en curso.",
      "method":"REG 2021-2026; EPA/jugada pass/run por equipo-partido; diferencial local-visitante, EPA del partido, margen, cerrado <=7; primetime proxy, divisional div_game, cruce 2x2, día, temporada, |spread| como control de selección; equipos primetime mín. 8."},
      "by_primetime":by_prime,"by_divisional":by_div,"cross":cross,
      "by_weekday":by_day,"by_year":by_year,"teams_primetime":teams}
    dest=REPO/"docs/data/nfl_primetime_epa.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),overall)
    print(by_prime); print(by_div); print(cross); print(by_day)
    print(out["meta"]["start_hour_counts"]); print(teams[:6]); print(teams[-4:])
    print("->",dest)
if __name__=="__main__": main()
