#!/usr/bin/env python3
"""
Techo, superficie y clima: EPA — NFL 2021-2026.
Datos: nflverse play-by-play (CC-BY 4.0); EPA de nflfastR.
Verificación: roof (outdoors/dome/closed/open), surface, temp y wind
verificados en caché 2021-2026. temp/wind vienen vacíos bajo techo (2 anomalías anuladas) y faltan en
201/1,021 outdoors (concentrado en 2022 y 2026): el análisis de clima
es solo outdoors con dato (820 partidos) y así se declara. Selección: el techo es del estadio/equipo y el clima del
calendario/ciudad; |spread| y total_line como controles de selección.
Método: partidos REG; jugadas pass/run con EPA. Por partido: EPA/jugada
total, pase y carrera, pass rate, puntos, margen, cerrado <=7, sacks e
intercepciones por jugada de pase (si los campos están). Grupos: roof,
superficie agrupada (grass vs artificial), temp por bandas y wind por
bandas (solo outdoors), cruce frío+viento, temporada. Equipos en domo
contra exterior (mín. 15 en cada rama) como tabla de selección.
Límites: nada es aleatorio — domo concentra ciertos equipos/ciudades y
el frío concentra diciembre/enero y el norte; temp/wind son del kickoff
reportado, no por jugada; superficie cambia por estadio y año; 2026 en
curso; descripción con controles, no causalidad.
Uso: python3 nfl/src/nfl_roof_weather_epa.py
Salida: docs/data/nfl_roof_weather_epa.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    plays=sum(r["plays"] for r in sel)
    passes=sum(r["pass_plays"] for r in sel); runs=plays-passes
    def mean(key,rows=sel):
        vals=[r[key] for r in rows if r[key] is not None]
        return round(statistics.mean(vals),4) if vals else None
    return {"n":n,"plays":plays,
      "epa_per_play":round(sum(r["epa_sum"] for r in sel)/plays,4),
      "pass_epa_pp":round(sum(r["pass_epa_sum"] for r in sel)/passes,4) if passes else None,
      "rush_epa_pp":round(sum(r["rush_epa_sum"] for r in sel)/runs,4) if runs else None,
      "pass_rate":round(passes/plays,4),
      "total_points_mean":round(statistics.mean(r["total"] for r in sel),2),
      "margin_abs_mean":round(statistics.mean(abs(r["result"]) for r in sel),2),
      "close_pct":round(statistics.mean(abs(r["result"])<=7 for r in sel),4),
      "home_win_pct":round(statistics.mean(r["result"]>0 for r in sel),4),
      "sack_rate":round(sum(r["sacks"] for r in sel)/passes,4) if passes else None,
      "int_rate":round(sum(r["ints"] for r in sel)/passes,4) if passes else None,
      "abs_spread_mean":round(statistics.mean(abs(r["spread"]) for r in sel
                              if r["spread"] is not None),2)
        if any(r["spread"] is not None for r in sel) else None,
      "total_line_mean":round(statistics.mean(r["total_line"] for r in sel
                              if r["total_line"] is not None),2)
        if any(r["total_line"] is not None for r in sel) else None,
      "temp_mean":mean("temp"),"wind_mean":mean("wind")}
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
                    g=games[gid]={"year":year,"game_id":gid,"date":row[ix["game_date"]],
                      "home":row[ix["home_team"]],"away":row[ix["away_team"]],
                      "roof":row[ix["roof"]] or "sin dato",
                      "surface":(row[ix["surface"]] or "").strip() or "sin dato",
                      "temp":fnum(row[ix["temp"]]),"wind":fnum(row[ix["wind"]]),
                      "result":fnum(row[ix["result"]]),"total":fnum(row[ix["total"]]),
                      "spread":fnum(row[ix["spread_line"]]),
                      "total_line":fnum(row[ix["total_line"]]),
                      "epa_sum":0.0,"pass_epa_sum":0.0,"rush_epa_sum":0.0,
                      "plays":0,"pass_plays":0,"sacks":0,"ints":0,
                      "_epa":defaultdict(float),"_plays":Counter()}
                if row[ix["play_type"]] in ("pass","run") and row[ix["posteam"]]:
                    epa=fnum(row[ix["epa"]])
                    if epa is None: continue
                    g["epa_sum"]+=epa; g["plays"]+=1
                    g["_epa"][row[ix["posteam"]]]+=epa; g["_plays"][row[ix["posteam"]]]+=1
                    if row[ix["play_type"]]=="pass":
                        g["pass_epa_sum"]+=epa; g["pass_plays"]+=1
                        if "sack" in ix and row[ix["sack"]]=="1": g["sacks"]+=1
                        if "interception" in ix and row[ix["interception"]]=="1": g["ints"]+=1
                    else:
                        g["rush_epa_sum"]+=epa
    rows=[g for g in games.values()
          if g["plays"] and g["result"] is not None and g["total"] is not None]
    for g in rows:
        if g["roof"]!="outdoors": g["temp"]=g["wind"]=None
        g["surface_group"]="grass" if g["surface"]=="grass" else \
            "sin dato" if g["surface"]=="sin dato" else "artificial"
        g["indoor"]=1 if g["roof"] in ("dome","closed") else 0
    overall=agg(rows)
    roof_counts=Counter(r["roof"] for r in rows)
    surf_counts=Counter(r["surface"] for r in rows)
    by_roof=[{"group":k,**agg([r for r in rows if r["roof"]==k])}
             for k in ("outdoors","dome","closed","open") if roof_counts.get(k)]
    by_indoor=[{"group":"Bajo techo (dome/cerrado)",**agg([r for r in rows if r["indoor"]])},
               {"group":"Exterior (outdoors/open)",**agg([r for r in rows if not r["indoor"]])}]
    by_surface=[{"group":k,**agg([r for r in rows if r["surface_group"]==k])}
                for k in ("grass","artificial","sin dato")
                if any(r["surface_group"]==k for r in rows)]
    by_surface_detail=[{"group":k,**agg([r for r in rows if r["surface"]==k])}
                       for k,v in surf_counts.most_common() if v>=30]
    outdoor=[r for r in rows if r["roof"]=="outdoors" and r["temp"] is not None]
    by_temp=[]
    for label,lo,hi in (("≤32°F (≤0°C)",-99,33),("33–45°F",33,46),
                        ("46–60°F",46,61),("61–75°F",61,76),("76°F+",76,999)):
        sel=[r for r in outdoor if lo<=r["temp"]<hi]
        if sel: by_temp.append({"group":label,**agg(sel)})
    by_wind=[]
    for label,lo,hi in (("Viento 0–5 mph",0,6),("6–10 mph",6,11),
                        ("11–15 mph",11,16),("16+ mph",16,999)):
        sel=[r for r in outdoor if r["wind"] is not None and lo<=r["wind"]<hi]
        if sel: by_wind.append({"group":label,**agg(sel)})
    cross=[]
    for label,fn in (("Frío ≤45°F y viento 11+",lambda r:r["temp"]<=45 and (r["wind"] or 0)>=11),
                     ("Frío ≤45°F, viento ≤10",lambda r:r["temp"]<=45 and (r["wind"] or 0)<=10),
                     ("Templado 46–75°F, viento ≤10",lambda r:46<=r["temp"]<=75 and (r["wind"] or 0)<=10),
                     ("Calor 76°F+",lambda r:r["temp"]>=76)):
        sel=[r for r in outdoor if fn(r)]
        if sel: cross.append({"group":label,**agg(sel)})
    by_year=[]
    for y in range(2021,2027):
        sel=[r for r in rows if r["year"]==y]
        if sel: by_year.append({"group":str(y),**agg(sel),
          "indoor_n":sum(r["indoor"] for r in sel),
          "indoor_epa_pp":agg([r for r in sel if r["indoor"]]).get("epa_per_play"),
          "outdoor_epa_pp":agg([r for r in sel if not r["indoor"]]).get("epa_per_play")})
    team_map=defaultdict(lambda:{"indoor":[],"outdoor":[]})
    for r in rows:
        for team in (r["home"],r["away"]):
            own=r["_epa"][team]/r["_plays"][team] if r["_plays"][team] else None
            if own is not None:
                team_map[team]["indoor" if r["indoor"] else "outdoor"].append(own)
    teams=[]
    for t,v in team_map.items():
        if len(v["indoor"])>=15 and len(v["outdoor"])>=15:
            teams.append({"team":t,"indoor_games":len(v["indoor"]),
              "outdoor_games":len(v["outdoor"]),
              "indoor_epa_pp":round(statistics.mean(v["indoor"]),4),
              "outdoor_epa_pp":round(statistics.mean(v["outdoor"]),4),
              "diff":round(statistics.mean(v["indoor"])-statistics.mean(v["outdoor"]),4)})
    teams.sort(key=lambda r:-r["diff"])
    clean=[{k:v for k,v in r.items() if not k.startswith("_")} for r in rows]
    out={"meta":{"source":"nflverse play-by-play 2021-2026 (CC-BY 4.0); EPA de nflfastR",
      "games_reg":len(rows),"overall":overall,
      "roof_counts":dict(roof_counts),"surface_counts":dict(surf_counts),
      "outdoor_with_temp":len(outdoor),
      "temp_range":[min(r["temp"] for r in outdoor),max(r["temp"] for r in outdoor)],
      "wind_max":max(r["wind"] for r in outdoor if r["wind"] is not None),
      "limit_label":"El techo es del estadio y el clima del calendario/ciudad: selección declarada con |spread| y total_line como controles. temp/wind solo en exteriores (kickoff reportado, no por jugada). Superficie agrupada grass/artificial. 2026 en curso; descripción, no causalidad.",
      "method":"REG 2021-2026; EPA/jugada pass/run total/pase/carrera, pass rate, puntos, cerrado, sack/INT por pase; roof, bajo techo vs exterior, superficie, bandas temp/wind solo outdoors, cruce frío-viento, temporada; equipos 15+ en cada rama."},
      "by_roof":by_roof,"by_indoor":by_indoor,"by_surface":by_surface,
      "by_surface_detail":by_surface_detail,"by_temp":by_temp,
      "by_wind":by_wind,"cross":cross,"by_year":by_year,"teams":teams,
      "games":clean}
    dest=REPO/"docs/data/nfl_roof_weather_epa.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),overall,dict(roof_counts),dict(surf_counts),len(outdoor))
    print(by_roof); print(by_indoor); print(by_surface); print(by_temp)
    print(by_wind); print(cross); print(teams[:6]); print(teams[-4:])
    print("->",dest)
if __name__=="__main__": main()
