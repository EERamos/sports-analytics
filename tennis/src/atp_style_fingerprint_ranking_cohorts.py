#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de RANKING — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177 superficie, 181 split-half, 185 era, 189 edad,
193 altura, 197 mano, 201 transición; ranking vs Elo fue predicción, no
huella. Aquí perfil multivariado por ranking del jugador AL PARTIDO
(winner_rank/loser_rank: Top 10 / 11-32 / 33-64 / 65-100 / 101+) en dura,
brechas Top10-101+, contraste por superficie (Top10 vs resto) y jugadores
calificados con su ranking mediano.
Límites: el ranking es resultado, no rasgo: selección y mezcla de rivales
(los Top 10 enfrentan rivales más duros y juegan más rondas); agregado por
partido, sin punto a punto ni revés; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_ranking_cohorts.py
Salida: docs/data/atp_style_ranking_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("top10","Top 10",1,10),("11-32","11–32",11,32),("33-64","33–64",33,64),
         ("65-100","65–100",65,100),("101+","101+",101,10**9)]
def cohort(rank):
    for key,_,lo,hi in COHORTS:
        if lo<=rank<=hi: return key
    return None
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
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
    excluded=Counter(); matches=0
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float)); player_ranks=defaultdict(list)
    surf=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    rank=fnum(r["winner_rank"] if srv=="w" else r["loser_rank"])
                    ht=fnum(r["winner_ht"] if srv=="w" else r["loser_ht"])
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if rank is None or rank<1:
                        excluded["sin_ranking"]+=1; ok=False; break
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,cohort(rank),rank,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                if r["surface"]=="Hard": matches+=1
                for name,coh,rank,a in sides:
                    if r["surface"]=="Hard": player_ranks[name].append(rank)
                    for k,v in a.items():
                        surf[(r["surface"],"top10" if coh=="top10" else "resto")][k]+=v
                        if r["surface"]=="Hard":
                            acc[name][k]+=v; league[coh][k]+=v
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            med=statistics.median(player_ranks[name])
            profiles[name]={**p,"name":name,"rank_median":med,"cohort":cohort(med)}
    qualified={key:sum(1 for p in profiles.values() if p["cohort"]==key) for key,_,_,_ in COHORTS}
    league_rows=[{"group":f"Cohorte {label}","cohort":key,"label":label,
                  "qualified_players":qualified[key],**profile(league[key])}
                 for key,label,_,_ in COHORTS]
    top,rest=league_rows[0],league_rows[-1]
    gaps=[{"group":f"Top 10 − 101+ · {mlabel}","metric":mlabel,"key":key,
           "top10":top[key],"rank101":rest[key],
           "gap_pp":round(100*(top[key]-rest[key]),2)} for key,mlabel in METRICS]
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for h,label in (("top10","Top 10"),("resto","Resto (11+)")):
            a=surf.get((surface,h))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {label}","surface":surface,
                                   "cohort":h,**profile(a)})
    surf_gaps=[]
    for surface in ("Hard","Clay","Grass"):
        rows={r["cohort"]:r for r in by_surface if r["surface"]==surface}
        if len(rows)==2:
            for key,mlabel in METRICS:
                surf_gaps.append({"group":f"{surface} · Top10−resto · {mlabel}",
                  "surface":surface,"metric":mlabel,"key":key,
                  "gap_pp":round(100*(rows["top10"][key]-rows["resto"][key]),2)})
    players=sorted(profiles.values(),key=lambda p:-p["return_won_pct"])
    top_players=[p for p in players if p["cohort"]=="top10"][:12]
    rest_players=[p for p in players if p["cohort"]!="top10"][:12]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),"qualified":qualified,
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por ranking al partido en dura (corte 2026-05-25), distinta de 177/181/185/189/193/197/201. El ranking es resultado: selección y mezcla de rivales (Top 10 enfrentan rivales más duros). Sin ranking excluidos y contados. Agregado por partido; asociación.",
      "method":"Perfil por cohorte de ranking al partido en dura; brechas Top10−101+; contraste Top10 vs resto por superficie; jugadores calificados mín. 1,000 pts con ranking mediano."},
      "league":league_rows,"gaps":gaps,"by_surface":by_surface,
      "surface_gaps":surf_gaps,"players_top10":top_players,"players_rest":rest_players}
    dest=REPO/"docs/data/atp_style_ranking_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,qualified)
    print(league_rows); print(gaps); print(top_players[:3],rest_players[:3])
    print("->",dest)
if __name__=="__main__": main()
