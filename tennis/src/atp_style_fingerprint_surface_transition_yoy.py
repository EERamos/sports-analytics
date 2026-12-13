#!/usr/bin/env python3
"""
Huella de estilo ATP: transición de superficie año a año — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177 superficie agrupada, 181 split-half, 185 era,
189/193/197 cohortes. Aquí perfiles jugador-año-superficie (mín. 400 pts de
saque y resto) y pares de años consecutivos del mismo jugador: persistencia
dentro de superficie, persistencia de la brecha dura-arcilla (y dura-hierba)
de un año al siguiente y cambio absoluto medio. ¿La huella de superficie es
del jugador o del año?
Límites: agregado por partido, sin punto a punto; supervivientes con muestra
en ambos años/superficies; 2026 parcial al corte; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_surface_transition_yoy.py
Salida: docs/data/atp_style_surface_transition.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º dentro"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("hold_pct","Hold")]
SURFACES=("Hard","Clay","Grass")
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def profile(a):
    svpt,ret=a["svpt"],a["ret_pts"]
    return {"matches":int(a["matches"]),"svpt":int(svpt),"ret_pts":int(ret),
      "ace_pct":a["ace"]/svpt if svpt else None,
      "df_pct":a["df"]/svpt if svpt else None,
      "first_in_pct":a["first_in"]/svpt if svpt else None,
      "serve_won_pct":(a["first_won"]+a["second_won"])/svpt if svpt else None,
      "return_won_pct":a["ret_won"]/ret if ret else None,
      "hold_pct":1-(a["bp_faced"]-a["bp_saved"])/a["svgms"] if a["svgms"] else None}
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def main():
    excluded=Counter(); acc=defaultdict(lambda: defaultdict(float)); matches=0
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["surface"] not in SURFACES:
                    excluded["superficie_otra"]+=1; continue
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"])
                    opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                for name,a in sides:
                    for k,v in a.items(): acc[(name,year,r["surface"])][k]+=v
    prof={}
    for (name,year,surf),a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=400:
            prof[(name,year,surf)]=p
    # Persistencia dentro de superficie año->año+1
    within=[]
    for surf in SURFACES:
        for key,label in METRICS:
            pairs=[(prof[(n,y,surf)][key],prof[(n,y+1,surf)][key])
                   for (n,y,s) in prof if s==surf and (n,y+1,surf) in prof]
            r,n=corr(pairs)
            if n:
                within.append({"group":f"{surf} · {label}","surface":surf,"metric":label,
                  "key":key,"r":r,"pairs":n,
                  "mean_abs_change_pp":round(100*statistics.mean(abs(b-a) for a,b in pairs),2),
                  "mean_change_pp":round(100*statistics.mean(b-a for a,b in pairs),2)})
    # Persistencia de la brecha entre superficies
    gap_rows=[]
    for surf_b in ("Clay","Grass"):
        for key,label in METRICS:
            pairs=[]
            names_years={(n,y) for (n,y,s) in prof}
            for n,y in names_years:
                if all((n,yy,ss) in prof for yy in (y,y+1) for ss in ("Hard",surf_b)):
                    pairs.append((prof[(n,y,"Hard")][key]-prof[(n,y,surf_b)][key],
                                  prof[(n,y+1,"Hard")][key]-prof[(n,y+1,surf_b)][key]))
            r,n=corr(pairs)
            if n:
                gap_rows.append({"group":f"Brecha Hard−{surf_b} · {label}",
                  "surface_b":surf_b,"metric":label,"key":key,"r":r,"pairs":n,
                  "gap_mean_pp":round(100*statistics.mean(a for a,b in pairs),2),
                  "mean_abs_gap_change_pp":round(100*statistics.mean(abs(b-a) for a,b in pairs),2)})
    # Ejemplos: mayor cambio de brecha ace Hard-Clay
    examples=[]
    for (n,y) in {(n,y) for (n,y,s) in prof}:
        if all((n,yy,ss) in prof for yy in (y,y+1) for ss in ("Hard","Clay")):
            g0=prof[(n,y,"Hard")]["ace_pct"]-prof[(n,y,"Clay")]["ace_pct"]
            g1=prof[(n,y+1,"Hard")]["ace_pct"]-prof[(n,y+1,"Clay")]["ace_pct"]
            examples.append({"name":n,"year":y,"next_year":y+1,
              "ace_gap_pp":round(100*g0,2),"ace_gap_next_pp":round(100*g1,2),
              "ace_gap_change_pp":round(100*(g1-g0),2),
              "hard_ace_pct":round(prof[(n,y,"Hard")]["ace_pct"],4),
              "clay_ace_pct":round(prof[(n,y,"Clay")]["ace_pct"],4)})
    examples.sort(key=lambda r:-abs(r["ace_gap_change_pp"]))
    league=[]
    for surf in SURFACES:
        sel=[p for (n,y,s),p in prof.items() if s==surf]
        if sel:
            league.append({"group":f"{surf} jugador-año calificado","surface":surf,
              "player_years":len(sel),
              **{k:round(statistics.mean(p[k] for p in sel if p[k] is not None),4) for k,_ in METRICS}})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"qualified_player_year_surfaces":len(prof),
      "limit_label":"Transición año a año de la huella por superficie (corte 2026-05-25), distinta de 177 (agrupada), 181 (split-half), 185 (era) y cohortes 189/193/197. Mín. 400 pts saque/resto por jugador-año-superficie; supervivientes en ambos años; 2026 parcial; agregado.",
      "method":"Perfiles jugador-año-superficie; correlación año t vs t+1 dentro de superficie y de la brecha Hard−Clay/Grass; cambio absoluto medio en pp."},
      "league":league,"within_surface":within,"gap_persistence":gap_rows,
      "examples":examples[:15]}
    dest=REPO/"docs/data/atp_style_surface_transition.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,excluded,"qualified",len(prof))
    print(league); print(within); print(gap_rows); print(examples[:5])
    print("->",dest)
if __name__=="__main__": main()
