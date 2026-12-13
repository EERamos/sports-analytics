#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de RONDA — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177/181/185/189/193/197/201/205/209/213 otros ejes
(superficie/era/edad/altura/mano/transición/ranking/siembra/entrada); retiros
por ronda y semillas/sorpresas por ronda midieron resultado, no huella.
Aquí perfil multivariado saque/resto por campo `round` (verificado):
R128/R64/R32/R16/QF/SF/F y RR (round robin) aparte, en dura.
Límites: selección brutal (a rondas finales llegan los mejores; R128 solo
existe en cuadros grandes/Slams, mezcla de nivel de torneo); RR es otro
formato (Finales/United Cup); agregado por partido, sin punto a punto ni
revés; asociación, no efecto de la ronda.
Uso: python3 tennis/src/atp_style_fingerprint_round_cohorts.py
Salida: docs/data/atp_style_round_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("R128","R128 (1ª de Slam)"),("R64","R64"),("R32","R32"),
         ("R16","R16 (octavos)"),("QF","Cuartos (QF)"),("SF","Semifinal (SF)"),
         ("F","Final (F)"),("RR","Round robin (RR)")]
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
    excluded=Counter(); matches=0; round_values=Counter()
    acc=defaultdict(lambda: defaultdict(float)); league=defaultdict(lambda: defaultdict(float))
    player_round=defaultdict(Counter); surf=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert "round" in reader.fieldnames
            for r in reader:
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                rnd=(r["round"] or "").strip()
                if rnd not in dict(COHORTS):
                    excluded[f"ronda_{rnd or 'blanco'}"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                phase="temprana" if rnd in ("R128","R64","R32") else "tardia" if rnd in ("QF","SF","F") else "media"
                if r["surface"]=="Hard": matches+=1; round_values[rnd]+=1
                for name,a in sides:
                    if r["surface"]=="Hard":
                        player_round[name][rnd]+=1
                    for k,v in a.items():
                        surf[(r["surface"],phase)][k]+=v
                        if r["surface"]=="Hard":
                            acc[name][k]+=v; league[rnd][k]+=v
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            rc=player_round[name]; tot=sum(rc.values())
            late=sum(rc[x] for x in ("QF","SF","F"))
            profiles[name]={**p,"name":name,"late_share":round(late/tot,4),
              "final_share":round(rc["F"]/tot,4)}
    league_rows=[{"group":label,"cohort":key,"label":label,
                  "matches_round":round_values[key],**profile(league[key])}
                 for key,label in COHORTS if league[key]["svpt"]>0]
    base=next(x for x in league_rows if x["cohort"]=="R32")
    gaps=[]
    for row in league_rows:
        if row["cohort"]=="R32": continue
        for key,mlabel in METRICS:
            gaps.append({"group":f"{row['label']} − R32 · {mlabel}",
              "cohort":row["cohort"],"metric":mlabel,"key":key,
              "cohort_value":row[key],"base_value":base[key],
              "gap_pp":round(100*(row[key]-base[key]),2)})
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for phase,label in (("temprana","Temprana (R128–R32)"),("media","Media (R16/RR)"),("tardia","Tardía (QF–F)")):
            a=surf.get((surface,phase))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {label}","surface":surface,
                                   "phase":phase,**profile(a)})
    surf_gaps=[]
    for surface in ("Hard","Clay","Grass"):
        rows={r["phase"]:r for r in by_surface if r["surface"]==surface}
        if "temprana" in rows and "tardia" in rows:
            for key,mlabel in METRICS:
                surf_gaps.append({"group":f"{surface} · tardía−temprana · {mlabel}",
                  "surface":surface,"metric":mlabel,"key":key,
                  "gap_pp":round(100*(rows["tardia"][key]-rows["temprana"][key]),2)})
    players=sorted(profiles.values(),key=lambda p:-p["return_won_pct"])
    late_players=[p for p in players if p["late_share"]>=0.25][:12]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),
      "matches_by_round":dict(round_values),
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por ronda en dura (campo round verificado; corte 2026-05-25), distinta de retiros/sorpresas por ronda (resultado) y de 209/213 (siembra/entrada). Selección: a la final llegan los mejores y R128 solo existe en cuadros grandes; RR aparte. Agregado por partido; asociación.",
      "method":"Perfil por ronda (R128–F + RR) en dura; brechas contra R32; contraste temprana/tardía por superficie; jugadores calificados mín. 1,000 pts por cuota tardía."},
      "league":league_rows,"gaps":gaps,"by_surface":by_surface,
      "surface_gaps":surf_gaps,"players_late":late_players}
    dest=REPO/"docs/data/atp_style_round_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,dict(round_values))
    print(league_rows)
    print([g for g in gaps if g["key"] in ("hold_pct","ace_pct","return_won_pct")])
    print(by_surface); print(late_players[:3]); print("->",dest)
if __name__=="__main__": main()
