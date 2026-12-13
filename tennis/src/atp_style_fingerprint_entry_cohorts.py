#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de ENTRADA al cuadro — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: entrada al cuadro (65) midió RESULTADO (victorias vs
esperado Elo) por tipo de entrada; huella 177/181/185/189/193/197/201/205/209
otros ejes (superficie/era/edad/altura/mano/transición/ranking/siembra).
Aquí perfil multivariado saque/resto por winner_entry/loser_entry:
directa (en blanco) / Q / WC / LL / PR / otros (SE/Alt/NG/W) en dura.
Límites: la entrada es del torneo, no del jugador (el mismo jugador cambia
de cohorte); selección brutal (Q llega con partidos de previa, WC por
invitación, PR tras lesión); nivel de torneo mezclado; agregado por
partido, sin punto a punto ni revés; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_entry_cohorts.py
Salida: docs/data/atp_style_entry_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("directa","Entrada directa"),("Q","Clasificado (Q)"),
         ("WC","Wild card (WC)"),("LL","Lucky loser (LL)"),
         ("PR","Ranking protegido (PR)"),("otros","Otros (SE/Alt/NG/W)")]
def cohort(entry):
    e=(entry or "").strip().upper()
    return {"":"directa","Q":"Q","WC":"WC","LL":"LL","PR":"PR"}.get(e,"otros")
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
    excluded=Counter(); matches=0; entry_values=Counter(); raw_values=Counter()
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float))
    player_entry=defaultdict(Counter); surf=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=r["winner_entry"] if srv=="w" else r["loser_entry"]
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,cohort(entry),entry,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                if r["surface"]=="Hard": matches+=1
                for name,coh,entry,a in sides:
                    if r["surface"]=="Hard":
                        entry_values[coh]+=1; raw_values[entry or "(blanco)"]+=1
                        player_entry[name][coh]+=1
                    for k,v in a.items():
                        surf[(r["surface"],"directa" if coh=="directa" else "Q" if coh=="Q" else "WC" if coh=="WC" else "resto")][k]+=v
                        if r["surface"]=="Hard":
                            acc[name][k]+=v; league[coh][k]+=v
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            ec=player_entry[name]; tot=sum(ec.values())
            profiles[name]={**p,"name":name,
              "non_direct_share":round(1-ec["directa"]/tot,4),
              "q_share":round(ec["Q"]/tot,4),"wc_share":round(ec["WC"]/tot,4)}
    league_rows=[{"group":label,"cohort":key,"label":label,
                  "player_matches":entry_values[key],**profile(league[key])}
                 for key,label in COHORTS]
    direct=league_rows[0]
    gaps=[]
    for row in league_rows[1:]:
        for key,mlabel in METRICS:
            gaps.append({"group":f"{row['label']} − directa · {mlabel}",
              "cohort":row["cohort"],"metric":mlabel,"key":key,
              "cohort_value":row[key],"direct_value":direct[key],
              "gap_pp":round(100*(row[key]-direct[key]),2)})
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for h,label in (("directa","Entrada directa"),("Q","Clasificado (Q)"),
                        ("WC","Wild card (WC)")):
            a=surf.get((surface,h))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {label}","surface":surface,
                                   "cohort":h,**profile(a)})
    surf_gaps=[]
    for surface in ("Hard","Clay","Grass"):
        rows={r["cohort"]:r for r in by_surface if r["surface"]==surface}
        if "directa" in rows:
            for h in ("Q","WC"):
                if h in rows:
                    for key,mlabel in METRICS:
                        surf_gaps.append({"group":f"{surface} · {h}−directa · {mlabel}",
                          "surface":surface,"cohort":h,"metric":mlabel,"key":key,
                          "gap_pp":round(100*(rows[h][key]-rows["directa"][key]),2)})
    players=sorted(profiles.values(),key=lambda p:-p["return_won_pct"])
    q_players=[p for p in players if p["q_share"]>=0.2][:12]
    wc_players=[p for p in players if p["wc_share"]>=0.2][:12]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),
      "player_matches_by_cohort":dict(entry_values),
      "raw_entry_values":dict(raw_values),
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por tipo de entrada al cuadro en dura (corte 2026-05-25), distinta de 65 (resultado por entrada) y 209 (siembra). La entrada es del torneo: selección (previa/invitación/lesión) y nivel de torneo mezclados. Agregado por partido; asociación.",
      "method":"Perfil por cohorte de entrada (directa/Q/WC/LL/PR/otros) en dura; brechas contra directa; contraste por superficie; jugadores calificados mín. 1,000 pts por cuota Q/WC."},
      "league":league_rows,"gaps":gaps,"by_surface":by_surface,
      "surface_gaps":surf_gaps,"players_q":q_players,"players_wc":wc_players}
    dest=REPO/"docs/data/atp_style_entry_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,dict(entry_values),dict(raw_values))
    print(league_rows)
    print([g for g in gaps if g["key"] in ("hold_pct","ace_pct","return_won_pct")])
    print(q_players[:3],wc_players[:3])
    print("->",dest)
if __name__=="__main__": main()
