#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de edad — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177 entre superficies, 181 split-half, 185 eras;
edad saque (113)/resto (117)/superficie (149) fueron picos univariados. Aquí
perfil multivariado completo por cohorte de edad al partido (<21/21-24/25-28/
29-32/33+) en dura: medias de liga ponderadas y cambio individual 21-24 ->
29-32 (mín. 1,000 pts saque/resto por cohorte; supervivientes declarados).
Límites: agregado por partido; edad winner_age/loser_age; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_age_cohorts.py
Salida: docs/data/atp_style_age_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("<21",0,21),("21–24",21,25),("25–28",25,29),("29–32",29,33),("33+",33,99)]
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def cohort(age):
    for label,lo,hi in COHORTS:
        if lo<=age<hi: return label
    return None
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
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def main():
    excluded=Counter(); matches=0
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float))
    ages=defaultdict(list)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                if r["surface"]!="Hard":
                    excluded["no_dura"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    age=fnum(r["winner_age"] if srv=="w" else r["loser_age"])
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if age is None or any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,cohort(age),age,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: excluded["sin_stats_o_edad"]+=1; continue
                matches+=1
                for name,co,age,a in sides:
                    ages[co].append(age)
                    for k,v in a.items():
                        acc[(name,co)][k]+=v; league[co][k]+=v
    profiles={}
    for (name,co),a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000: profiles[(name,co)]=p
    qualified={co:sum(1 for (_,c) in profiles if c==co) for co,_,_ in COHORTS}
    league_rows=[{"group":f"Cohorte {co}","cohort":co,
                  "age_mean":round(statistics.mean(ages[co]),1),
                  "qualified_players":qualified[co],**profile(league[co])}
                 for co,_,_ in COHORTS]
    gaps=[]
    base=league_rows[1]  # 21-24
    for row in league_rows:
        for key,mlabel in METRICS:
            gaps.append({"group":f"{row['cohort']} vs 21–24 · {mlabel}","cohort":row["cohort"],
              "metric":mlabel,"key":key,"value":row[key],
              "gap_pp":round(100*(row[key]-base[key]),2)})
    persistence=[]
    for (c1,_,_),(c2,_,_) in zip(COHORTS,COHORTS[1:]):
        names=[n for (n,c) in profiles if c==c1 and (n,c2) in profiles]
        for key,mlabel in METRICS:
            r,n=corr([(profiles[(nm,c1)][key],profiles[(nm,c2)][key]) for nm in names])
            persistence.append({"group":f"{c1} → {c2} · {mlabel}","cohort_from":c1,
              "cohort_to":c2,"metric":mlabel,"key":key,"r":r,"players":n})
    players=[]
    for (name,co),p in profiles.items():
        if co!="21–24" or (name,"29–32") not in profiles: continue
        q=profiles[(name,"29–32")]
        players.append({"name":name,"matches_young":p["matches"],"matches_old":q["matches"],
          "ace_young":p["ace_pct"],"ace_old":q["ace_pct"],
          "ace_gap_pp":round(100*(q["ace_pct"]-p["ace_pct"]),2),
          "return_young":p["return_won_pct"],"return_old":q["return_won_pct"],
          "return_gap_pp":round(100*(q["return_won_pct"]-p["return_won_pct"]),2),
          "hold_young":p["hold_pct"],"hold_old":q["hold_pct"],
          "hold_gap_pp":round(100*(q["hold_pct"]-p["hold_pct"]),2)})
    players.sort(key=lambda r:-abs(r["return_gap_pp"]))
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"qualified":qualified,
      "limit_label":"Huella multivariada por cohorte de edad en dura (corte 2026-05-25), distinta de 177/181/185 y de los picos univariados 113/117/149. Cohorte por edad al partido; cambio individual 21–24 → 29–32 con mín. 1,000 pts: supervivientes. Agregado por partido.",
      "method":"Perfil de liga por cohorte <21/21–24/25–28/29–32/33+; brechas contra 21–24; correlación entre cohortes adyacentes; cambio individual joven→veterano."},
      "league":league_rows,"gaps":gaps,"persistence":persistence,"players":players}
    dest=REPO/"docs/data/atp_style_age_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,excluded,qualified); print(league_rows)
    print([g for g in gaps if g["cohort"] in ("33+","25–28")]); print(players[:6])
    print("->",dest)
if __name__=="__main__": main()
