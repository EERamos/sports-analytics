#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de mano (zurdo/diestro) — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177 superficie, 181 split-half, 185 era, 189 edad,
193 altura; zurdo univariado: resto vs zurdo (165), hold zurdo x superficie
(169), zurdo vs zurdo (173). Aquí perfil multivariado completo por mano propia
(winner_hand/loser_hand R/L; U/vacío excluidos y contados) en dura, brechas
zurdo-diestro, contraste por superficie y jugadores calificados por mano.
Límites: mano reportada; agregado por partido (sin punto a punto ni revés);
asociación, no causalidad; los zurdos son minoría (n declarado).
Uso: python3 tennis/src/atp_style_fingerprint_handedness_cohorts.py
Salida: docs/data/atp_style_handedness_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
HANDS=[("L","Zurdos"),("R","Diestros")]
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
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float))
    surf=defaultdict(lambda: defaultdict(float)); player_hand={}; player_ht=defaultdict(list)
    heights=defaultdict(list)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    hand=r["winner_hand"] if srv=="w" else r["loser_hand"]
                    ht=fnum(r["winner_ht"] if srv=="w" else r["loser_ht"])
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if hand not in ("R","L"):
                        excluded["sin_mano_RL"]+=1; ok=False; break
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,hand,ht,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                if r["surface"]=="Hard": matches+=1
                for name,hand,ht,a in sides:
                    player_hand[name]=hand
                    if ht and ht>0: player_ht[name].append(ht)
                    for k,v in a.items():
                        surf[(r["surface"],hand)][k]+=v
                        if r["surface"]=="Hard":
                            acc[name][k]+=v; league[hand][k]+=v
                    if r["surface"]=="Hard" and ht and ht>0: heights[hand].append(ht)
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            profiles[name]={**p,"name":name,"hand":player_hand[name],
              "height_cm":round(statistics.median(player_ht[name]),1) if player_ht[name] else None}
    qualified={h:sum(1 for p in profiles.values() if p["hand"]==h) for h,_ in HANDS}
    league_rows=[{"group":f"Cohorte {label} ({h})","hand":h,"label":label,
                  "height_mean":round(statistics.mean(heights[h]),1) if heights[h] else None,
                  "qualified_players":qualified[h],**profile(league[h])}
                 for h,label in HANDS]
    left,right=league_rows[0],league_rows[1]
    gaps=[{"group":f"Zurdos − diestros · {mlabel}","metric":mlabel,"key":key,
           "left":left[key],"right":right[key],
           "gap_pp":round(100*(left[key]-right[key]),2)} for key,mlabel in METRICS]
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for h,label in HANDS:
            a=surf.get((surface,h))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {label}","surface":surface,
                                   "hand":h,**profile(a)})
    surf_gaps=[]
    for surface in ("Hard","Clay","Grass"):
        rows={r["hand"]:r for r in by_surface if r["surface"]==surface}
        if len(rows)==2:
            for key,mlabel in METRICS:
                surf_gaps.append({"group":f"{surface} · zurdos−diestros · {mlabel}",
                  "surface":surface,"metric":mlabel,"key":key,
                  "gap_pp":round(100*(rows["L"][key]-rows["R"][key]),2)})
    players=sorted(profiles.values(),key=lambda p:-p["serve_won_pct"])
    lefties=[p for p in players if p["hand"]=="L"][:12]
    righties=[p for p in players if p["hand"]=="R"][:12]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),"qualified":qualified,
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por mano propia en dura (corte 2026-05-25), distinta de 177/181/185/189/193 y de 165/169/173 (zurdo univariado/enfrentamiento). U/vacío excluidos; zurdos minoría con n declarado. Agregado por partido; asociación.",
      "method":"Perfil de liga zurdos vs diestros en dura; brechas L−R; contraste por superficie; jugadores calificados mín. 1,000 pts por mano."},
      "league":league_rows,"gaps":gaps,"by_surface":by_surface,
      "surface_gaps":surf_gaps,"players_left":lefties,"players_right":righties}
    dest=REPO/"docs/data/atp_style_handedness_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,qualified)
    print(league_rows); print(gaps); print(lefties[:3],righties[:3])
    print("->",dest)
if __name__=="__main__": main()
