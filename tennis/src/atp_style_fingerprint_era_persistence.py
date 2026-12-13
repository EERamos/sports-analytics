#!/usr/bin/env python3
"""
Huella de estilo ATP por era: persistencia entre eras (distinta de 177/181).
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella (177) correlacionó entre superficies; split-half
(181) mitades alternas dentro de superficie (quita tendencia). Aquí la pregunta
es temporal larga: perfil en dura por jugador-era (2016-19 / 2020-22 / 2023-26,
2026 parcial al corte) y correlación era-a-era de ace/DF/1º dentro/1º ganado/
2º ganado/saque/resto/BP salvados/hold, más el desplazamiento medio de la liga
entre eras. Solo dura para no mezclar mezcla de superficies.
Límites: agregado por partido, sin punto a punto; cualificados en dos eras =
supervivientes (sesgo declarado); 2020 temporada COVID corta; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_era_persistence.py
Salida: docs/data/atp_style_era.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ERAS=[("2016–2019",2016,2019),("2020–2022",2020,2022),("2023–2026",2023,2026)]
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
def era_of(year):
    for label,lo,hi in ERAS:
        if lo<=year<=hi: return label
    return None
def main():
    excluded=Counter(); matches=0
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        era=era_of(year)
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                if r["surface"]!="Hard":
                    excluded["no_dura"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: excluded["sin_stats"]+=1; continue
                matches+=1
                for name,a in sides:
                    for k,v in a.items():
                        acc[(name,era)][k]+=v; league[era][k]+=v
    profiles={}
    for (name,era),a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000: profiles[(name,era)]=p
    qualified={era:sum(1 for (_,e) in profiles if e==era) for era,_,_ in ERAS}
    persistence=[]
    for (e1,_,_),(e2,_,_) in ((ERAS[0],ERAS[1]),(ERAS[1],ERAS[2]),(ERAS[0],ERAS[2])):
        names=[n for (n,e) in profiles if e==e1 and (n,e2) in profiles]
        for key,mlabel in METRICS:
            r,n=corr([(profiles[(nm,e1)][key],profiles[(nm,e2)][key]) for nm in names])
            persistence.append({"group":f"{e1} → {e2} · {mlabel}","era_from":e1,
              "era_to":e2,"metric":mlabel,"key":key,"r":r,"players":n})
    league_rows=[]
    for era,_,_ in ERAS:
        league_rows.append({"group":f"Liga dura {era}","era":era,**profile(league[era])})
    players=[]
    for (name,era),p in profiles.items():
        if era!=ERAS[0][0] or (name,ERAS[2][0]) not in profiles: continue
        q=profiles[(name,ERAS[2][0])]
        players.append({"name":name,"matches_early":p["matches"],"matches_late":q["matches"],
          "ace_early":p["ace_pct"],"ace_late":q["ace_pct"],
          "ace_gap_pp":round(100*(q["ace_pct"]-p["ace_pct"]),2),
          "return_early":p["return_won_pct"],"return_late":q["return_won_pct"],
          "return_gap_pp":round(100*(q["return_won_pct"]-p["return_won_pct"]),2),
          "hold_early":p["hold_pct"],"hold_late":q["hold_pct"]})
    players.sort(key=lambda r:-abs(r["ace_gap_pp"]))
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"qualified":qualified,
      "limit_label":"Persistencia entre eras en dura (2016–19/2020–22/2023–26; 2026 parcial, corte 2026-05-25), distinta de 177 (entre superficies) y 181 (split-half alterno). Mín. 1,000 pts saque y resto por jugador-era: cualificados en dos eras son supervivientes. 2020 COVID. Agregado por partido.",
      "method":"Perfil jugador-era en dura; correlación Pearson era-a-era por métrica; medias de liga por era; cambios individuales 2016–19 → 2023–26."},
      "persistence":persistence,"league":league_rows,"players":players}
    dest=REPO/"docs/data/atp_style_era.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,excluded,qualified)
    print(league_rows); print(persistence); print(players[:6])
    print("->",dest)
if __name__=="__main__": main()
