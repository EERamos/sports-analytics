#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de altura — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177 superficie, 181 split-half, 185 era, 189 edad;
altura-resto (121) y hold altura x superficie (161) fueron univariados. Aquí
perfil multivariado completo por cohorte de altura (winner_ht/loser_ht, cm):
<180/180-185/186-190/191-195/196+ en dura, brechas contra 186-190, correlación
individual altura-metrica (min. 1,000 pts) y contraste por superficie.
Límites: altura reportada/redondeada, faltantes excluidos y contados;
agregado por partido; asociación, no causalidad.
Uso: python3 tennis/src/atp_style_fingerprint_height_cohorts.py
Salida: docs/data/atp_style_height_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("<180",0,180),("180–185",180,186),("186–190",186,191),("191–195",191,196),("196+",196,999)]
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def cohort(ht):
    for label,lo,hi in COHORTS:
        if lo<=ht<hi: return label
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
    surf=defaultdict(lambda: defaultdict(float)); heights=defaultdict(list); player_ht=defaultdict(list)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    ht=fnum(r["winner_ht"] if srv=="w" else r["loser_ht"])
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if ht is None or ht<=0 or any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,cohort(ht),ht,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: excluded["sin_stats_o_altura"]+=1; continue
                if r["surface"]=="Hard": matches+=1
                for name,co,ht,a in sides:
                    player_ht[name].append(ht)
                    for k,v in a.items():
                        surf[(r["surface"],co)][k]+=v
                        if r["surface"]=="Hard":
                            acc[name][k]+=v; league[co][k]+=v
                    if r["surface"]=="Hard": heights[co].append(ht)
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            profiles[name]={**p,"name":name,"height_cm":round(statistics.median(player_ht[name]),1)}
    qualified={co:sum(1 for p in profiles.values() if cohort(p["height_cm"])==co) for co,_,_ in COHORTS}
    league_rows=[{"group":f"Cohorte {co} cm","cohort":co,
                  "height_mean":round(statistics.mean(heights[co]),1),
                  "qualified_players":qualified[co],**profile(league[co])}
                 for co,_,_ in COHORTS]
    base=league_rows[2]  # 186-190
    gaps=[]
    for row in league_rows:
        for key,mlabel in METRICS:
            gaps.append({"group":f"{row['cohort']} vs 186–190 · {mlabel}","cohort":row["cohort"],
              "metric":mlabel,"key":key,"value":row[key],
              "gap_pp":round(100*(row[key]-base[key]),2)})
    corrs=[]
    for key,mlabel in METRICS:
        r,n=corr([(p["height_cm"],p[key]) for p in profiles.values()])
        corrs.append({"group":f"Altura vs {mlabel}","metric":mlabel,"key":key,"r":r,"players":n})
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for co,_,_ in COHORTS:
            a=surf.get((surface,co))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {co} cm","surface":surface,"cohort":co,**profile(a)})
    players=sorted(profiles.values(),key=lambda p:-p["height_cm"])
    extremes=players[:12]+players[-12:]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),"qualified":qualified,
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por cohorte de altura en dura (corte 2026-05-25), distinta de 177/181/185/189 y de 121/161 (univariados). Altura reportada en cm, faltantes excluidos; correlación individual mín. 1,000 pts. Agregado por partido; asociación.",
      "method":"Perfil de liga por cohorte <180/180–185/186–190/191–195/196+ cm; brechas contra 186–190; correlación altura-métrica por jugador; contraste por superficie."},
      "league":league_rows,"gaps":gaps,"correlations":corrs,
      "by_surface":by_surface,"players":extremes}
    dest=REPO/"docs/data/atp_style_height_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,qualified)
    print(league_rows); print(corrs); print(extremes[:4],extremes[-4:])
    print("->",dest)
if __name__=="__main__": main()
