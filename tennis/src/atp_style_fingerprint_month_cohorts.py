#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de MES — 2016-2026, todas las superficies.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huellas 177-225 fueron superficie/split-half/era/edad/
altura/mano/transición/ranking/siembra/entrada/ronda/cuadro/indoor-proxy;
ninguna por calendario. Aquí el mes sale de tourney_date, la FECHA DE INICIO
DECLARADA del torneo (lunes de la semana, no la fecha del partido: la fuente
no trae fecha por partido), y se declara como tal en cada salida. Huella
multivariada saque/resto por mes con composición de superficie, más la
sensibilidad solo-dura para separar calendario de superficie.
Límites: el mes ES el calendario (enero dura, primavera tierra, junio-julio
hierba): composición de superficie/nivel/formato confunde y no se llama efecto
del mes; torneos que cruzan de mes quedan en su mes de inicio; 2026 parcial
(corte 2026-05-25) y diciembre casi vacío; agregado por partido, sin punto a
punto ni revés; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_month_cohorts.py
Salida: docs/data/atp_style_month_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
MONTHS=["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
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
    excluded=Counter(); matches=Counter(); surf_by_month=defaultdict(Counter)
    league=defaultdict(lambda: defaultdict(float))
    by_month=defaultdict(lambda: defaultdict(float))
    hard_month=defaultdict(lambda: defaultdict(float)); hard_matches=Counter()
    acc=defaultdict(lambda: defaultdict(float))  # (jugador, mitad calendario)
    fields=None; date_min="99999999"; date_max="00000000"
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if fields is None: fields=reader.fieldnames
            assert "tourney_date" in reader.fieldnames
            for r in reader:
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)!=8 or not td.isdigit() or not (1<=int(td[4:6])<=12):
                    excluded["sin_tourney_date_valida"]+=1; continue
                month=int(td[4:6]); date_min=min(date_min,td); date_max=max(date_max,td)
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
                matches[month]+=1; surf_by_month[month][r["surface"] or "sin_dato"]+=1
                half="ene_jun" if month<=6 else "jul_dic"
                for name,a in sides:
                    for k,val in a.items():
                        league["all"][k]+=val; by_month[month][k]+=val
                        acc[(name,half)][k]+=val
                        if r["surface"]=="Hard": hard_month[month][k]+=val
                if r["surface"]=="Hard": hard_matches[month]+=1
    league_row={"group":"Liga (todos los meses)","matches_real":sum(matches.values()),**profile(league["all"])}
    month_rows=[]
    for m in range(1,13):
        if not matches[m]: continue
        prof=profile(by_month[m]); total=matches[m]
        month_rows.append({"group":MONTHS[m-1],"month":m,"label":MONTHS[m-1],
          "surface_mix":{k:round(v/total,4) for k,v in surf_by_month[m].most_common()},
          "matches_real":total,"hard_share":round(surf_by_month[m].get("Hard",0)/total,4),
          "clay_share":round(surf_by_month[m].get("Clay",0)/total,4),
          "grass_share":round(surf_by_month[m].get("Grass",0)/total,4),**prof,
          "hold_gap_vs_league_pp":round(100*(prof["hold_pct"]-league_row["hold_pct"]),2)})
    hard_rows=[]
    for m in range(1,13):
        if hard_matches[m]<50: continue
        hard_rows.append({"group":f"{MONTHS[m-1]} · dura","month":m,"label":MONTHS[m-1],"matches_real":hard_matches[m],
                          **profile(hard_month[m])})
    qualified=[x for x in month_rows if x["matches"]>=500]
    corrs=[]
    for key,lab,ykey in (("hard_share","Cuota dura del mes vs hold","hold_pct"),
                         ("clay_share","Cuota tierra del mes vs hold","hold_pct"),
                         ("grass_share","Cuota hierba del mes vs ace%","ace_pct"),
                         ("ace_pct","Ace% del mes vs hold","hold_pct")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":lab,"key":f"{key}_vs_{ykey}","r":r,"months":n})
    players=[]
    for name in {n for n,_ in acc}:
        if (name,"ene_jun") not in acc or (name,"jul_dic") not in acc: continue
        p1,p2=profile(acc[(name,"ene_jun")]),profile(acc[(name,"jul_dic")])
        if min(p1["svpt"],p2["svpt"])>=3000:
            players.append({"group":name,"name":name,
              "svpt_ene_jun":p1["svpt"],"svpt_jul_dic":p2["svpt"],
              "hold_ene_jun":p1["hold_pct"],"hold_jul_dic":p2["hold_pct"],
              "hold_gap_pp":round(100*(p2["hold_pct"]-p1["hold_pct"]),2),
              "ace_ene_jun":p1["ace_pct"],"ace_jul_dic":p2["ace_pct"],
              "ace_gap_pp":round(100*(p2["ace_pct"]-p1["ace_pct"]),2)})
    players.sort(key=lambda p:-p["hold_gap_pp"])
    for key,lab in (("hold","Hold ene-jun vs jul-dic (jugadores)"),
                    ("ace","Ace% ene-jun vs jul-dic (jugadores)")):
        r,n=corr([(p[f"{key}_ene_jun"],p[f"{key}_jul_dic"]) for p in players])
        corrs.append({"group":lab,"key":key,"r":r,"players":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_total":sum(matches.values()),"matches_by_month":{MONTHS[m-1]:matches[m] for m in range(1,13)},
      "excluded":dict(excluded),"qualified_months":len(qualified),
      "qualified_players":len(players),"columns":len(fields),
      "tourney_date_min":date_min,"tourney_date_max":date_max,
      "month_definition":"Mes = mes de tourney_date, la fecha de inicio DECLARADA del torneo (no hay fecha por partido en la fuente); un torneo que cruza de mes queda en su mes de inicio.",
      "limit_label":"Huella por cohorte de mes de inicio declarado (tourney_date; corte 2026-05-25), distinta de las huellas por superficie/era/edad/altura/mano/ranking/siembra/entrada/ronda/cuadro/indoor. El mes es el calendario: superficie, nivel y formato confunden; no es efecto del mes. Diciembre casi vacío y 2026 parcial.",
      "method":"Perfil saque/resto por mes de inicio declarado (todas las superficies) con composición de superficie; sensibilidad solo-dura por mes (50+); correlaciones entre meses 500+; jugadores 3,000+ puntos de saque en cada mitad del calendario."},
      "league":league_row,"by_month":month_rows,"hard_by_month":hard_rows,
      "players":players,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_month_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(matches),excluded,"players",len(players),date_min,date_max)
    print(league_row); print(month_rows); print(hard_rows)
    print(players[:5]); print(players[-5:]); print(corrs); print("->",dest)
if __name__=="__main__": main()
