#!/usr/bin/env python3
"""
Primer toque vs controlado — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) y penales excluidos.

Verificación de campos: Shot trae first_time (True en 468 tiros sin
penal; ausente = no primer toque, verificado: ningún False explícito),
technique (Normal 1,087, Half Volley 212, Volley 92, Diving Header 14,
Lob 13, Overhead Kick 7, Backheel 5), body_part, under_pressure,
outcome, statsbomb_xg, location. «Controlado» = first_time ausente:
el jugador tocó/controló antes de tirar (definición de la fuente,
no tiempo con balón: no hay tracking ni duración de posesión del tiro).

Método (propio, declarado)
--------------------------
- Primer toque vs controlado: tiros, xG/tiro, conversión, goles-xG/100,
  bajo presión %, al arco %, x medio, centralidad.
- Clave: DENTRO de bandas de xG (la selección manda: el primer toque
  nace de centros/cutbacks en buena posición) y por técnica x toque
  (Normal/Media volea/Volea/Otra agrupada n=39).
- Por body_part (pie/cabeza) x toque; jugadores 8+ tiros (cuota primer
  toque); selecciones (cuota primer toque, 20+ tiros).
Límites: first_time es etiqueta StatsBomb; xG ya incluye técnica/
posición (el residuo goles-xG es lo comparable, no el xG crudo);
un torneo; asociación, no causalidad.
Uso: python3 football/src/wc2022_first_time_shots.py
Salida: docs/data/wc2022_first_time.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
BANDS = [(0,.05,"xG 0–.05"),(.05,.10,"xG .05–.10"),(.10,.20,"xG .10–.20"),
         (.20,.35,"xG .20–.35"),(.35,9,"xG .35+")]
TECH = {"Normal":"Normal","Half Volley":"Media volea","Volley":"Volea"}
def tech_label(t): return TECH.get(t,"Otra técnica")
def summarise(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    goals=sum(s["goal"] for s in sel); xg=sum(s["xg"] for s in sel)
    return {"n":n,"share":round(n/total,4),"xg_per_shot":round(xg/n,3),
      "xg_total":round(xg,2),"goals":goals,"conv_pct":round(goals/n,4),
      "gmxg_per100":round(100*(goals-xg)/n,2),
      "under_pressure_pct":round(sum(s["pressure"] for s in sel)/n,4),
      "on_target_pct":round(sum(s["on_target"] for s in sel)/n,4),
      "shot_x_mean":round(statistics.mean(s["x"] for s in sel),1),
      "centrality_mean":round(statistics.mean(abs(s["y"]-40) for s in sel),1)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    shots=[]; tech_raw=Counter(); ft_raw=Counter(); team_matches=Counter()
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]]+=1
        team_matches[m["away_team"]["away_team_name"]]+=1
        events=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in events:
            if e.get("period",5)>=5 or e["type"]["name"]!="Shot": continue
            sh=e.get("shot") or {}
            if (sh.get("type") or {}).get("name")=="Penalty": continue
            tech=(sh.get("technique") or {}).get("name"); tech_raw[tech]+=1
            ft_raw[repr(sh.get("first_time"))]+=1
            outcome=(sh.get("outcome") or {}).get("name"); loc=e.get("location") or [0,40]
            shots.append({"player":e["player"]["name"],"team":e["team"]["name"],
              "ft":bool(sh.get("first_time")),"tech":tech_label(tech),
              "body":(sh.get("body_part") or {}).get("name"),
              "xg":sh.get("statsbomb_xg") or 0.0,"goal":outcome=="Goal",
              "on_target":outcome in ("Goal","Saved","Saved to Post"),
              "pressure":bool(e.get("under_pressure")),"x":loc[0],"y":loc[1]})
    total=len(shots)
    groups=[("Primer toque",True),("Controlado",False)]
    by_group=[{"group":g,**summarise([s for s in shots if s["ft"]==v],total)} for g,v in groups]
    by_band=[]
    for lo,hi,label in BANDS:
        for g,v in groups:
            sel=[s for s in shots if s["ft"]==v and lo<=s["xg"]<hi]
            if sel: by_band.append({"group":f"{label} · {g.lower()}","band":label,"touch":g,**summarise(sel,total)})
    by_technique=[]
    for t in ("Normal","Media volea","Volea","Otra técnica"):
        for g,v in groups:
            sel=[s for s in shots if s["tech"]==t and s["ft"]==v]
            if len(sel)>=5: by_technique.append({"group":f"{t} · {g.lower()}","technique":t,"touch":g,**summarise(sel,total)})
    by_body=[]
    for b,label in (("Right Foot","Pie derecho"),("Left Foot","Pie izquierdo"),("Head","Cabeza")):
        for g,v in groups:
            sel=[s for s in shots if s["body"]==b and s["ft"]==v]
            if sel: by_body.append({"group":f"{label} · {g.lower()}","body":label,"touch":g,**summarise(sel,total)})
    pl=defaultdict(list)
    for s in shots: pl[s["player"]].append(s)
    players=[]
    for name,sel in pl.items():
        if len(sel)<8: continue
        ft=[s for s in sel if s["ft"]]
        players.append({"player":name,"team":sel[0]["team"],"shots":len(sel),
          "ft_shots":len(ft),"ft_share":round(len(ft)/len(sel),4),
          "ft_goals":sum(s["goal"] for s in ft),
          "ft_xg":round(sum(s["xg"] for s in ft),2),
          "gmxg_per100":summarise(sel,total)["gmxg_per100"]})
    players.sort(key=lambda r:-r["ft_share"])
    teams=[]
    for team in team_matches:
        sel=[s for s in shots if s["team"]==team]
        if len(sel)<20: continue
        ft=[s for s in sel if s["ft"]]
        teams.append({"team":team,"matches":team_matches[team],"shots":len(sel),
          "ft_share":round(len(ft)/len(sel),4),
          "ft_xg_per_shot":summarise(ft,total).get("xg_per_shot"),
          "ctrl_xg_per_shot":summarise([s for s in sel if not s["ft"]],total).get("xg_per_shot"),
          "gmxg_per100":summarise(sel,total)["gmxg_per100"]})
    teams.sort(key=lambda r:-r["ft_share"])
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"shots_non_penalty":total,
      "technique_raw":dict(tech_raw),"first_time_raw":dict(ft_raw),
      "limit_label":"first_time = etiqueta StatsBomb (True presente, ausente = controlado; ningún False explícito); sin duración de control ni tracking; xG ya incluye técnica/posición; un torneo; asociación, no causalidad.",
      "method":"Primer toque vs controlado dentro de bandas de xG, por técnica y body_part; jugadores 8+ tiros, selecciones 20+."},
      "by_group":by_group,"by_band":by_band,"by_technique":by_technique,
      "by_body":by_body,"players":players,"teams":teams}
    dest=REPO/"docs/data/wc2022_first_time.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("shots",total,tech_raw,ft_raw);print(by_group);print(by_band)
    print(by_technique);print(by_body);print(players[:6]);print(teams[:4],teams[-4:]);print("->",dest)
if __name__=="__main__": main()
