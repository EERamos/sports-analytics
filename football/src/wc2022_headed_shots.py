#!/usr/bin/env python3
"""
Cabezazos y xG según el centro que los alimenta — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: shot.body_part=Head (252); shot.key_pass_id enlaza al
pase clave (233/252). pass.height existe pero casi sin varianza en cabezazos
con pase clave: High Pass 228, Low Pass 5, Ground 0 — la altura NO separa.
Pivote declarado: origen del centro (centro juego abierto / córner / falta /
otro pase clave / sin pase clave), técnica inswinging/outswinging/straight
cuando el codificador la marca, longitud del pase clave y distancia del tiro.
Método: xG/tiro, goles, conversión-goles/xG, al arco (Goal/Saved/Saved to Post)
por origen/altura/técnica/longitud/distancia; comparación con pie; equipos y
jugadores (5+ cabezazos). xG es modelo StatsBomb.
Límites: un torneo, 252 cabezazos (subgrupos chicos); key_pass_id ausente no
significa sin centro (rebote/despeje); altura del pase es categoría gruesa.
Uso: python3 football/src/wc2022_headed_shots.py
Salida: docs/data/wc2022_headed.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
ON_TARGET={"Goal","Saved","Saved to Post"}
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    xg=sum(r["xg"] for r in sel); goals=sum(r["goal"] for r in sel)
    return {"n":n,"xg":round(xg,2),"xg_per_shot":round(xg/n,3),"goals":goals,
      "goal_rate":round(goals/n,4),"goals_minus_xg":round(goals-xg,2),
      "on_target_rate":round(statistics.mean(r["on_target"] for r in sel),4),
      "mean_dist":round(statistics.mean(r["dist"] for r in sel),1),
      "mean_pass_len":round(statistics.mean([r["pass_len"] for r in sel if r["pass_len"] is not None]),1) if any(r["pass_len"] is not None for r in sel) else None}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    shots=[]; team_matches=Counter()
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]]+=1
        team_matches[m["away_team"]["away_team_name"]]+=1
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        byid={e["id"]:e for e in ev}
        for e in ev:
            if e["type"]["name"]!="Shot": continue
            s=e["shot"]; bp=s["body_part"]["name"]
            x,y=e["location"]; dist=math.hypot(120-x,40-y)
            kp=byid.get(s.get("key_pass_id")); p=(kp or {}).get("pass") or {}
            ptype=((p.get("type") or {}).get("name"))
            if bp!="Head": origin=None
            elif kp is None: origin="Sin pase clave (rebote/despeje)"
            elif ptype=="Corner": origin="Córner"
            elif ptype=="Free Kick": origin="Falta (centro)"
            elif p.get("cross"): origin="Centro juego abierto"
            else: origin="Otro pase clave"
            height=((p.get("height") or {}).get("name")) if kp else None
            tech=((p.get("technique") or {}).get("name")) if kp else None
            shots.append({"head":bp=="Head","body":bp,"team":e["team"]["name"],
              "player":e["player"]["name"],"xg":s["statsbomb_xg"],
              "goal":1 if s["outcome"]["name"]=="Goal" else 0,
              "on_target":1 if s["outcome"]["name"] in ON_TARGET else 0,
              "dist":dist,"origin":origin,"height":height,"tech":tech,
              "pass_len":p.get("length") if kp else None,
              "first_time":bool(s.get("first_time")),"outcome":s["outcome"]["name"]})
    heads=[r for r in shots if r["head"]]; feet=[r for r in shots if r["body"] in ("Right Foot","Left Foot")]
    origins=[]
    for label in ("Centro juego abierto","Córner","Falta (centro)","Otro pase clave","Sin pase clave (rebote/despeje)"):
        sel=[r for r in heads if r["origin"]==label]
        if sel: origins.append({"group":label,**agg(sel)})
    heights=[]
    for label,sel in (("High Pass",[r for r in heads if r["height"]=="High Pass"]),
                      ("Low Pass",[r for r in heads if r["height"]=="Low Pass"]),
                      ("Sin pase clave",[r for r in heads if r["height"] is None])):
        if sel: heights.append({"group":label,**agg(sel)})
    techs=[]
    for label in ("Inswinging","Outswinging","Straight"):
        sel=[r for r in heads if r["tech"]==label]
        if sel: techs.append({"group":label,**agg(sel)})
    sel=[r for r in heads if r["tech"] is None and r["origin"]!="Sin pase clave (rebote/despeje)"]
    techs.append({"group":"Sin técnica marcada",**agg(sel)})
    lens=[]
    for label,lo,hi in (("Pase clave <15",0,15),("15–25",15,25),("25–35",25,35),("35+",35,999)):
        sel=[r for r in heads if r["pass_len"] is not None and lo<=r["pass_len"]<hi]
        if sel: lens.append({"group":label,**agg(sel)})
    dists=[]
    for label,lo,hi in (("Distancia <6",0,6),("6–11 (área chica)",6,11),("11–16.5 (área)",11,16.5),("16.5+",16.5,999)):
        sel=[r for r in heads if lo<=r["dist"]<hi]
        if sel: dists.append({"group":label,**agg(sel)})
    by_team=defaultdict(list); by_player=defaultdict(list)
    for r in heads: by_team[r["team"]].append(r); by_player[(r["player"],r["team"])].append(r)
    teams=[{"team":t,"matches":team_matches[t],"per_match":round(len(sel)/team_matches[t],2),**agg(sel)}
           for t,sel in by_team.items() if len(sel)>=5]
    teams.sort(key=lambda r:-r["xg_per_shot"])
    players=[{"player":p,"team":t,**agg(sel)} for (p,t),sel in by_player.items() if len(sel)>=4]
    players.sort(key=lambda r:-r["xg"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"shots":len(shots),"headed":len(heads),
      "headed_share":round(len(heads)/len(shots),4),
      "headed_with_key_pass":sum(1 for r in heads if r["origin"]!="Sin pase clave (rebote/despeje)"),
      "height_counts":dict(Counter(r["height"] for r in heads if r["height"])),
      "headed_agg":agg(heads),"foot_agg":agg(feet),
      "limit_label":"Pivote declarado: pass.height casi no varía en cabezazos con pase clave (High 228, Low 5, Ground 0), así que la altura no separa xG; se corta por origen del centro, técnica marcada y longitud. Un torneo, 252 cabezazos: subgrupos chicos. Sin pase clave no significa sin centro (rebote/despeje). xG de StatsBomb, periodo 5 excluido.",
      "method":"Tiros periodos 1-4; cabezazo=body_part Head; origen vía key_pass_id->pass.type/cross; técnica pass.technique; longitud pass.length; distancia euclídea al centro del arco (120,40); al arco=Goal/Saved/Saved to Post."},
      "origins":origins,"heights":heights,"techniques":techs,"pass_lengths":lens,
      "distances":dists,"teams":teams,"players":players[:25]}
    dest=REPO/"docs/data/wc2022_headed.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(shots),len(heads),agg(heads),agg(feet)); print(origins); print(heights); print(techs); print(lens); print(dists)
    print(teams[:5]); print(players[:8]); print("->",dest)
if __name__=="__main__": main()
