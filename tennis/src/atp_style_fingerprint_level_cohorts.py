#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de NIVEL de torneo — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: el trimestre de temporada pedido es agregación directa
del mes de inicio declarado de 229 (mismos partidos, bandas más gruesas):
duplicado, se rechaza. Pivote al eje no usado como cohorte de huella:
tourney_level verificado (G Grand Slam, M Masters 1000, A ATP 250/500,
D Davis Cup, F Finals, O Olympics; conteos en meta). Huella saque/resto
por nivel con composición de superficie/formato, sensibilidad solo-dura y
persistencia jugador G vs A.
Límites: nivel mezcla formato (Bo5 en G), superficie, cuadro y calidad del
campo (los mejores juegan G/M); D/F/O n chico y formatos propios; agregado
por partido, sin punto a punto ni revés; 2026 parcial corte 2026-05-25;
asociación, no efecto del nivel.
Uso: python3 tennis/src/atp_style_fingerprint_level_cohorts.py
Salida: docs/data/atp_style_level_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
LEVELS=[("G","Grand Slam (G)"),("M","Masters 1000 (M)"),("A","ATP 250/500 (A)"),("D","Davis Cup (D)"),("F","Finals (F)"),("O","Olympics (O)")]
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
    excluded=Counter(); matches=Counter(); surf_by_level=defaultdict(Counter)
    league=defaultdict(lambda: defaultdict(float))
    by_level=defaultdict(lambda: defaultdict(float))
    hard_level=defaultdict(lambda: defaultdict(float)); hard_matches=Counter()
    acc=defaultdict(lambda: defaultdict(float))  # (jugador, mitad calendario)
    fields=None; date_min="99999999"; date_max="00000000"
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if fields is None: fields=reader.fieldnames
            assert "tourney_level" in reader.fieldnames and "tourney_date" in reader.fieldnames
            for r in reader:
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_min=min(date_min,td); date_max=max(date_max,td)
                level=(r["tourney_level"] or "").strip()
                if level not in dict(LEVELS):
                    excluded[f"nivel_{level or 'vacio'}"]+=1; continue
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
                matches[level]+=1; surf_by_level[level][r["surface"] or "sin_dato"]+=1
                half="G" if level=="G" else "A" if level=="A" else None
                for name,a in sides:
                    for k,val in a.items():
                        league["all"][k]+=val; by_level[level][k]+=val
                        if half: acc[(name,half)][k]+=val
                        if r["surface"]=="Hard": hard_level[level][k]+=val
                if r["surface"]=="Hard": hard_matches[level]+=1
    league_row={"group":"Liga (todos los niveles)","matches_real":sum(matches.values()),**profile(league["all"])}
    level_rows=[]
    for code,label in LEVELS:
        if not matches[code]: continue
        prof=profile(by_level[code]); total=matches[code]
        level_rows.append({"group":label,"level":code,"label":label,
          "surface_mix":{k:round(v/total,4) for k,v in surf_by_level[code].most_common()},
          "matches_real":total,"hard_share":round(surf_by_level[code].get("Hard",0)/total,4),
          "clay_share":round(surf_by_level[code].get("Clay",0)/total,4),
          "grass_share":round(surf_by_level[code].get("Grass",0)/total,4),**prof,
          "hold_gap_vs_league_pp":round(100*(prof["hold_pct"]-league_row["hold_pct"]),2)})
    hard_rows=[]
    for code,label in LEVELS:
        if hard_matches[code]<50: continue
        hard_rows.append({"group":f"{label} · dura","level":code,"label":label,"matches_real":hard_matches[code],
                          **profile(hard_level[code])})
    qualified=[x for x in level_rows if x["matches"]>=500]
    corrs=[]
    for key,lab,ykey in (("hard_share","Cuota dura del nivel vs hold","hold_pct"),
                         ("clay_share","Cuota tierra del nivel vs hold","hold_pct"),
                         ("grass_share","Cuota hierba del nivel vs ace%","ace_pct"),
                         ("ace_pct","Ace% del nivel vs hold","hold_pct")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":lab,"key":f"{key}_vs_{ykey}","r":r,"levels":n})
    players=[]
    for name in {n for n,_ in acc}:
        if (name,"G") not in acc or (name,"A") not in acc: continue
        p1,p2=profile(acc[(name,"G")]),profile(acc[(name,"A")])
        if min(p1["svpt"],p2["svpt"])>=1500:
            players.append({"group":name,"name":name,
              "svpt_G":p1["svpt"],"svpt_A":p2["svpt"],
              "hold_G":p1["hold_pct"],"hold_A":p2["hold_pct"],
              "hold_gap_pp":round(100*(p2["hold_pct"]-p1["hold_pct"]),2),
              "ace_G":p1["ace_pct"],"ace_A":p2["ace_pct"],
              "ace_gap_pp":round(100*(p2["ace_pct"]-p1["ace_pct"]),2)})
    players.sort(key=lambda p:-p["hold_gap_pp"])
    for key,lab in (("hold","Hold G vs A (jugadores)"),
                    ("ace","Ace% G vs A (jugadores)")):
        r,n=corr([(p[f"{key}_G"],p[f"{key}_A"]) for p in players])
        corrs.append({"group":lab,"key":key,"r":r,"players":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_total":sum(matches.values()),"matches_by_level":{code:matches[code] for code,_ in LEVELS},
      "excluded":dict(excluded),"qualified_levels":len(qualified),
      "qualified_players":len(players),"columns":len(fields),
      "tourney_date_min":date_min,"tourney_date_max":date_max,
      "quarter_rejected":"El trimestre de temporada es agregación del mes de inicio declarado de 229: duplicado, rechazado; pivote a tourney_level.",
      "limit_label":"Huella por cohorte de nivel (tourney_level G/M/A/D/F/O; corte 2026-05-25), distinta de 229 (mes; el trimestre sería su agregación) y demás huellas. Nivel mezcla formato Bo5, superficie, cuadro y calidad del campo; D/F/O n chico.",
      "method":"Perfil saque/resto por nivel (todas las superficies) con composición; sensibilidad solo-dura por nivel (50+); correlaciones entre niveles 500+ (n chico); jugadores 1,500+ puntos de saque en G y en A."},
      "league":league_row,"by_level":level_rows,"hard_by_level":hard_rows,
      "players":players,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_level_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(matches),excluded,"players",len(players),date_min,date_max)
    print(league_row); print(level_rows); print(hard_rows)
    print(players[:5]); print(players[-5:]); print(corrs); print("->",dest)
if __name__=="__main__": main()
