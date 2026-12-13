#!/usr/bin/env python3
"""
Altura de la línea defensiva / línea de fuera de juego proxy — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: shot.freeze_frame existe en 1,431 tiros (1,430 sin penal en
periodos 1-4; compactez usó 1,424 al exigir 3+ defensores de campo); pass.freeze_frame NO existe (0 pases), así que
la línea en el momento del pase no es observable. Sí hay pass.outcome
"Pass Offside" (224) y eventos Offside (26), sin frame. Compactez (pieza 52)
ya midió x media/dispersión de defensores al tiro: esta mide la LÍNEA:
segundo rival más profundo (definición de fuera de juego), defensor de campo
más profundo, línea de atrás por posición (CB/FB/WB), su dispersión y el
fuera de juego provocado, todo condicionado a tiro concedido.
Método: tiros sin penal con freeze frame, periodos 1-4. Cancha 120x80,
ataque hacia x=120: line_x = segunda mayor x rival (incl. portero);
altura = 120-line_x (mayor = línea más adelantada). Back line = rivales con
posición CB/FB/WB en el frame. Cortes: bandas de altura, x del tiro, periodo,
equipo defensor (30+ tiros) y equipo atacante; fuera de juego por equipo.
Límites: proxy condicionado a tiro (la línea al pase que origina la jugada no
se ve; el tirador puede estar más allá de la línea al tirar sin ser fuera de
juego); frame recortado por cámara puede omitir al segundo más profundo;
un torneo, 3-7 partidos por equipo; asociación, no causalidad.
Uso: python3 football/src/wc2022_defensive_line_height.py
Salida: docs/data/wc2022_defensive_line_height.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
BACK={"Right Center Back","Left Center Back","Center Back","Right Back",
      "Left Back","Right Wing Back","Left Wing Back"}
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=fmean(xs),fmean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"line_x_mean":round(fmean(r["line_x"] for r in sel),1),
      "height_mean":round(fmean(r["height"] for r in sel),1),
      "height_median":round(statistics.median(r["height"] for r in sel),1),
      "back_mean_x":round(fmean(r["back_mean_x"] for r in sel),1),
      "back_spread_x":round(fmean(r["back_spread_x"] for r in sel),1),
      "back_width_y":round(fmean(r["back_width_y"] for r in sel),1),
      "gk_depth":round(fmean(r["gk_depth"] for r in sel),1),
      "shooter_x_mean":round(fmean(r["shooter_x"] for r in sel),1),
      "beyond_line_pct":round(fmean(r["beyond_line"] for r in sel),4),
      "xg_per_shot":round(fmean(r["xg"] for r in sel),4),
      "goal_pct":round(fmean(r["goal"] for r in sel),4),
      "blocked_pct":round(fmean(r["blocked"] for r in sel),4),
      "opp_in_frame":round(fmean(r["opp_n"] for r in sel),1)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; offsides=[]; team_matches=Counter(); pass_ff=0; shot_ff=0
    for m in matches:
        home=m["home_team"]["home_team_name"]; away=m["away_team"]["away_team_name"]
        team_matches[home]+=1; team_matches[away]+=1
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in ev:
            if e.get("period",5)>=5: continue
            team=e["team"]["name"]; opp=away if team==home else home
            if e["type"]["name"]=="Pass":
                if e.get("pass",{}).get("freeze_frame"): pass_ff+=1
                if e.get("pass",{}).get("outcome",{}).get("name")=="Pass Offside":
                    p=e["pass"]
                    offsides.append({"attacking":team,"defending":opp,
                      "start_x":e["location"][0],"end_x":p["end_location"][0],
                      "length":p["length"],
                      "through":1 if p.get("through_ball") else 0})
                continue
            if e["type"]["name"]!="Shot": continue
            ff=e.get("shot",{}).get("freeze_frame")
            if ff: shot_ff+=1
            if e["shot"]["type"]["name"]=="Penalty" or not ff: continue
            opps=[p for p in ff if not p["teammate"]]
            if len(opps)<2: continue
            xs=sorted((p["location"][0] for p in opps),reverse=True)
            line_x=xs[1]
            back=[p for p in opps if p["position"]["name"] in BACK]
            gk=[p for p in opps if p["position"]["name"]=="Goalkeeper"]
            sx=e["location"][0]
            rows.append({"defending":opp,"attacking":team,"period":e["period"],
              "line_x":line_x,"height":120-line_x,
              "back_mean_x":fmean(p["location"][0] for p in back) if back else line_x,
              "back_spread_x":(max(p["location"][0] for p in back)-
                               min(p["location"][0] for p in back)) if len(back)>1 else 0.0,
              "back_width_y":(max(p["location"][1] for p in back)-
                              min(p["location"][1] for p in back)) if len(back)>1 else 0.0,
              "gk_depth":120-gk[0]["location"][0] if gk else 0.0,
              "shooter_x":sx,"beyond_line":1 if sx>line_x else 0,
              "xg":e["shot"]["statsbomb_xg"],
              "goal":1 if e["shot"]["outcome"]["name"]=="Goal" else 0,
              "blocked":1 if e["shot"]["outcome"]["name"]=="Blocked" else 0,
              "opp_n":len(opps),"back_n":len(back)})
    by_height=[]
    for label,lo,hi in (("Hundida <10",0,10),("10–15",10,15),
                        ("Adelantada 15+",15,999)):
        sel=[r for r in rows if lo<=r["height"]<hi]
        if sel: by_height.append({"group":label,**agg(sel)})
    by_shot_x=[]
    for label,lo,hi in (("Tiro x<88",0,88),("Tiro 88–102",88,102),
                        ("Tiro 102+",102,999)):
        sel=[r for r in rows if lo<=r["shooter_x"]<hi]
        if sel: by_shot_x.append({"group":label,**agg(sel)})
    by_period=[{"group":f"Periodo {p}",**agg([r for r in rows if r["period"]==p])}
               for p in (1,2,3,4) if any(r["period"]==p for r in rows)]
    off_by_def=Counter(o["defending"] for o in offsides)
    off_by_att=Counter(o["attacking"] for o in offsides)
    def table(key,min_n):
        mp=defaultdict(list)
        for r in rows: mp[r[key]].append(r)
        out=[]
        for k,v in mp.items():
            if len(v)>=min_n:
                out.append({key:k,"matches":team_matches[k],
                  "offsides_won":off_by_def[k] if key=="defending" else off_by_att[k],
                  "offsides_per_match":round(
                    (off_by_def[k] if key=="defending" else off_by_att[k])/
                    team_matches[k],2),**agg(v)})
        return sorted(out,key=lambda r:-r["height_mean"])
    defending=table("defending",30); attacking=table("attacking",30)
    off_agg={"n":len(offsides),
      "end_x_mean":round(fmean(o["end_x"] for o in offsides),1),
      "length_mean":round(fmean(o["length"] for o in offsides),1),
      "through_pct":round(fmean(o["through"] for o in offsides),4)}
    correlations={"height_vs_xg":corr([(r["height"],r["xg"]) for r in rows]),
      "height_vs_shooter_x":corr([(r["height"],r["shooter_x"]) for r in rows]),
      "height_vs_goal":corr([(r["height"],r["goal"]) for r in rows]),
      "back_spread_vs_xg":corr([(r["back_spread_x"],r["xg"]) for r in rows])}
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"shots":len(rows),"shot_freeze_frames":shot_ff,
      "pass_freeze_frames":pass_ff,"offside_passes":len(offsides),
      "overall":agg(rows),"offside":off_agg,"correlations":correlations,
      "limit_label":"Proxy condicionado a tiro concedido: freeze frame solo en tiros (0 en pases), la línea al pase no se observa y estar más allá de la línea al tirar no es fuera de juego. Frame recortado por cámara puede omitir rivales. Compactez (pieza 52) midió x media de defensores; esto mide el segundo más profundo (línea de fuera de juego) y la línea de atrás por posición. Periodo 5 excluido.",
      "method":"Tiros sin penal con freeze frame, periodos 1-4: line_x = segunda mayor x rival, altura = 120-line_x, línea de atrás CB/FB/WB (media/dispersión/ancho), profundidad del portero, xG/gol/bloqueo; fuera de juego = pass.outcome Pass Offside por equipo."},
      "by_height":by_height,"by_shot_x":by_shot_x,"by_period":by_period,
      "defending_teams":defending,"attacking_teams":attacking}
    dest=REPO/"docs/data/wc2022_defensive_line_height.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(matches),len(rows),shot_ff,pass_ff,len(offsides),agg(rows))
    print(by_height); print(by_shot_x); print(by_period); print(off_agg,correlations)
    print(defending[:6]); print(defending[-4:]); print(attacking[:4])
    print("->",dest)
if __name__=="__main__": main()
