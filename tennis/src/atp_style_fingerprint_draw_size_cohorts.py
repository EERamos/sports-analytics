#!/usr/bin/env python3
"""
Huella de estilo ATP por cohorte de TAMAÑO DE CUADRO — dura 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella 177/181/185/189/193/197/201/205/209/213/217 otros
ejes (superficie/era/edad/altura/mano/transición/ranking/siembra/entrada/
ronda); el campo `draw_size` verificado en el espejo no se había usado como
cohorte. Aquí perfil multivariado saque/resto por tamaño de cuadro en dura:
cohortes ≤16 (Finales/Davis/especiales), 24-32, 48-64, 96-128, más tabla por
tamaño exacto y contraste por superficie (cohorte grande − chica).
Límites: el tamaño mezcla nivel de torneo (128 = Slam/Masters, 32 = ATP 250,
≤16 = Finales/Davis con élite) y formato; selección, no efecto del cuadro;
agregado por partido, sin punto a punto ni revés; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_draw_size_cohorts.py
Salida: docs/data/atp_style_draw_size_cohorts.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
COHORTS=[("le16","Cuadro ≤16 (Finales/Davis)"),("24_32","Cuadro 24–32"),
         ("48_64","Cuadro 48–64"),("96_128","Cuadro 96–128 (Slam/Masters)")]
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
def cohort(ds):
    if ds<=16: return "le16"
    if ds<=32: return "24_32"
    if ds<=64: return "48_64"
    return "96_128"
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
    excluded=Counter(); matches=0; draw_values=Counter(); levels=Counter()
    league=defaultdict(lambda: defaultdict(float)); exact=defaultdict(lambda: defaultdict(float))
    exact_matches=Counter(); surf=defaultdict(lambda: defaultdict(float))
    acc=defaultdict(lambda: defaultdict(float)); player_draw=defaultdict(Counter)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert "draw_size" in reader.fieldnames
            for r in reader:
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                ds=fnum(r["draw_size"])
                if ds is None or ds<=0:
                    excluded["sin_draw_size"]+=1; continue
                ds=int(ds); coh=cohort(ds)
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
                if r["surface"]=="Hard":
                    matches+=1; draw_values[ds]+=1; exact_matches[ds]+=1
                    levels[(ds,r["tourney_level"])]+=1
                for name,a in sides:
                    for k,v in a.items():
                        surf[(r["surface"],coh)][k]+=v
                        if r["surface"]=="Hard":
                            league[coh][k]+=v; exact[ds][k]+=v; acc[name][k]+=v
                    if r["surface"]=="Hard": player_draw[name][coh]+=1
    league_rows=[{"group":label,"cohort":key,"label":label,**profile(league[key])}
                 for key,label in COHORTS if league[key]["svpt"]>0]
    base=next(x for x in league_rows if x["cohort"]=="24_32")
    gaps=[]
    for row in league_rows:
        if row["cohort"]=="24_32": continue
        for key,mlabel in METRICS:
            gaps.append({"group":f"{row['label']} − 24–32 · {mlabel}",
              "cohort":row["cohort"],"metric":mlabel,"key":key,
              "cohort_value":row[key],"base_value":base[key],
              "gap_pp":round(100*(row[key]-base[key]),2)})
    exact_rows=[{"group":f"Cuadro {ds}","draw_size":ds,
                 "matches_draw":exact_matches[ds],**profile(exact[ds])}
                for ds in sorted(exact) if exact[ds]["svpt"]>0]
    by_surface=[]
    for surface in ("Hard","Clay","Grass"):
        for key,label in COHORTS:
            a=surf.get((surface,key))
            if a and a["svpt"]>0:
                by_surface.append({"group":f"{surface} · {label}","surface":surface,
                                   "cohort":key,**profile(a)})
    surf_gaps=[]
    for surface in ("Hard","Clay","Grass"):
        rows={r["cohort"]:r for r in by_surface if r["surface"]==surface}
        if "24_32" in rows and "96_128" in rows:
            for key,mlabel in METRICS:
                surf_gaps.append({"group":f"{surface} · 96–128 − 24–32 · {mlabel}",
                  "surface":surface,"metric":mlabel,"key":key,
                  "gap_pp":round(100*(rows["96_128"][key]-rows["24_32"][key]),2)})
    profiles={}
    for name,a in acc.items():
        p=profile(a)
        if min(p["svpt"],p["ret_pts"])>=1000:
            dc=player_draw[name]; tot=sum(dc.values())
            profiles[name]={**p,"name":name,
              "big_draw_share":round(dc["96_128"]/tot,4),
              "small_draw_share":round((dc["le16"]+dc["24_32"])/tot,4)}
    players=sorted(profiles.values(),key=lambda p:-p["big_draw_share"])
    big_players=players[:12]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP dura 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches_hard":matches,"excluded":dict(excluded),
      "matches_by_draw_size":{str(k):v for k,v in sorted(draw_values.items())},
      "draw_x_level":{f"{ds}/{lvl}":n for (ds,lvl),n in sorted(levels.items())},
      "qualified_players":len(profiles),
      "limit_label":"Huella multivariada por tamaño de cuadro en dura (campo draw_size verificado; corte 2026-05-25), distinta de 209/213/217 (siembra/entrada/ronda). El tamaño mezcla nivel de torneo y formato (≤16 = Finales/Davis élite; 128 = Slam/Masters); selección, no efecto del cuadro. Agregado por partido; asociación.",
      "method":"Perfil por cohorte de cuadro (≤16, 24–32, 48–64, 96–128) en dura; brechas contra 24–32; tabla por tamaño exacto; contraste 96–128 − 24–32 por superficie; jugadores por cuota en cuadro grande."},
      "league":league_rows,"gaps":gaps,"by_exact_draw":exact_rows,
      "by_surface":by_surface,"surface_gaps":surf_gaps,"players_big_draw":big_players}
    dest=REPO/"docs/data/atp_style_draw_size_cohorts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches_hard",matches,excluded,dict(sorted(draw_values.items())))
    print(league_rows); print(exact_rows)
    print([g for g in gaps if g["key"] in ("hold_pct","ace_pct","return_won_pct")])
    print(surf_gaps); print(big_players[:3]); print("->",dest)
if __name__=="__main__": main()
