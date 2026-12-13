#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte INDOOR PROXY — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: bajo-techo (73) fue residuo vs Elo + saque agregado con
proxy por nombre; huella 177/181/185/189/193/197/201/205/209/213/217/221 otros
ejes. Aquí la huella multivariada saque/resto por cohorte indoor-proxy vs
outdoor-proxy, reutilizando EXACTAMENTE las listas declaradas de 73 (la fuente
NO trae venue: sin campo indoor/outdoor; lo no listado queda excluido, nunca se
llama exterior a lo desconocido). Solo dura, para no mezclar techo con superficie.
Límites: proxy por nombre de torneo (sede/techo pudieron cambiar 2016-2026;
Shanghai techo retráctil y Davis excluidos); indoor mezcla nivel/formato
(Finales/Masters/250 europeos de otoño) y selección de jugadores; agregado por
partido, sin punto a punto ni revés; asociación, no efecto del techo.
Uso: python3 tennis/src/atp_style_fingerprint_indoor_proxy_cohorts.py
Salida: docs/data/atp_style_indoor_proxy_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
# Listas declaradas de la pieza 73 (atp_indoor_proxy.py), sin cambios.
INDOOR={"Paris Masters","Rotterdam","Vienna","Basel","Montpellier","Marseille",
        "Metz","Antwerp","Stockholm","Sofia","Tour Finals","NextGen Finals",
        "Next Gen Finals"}
OUTDOOR={"Australian Open","Indian Wells Masters","Miami Masters",
         "Cincinnati Masters","Canada Masters","US Open","Us Open","Washington",
         "Winston-Salem","Dubai","Acapulco","Doha","Delray Beach","Tokyo",
         "Beijing","Auckland","Los Cabos","Atlanta","Brisbane","Chengdu",
         "Sydney","Pune","Hong Kong","Zhuhai","Hangzhou","San Diego",
         "Adelaide","Adelaide 1","Adelaide 2"}
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
def venue(r):
    if r["surface"]!="Hard": return None
    if r["tourney_name"] in INDOOR: return "indoor"
    if r["tourney_name"] in OUTDOOR: return "outdoor"
    return None
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(a):
    svpt,ret=a["svpt"],a["ret_pts"]
    return {"matches":int(a["matches"]),"svpt":int(svpt),"ret_pts":int(ret),
      "ace_pct":round(a["ace"]/svpt,4) if svpt else None,
      "df_pct":round(a["df"]/svpt,4) if svpt else None,
      "first_in_pct":round(a["first_in"]/svpt,4) if svpt else None,
      "first_won_pct":round(a["first_won"]/a["first_in"],4) if a["first_in"] else None,
      "second_won_pct":round(a["second_won"]/(svpt-a["first_in"]),4) if svpt>a["first_in"] else None,
      "serve_won_pct":round((a["first_won"]+a["second_won"])/svpt,4) if svpt else None,
      "return_won_pct":round(a["ret_won"]/ret,4) if ret else None,
      "bp_saved_pct":round(a["bp_saved"]/a["bp_faced"],4) if a["bp_faced"] else None,
      "hold_pct":round(1-(a["bp_faced"]-a["bp_saved"])/a["svgms"],4) if a["svgms"] else None}
def main():
    excluded=Counter(); matches=Counter(); tourneys=Counter()
    league=defaultdict(lambda: defaultdict(float))
    by_tourney=defaultdict(lambda: defaultdict(float)); tourney_matches=Counter()
    acc=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert "venue" not in reader.fieldnames and "indoor" not in reader.fieldnames
            for r in reader:
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                v=venue(r)
                if v is None:
                    excluded["no_listado_o_no_dura"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(x is None for x in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches[v]+=1; tourneys[(v,r["tourney_name"])]+=1
                tourney_matches[r["tourney_name"]]+=1
                for name,a in sides:
                    for k,val in a.items():
                        league[v][k]+=val; by_tourney[r["tourney_name"]][k]+=val
                        acc[(name,v)][k]+=val
    labels={"indoor":"Indoor proxy (lista declarada)","outdoor":"Outdoor proxy (lista declarada)"}
    league_rows=[{"group":labels[v],"cohort":v,"label":labels[v],**profile(league[v])}
                 for v in ("indoor","outdoor")]
    ind,outd=league_rows
    gaps=[{"group":f"Indoor − outdoor · {lab}","metric":lab,"key":key,
           "indoor_value":ind[key],"outdoor_value":outd[key],
           "gap_pp":round(100*(ind[key]-outd[key]),2)} for key,lab in METRICS]
    tourney_rows=[]
    for name,a in by_tourney.items():
        if tourney_matches[name]<50: continue
        v="indoor" if name in INDOOR else "outdoor"
        tourney_rows.append({"group":name,"tourney":name,"cohort":v,
          "matches_tourney":tourney_matches[name],**profile(a)})
    tourney_rows.sort(key=lambda r:-r["hold_pct"])
    players=[]
    names={n for n,_ in acc}
    for name in names:
        if (name,"indoor") not in acc or (name,"outdoor") not in acc: continue
        pi,po=profile(acc[(name,"indoor")]),profile(acc[(name,"outdoor")])
        if min(pi["svpt"],po["svpt"])>=1000:
            players.append({"group":name,"name":name,
              "svpt_indoor":pi["svpt"],"svpt_outdoor":po["svpt"],
              "hold_indoor":pi["hold_pct"],"hold_outdoor":po["hold_pct"],
              "hold_gap_pp":round(100*(pi["hold_pct"]-po["hold_pct"]),2),
              "ace_indoor":pi["ace_pct"],"ace_outdoor":po["ace_pct"],
              "ace_gap_pp":round(100*(pi["ace_pct"]-po["ace_pct"]),2),
              "return_indoor":pi["return_won_pct"],"return_outdoor":po["return_won_pct"],
              "return_gap_pp":round(100*(pi["return_won_pct"]-po["return_won_pct"]),2)})
    players.sort(key=lambda p:-p["hold_gap_pp"])
    corrs=[]
    for key,lab in (("hold","Hold indoor vs outdoor (jugadores)"),
                    ("ace","Ace% indoor vs outdoor (jugadores)"),
                    ("return","Resto indoor vs outdoor (jugadores)")):
        r,n=corr([(p[f"{key}_indoor"],p[f"{key}_outdoor"]) for p in players])
        corrs.append({"group":lab,"key":key,"r":r,"players":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_indoor":matches["indoor"],"matches_outdoor":matches["outdoor"],
      "excluded":dict(excluded),"qualified_players":len(players),
      "indoor_list":sorted(INDOOR),"outdoor_list":sorted(OUTDOOR),
      "matches_by_tourney":{f"{v}/{t}":n for (v,t),n in sorted(tourneys.items())},
      "limit_label":"Huella multivariada por cohorte indoor-proxy vs outdoor-proxy en dura (listas declaradas de la pieza 73; la fuente NO trae venue y lo no listado se excluye; corte 2026-05-25), distinta de 73 (residuo vs Elo) y de las demás huellas por cohorte. Proxy por nombre; indoor mezcla nivel/formato y selección; agregado por partido; asociación, no efecto del techo.",
      "method":"Perfil saque/resto por cohorte proxy; brechas indoor−outdoor; tabla por torneo listado (50+ partidos); jugadores con 1,000+ puntos de saque en cada cohorte y correlaciones indoor vs outdoor."},
      "league":league_rows,"gaps":gaps,"by_tourney":tourney_rows,
      "players":players,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_indoor_proxy_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(matches),excluded,"players",len(players))
    print(league_rows); print(gaps); print(tourney_rows[:5]); print(tourney_rows[-5:])
    print(players[:5]); print(players[-5:]); print(corrs); print("->",dest)
if __name__=="__main__": main()
