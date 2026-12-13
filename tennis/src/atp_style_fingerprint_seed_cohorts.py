#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de SIEMBRA (seed) — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella por ranking al partido (205) y semillas/upsets
(133: resultado por siembra); huella 177/181/185/189/193/197/201 otros ejes.
Aquí perfil multivariado por seed del cuadro (1-4 / 5-8 / 9-16 / 17-32 /
sin siembra) en dura, brechas 1-4 vs sin siembra y contraste por superficie.
Límites: la siembra es del cuadro, no del jugador (un mismo jugador cambia
de cohorte entre torneos; en cuadros chicos hay menos sembrados y el resto
es sin siembra por diseño); selección de rivales/rondas; agregado por
partido, sin punto a punto ni revés; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_seed_cohorts.py
Salida: docs/data/atp_style_seed_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("1-4","Sembrados 1–4",1,4),("5-8","Sembrados 5–8",5,8),
         ("9-16","Sembrados 9–16",9,16),("17-32","Sembrados 17–32",17,32),
         ("sin","Sin siembra",None,None)]
def cohort(seed):
    if seed is None: return "sin"
    for key,_,lo,hi in COHORTS[:-1]:
        if lo<=seed<=hi: return key
    return "17-32"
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
    excluded=Counter(); matches=0; seed_values=Counter()
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float))
    player_seed=defaultdict(list); surf=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    seed=fnum(r["winner_seed"] if srv=="w" else r["loser_seed"])
                    if seed is not None and (seed<1 or seed>64): seed=None
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,cohort(seed),seed,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                if r["surface"]=="Hard": matches+=1
                for name,coh,seed,a in sides:
                    if r["surface"]=="Hard":
                        seed_values[coh]+=1
                        if seed is not None: player_seed[name].append(seed)
                    for k,v in a.items():
                        surf[(r["surface"],"1-4" if coh=="1-4" else "sin" if coh=="sin" else "otros")][k]+=v
                        if r["surface"]=="Hard":
                            acc[name][k]+=v; league[coh][k]+=v
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            seeds=player_seed.get(name,[])
            profiles[name]={**p,"name":name,
              "seeded_matches":len(seeds),
              "seeded_share":round(len(seeds)/p["matches"],4) if p["matches"] else None,
              "seed_median":statistics.median(seeds) if seeds else None}
    league_rows=[{"group":label,"cohort":key,"label":label,
                  "player_matches":seed_values[key],**profile(league[key])}
                 for key,label,_,_ in COHORTS]
    top,rest=league_rows[0],league_rows[-1]
    gaps=[{"group":f"1–4 − sin siembra · {mlabel}","metric":mlabel,"key":key,
           "seed14":top[key],"unseeded":rest[key],
           "gap_pp":round(100*(top[key]-rest[key]),2)} for key,mlabel in METRICS]
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for h,label in (("1-4","Sembrados 1–4"),("sin","Sin siembra")):
            a=surf.get((surface,h))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {label}","surface":surface,
                                   "cohort":h,**profile(a)})
    surf_gaps=[]
    for surface in ("Hard","Clay","Grass"):
        rows={r["cohort"]:r for r in by_surface if r["surface"]==surface}
        if len(rows)==2:
            for key,mlabel in METRICS:
                surf_gaps.append({"group":f"{surface} · 1–4−sin · {mlabel}",
                  "surface":surface,"metric":mlabel,"key":key,
                  "gap_pp":round(100*(rows["1-4"][key]-rows["sin"][key]),2)})
    players=sorted(profiles.values(),key=lambda p:-p["return_won_pct"])
    seeded_players=[p for p in players if (p["seeded_share"] or 0)>=0.5][:12]
    unseeded_players=[p for p in players if (p["seeded_share"] or 0)<0.2][:12]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),
      "player_matches_by_cohort":dict(seed_values),
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por siembra del cuadro en dura (corte 2026-05-25), distinta de 205 (ranking al partido) y 133 (resultado por siembra). La siembra es del cuadro: cuadros chicos tienen menos sembrados; selección de rivales/rondas. Agregado por partido; asociación.",
      "method":"Perfil por cohorte de siembra en dura; brechas 1–4 vs sin siembra; contraste por superficie; jugadores calificados mín. 1,000 pts por cuota de partidos como sembrado."},
      "league":league_rows,"gaps":gaps,"by_surface":by_surface,
      "surface_gaps":surf_gaps,"players_seeded":seeded_players,
      "players_unseeded":unseeded_players}
    dest=REPO/"docs/data/atp_style_seed_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,dict(seed_values))
    print(league_rows); print(gaps)
    print(seeded_players[:3],unseeded_players[:3])
    print("->",dest)
if __name__=="__main__": main()
