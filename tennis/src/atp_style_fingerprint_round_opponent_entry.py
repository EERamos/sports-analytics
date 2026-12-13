#!/usr/bin/env python3
"""
Huella de estilo ATP: RONDA x ENTRADA DEL RIVAL — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: campo round verificado (R128/R64/R32/R16/QF/SF/F/RR);
217 fue huella por ronda propia y 305 nivel x entrada del rival; aquí pool de
ronda (inicial R128-R64 / media R32-R16 / final QF-F / RR) x entrada DEL
RIVAL (directa/Q/WC/LL), perspectiva jugador-partido (ambos lados). Contraste:
brecha contra rival directa dentro del mismo pool, final menos inicial por
entrada rival e interacción; sensibilidad solo entrada propia directa y
ronda exacta. RR mezcla Finales/Davis: pool propio declarado; BR (4 partidos) excluido y contado. RR sin rival Q/WC/LL: ausentes declaradas.
Límites: la entrada rival mezcla ranking/supervivencia (un Q en QF ya ganó
partidos) y la ronda mezcla nivel/formato/campo; no causal; 2026 parcial.
Uso: python3 tennis/src/atp_style_fingerprint_round_opponent_entry.py
Salida: docs/data/atp_style_round_opponent_entry.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
LEVELS=[("inicial","Ronda inicial (R128–R64)"),("media","Ronda media (R32–R16)"),("final","Ronda final (QF–F)"),("RR","Round robin (RR)")]
ROUND_POOL={"R128":"inicial","R64":"inicial","R32":"media","R16":"media","QF":"final","SF":"final","F":"final","RR":"RR"}
EXACT=[("R128","R128"),("R64","R64"),("R32","R32"),("R16","R16"),("QF","QF"),("SF","SF"),("F","F"),("RR","RR")]
COHORTS=[("directa","Rival directa"),("Q","Rival clasificado (Q)"),("WC","Rival wild card (WC)"),("LL","Rival lucky loser (LL)")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(a):
    svpt,ret=a["svpt"],a["ret_pts"]
    return {"player_matches":int(a["matches"]),"svpt":int(svpt),"ret_pts":int(ret),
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
    excluded=Counter(); matches=0; date_max="00000000"
    cell=defaultdict(lambda: defaultdict(float)); dcell=defaultdict(lambda: defaultdict(float))
    surfcell=defaultdict(lambda: defaultdict(float)); exactcell=defaultdict(lambda: defaultdict(float))
    by_level=defaultdict(lambda: defaultdict(float)); by_cohort=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float); cohort_counts=Counter(); level_counts=Counter()
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","loser_entry","round","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                rnd=(r["round"] or "").strip()
                level=ROUND_POOL.get(rnd)
                if level is None:
                    excluded[f"ronda_{rnd or 'vacio'}"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                surf=(r["surface"] or "").strip()
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    own_entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    own={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(own_entry)
                    opp_entry=(r["loser_entry"] if srv=="w" else r["winner_entry"] or "").strip().upper()
                    coh={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(opp_entry)
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((own,coh,{"matches":1,
                      "ace":vals["ace"],"df":vals["df"],"svpt":vals["svpt"],
                      "first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1; level_counts[level]+=1
                for own,coh,a in sides:
                    if coh is None:
                        excluded["sin_banda_rival"]+=1; continue
                    cohort_counts[coh]+=1
                    for k,v in a.items():
                        cell[(level,coh)][k]+=v
                        by_level[level][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if own=="directa": dcell[(level,coh)][k]+=v
                        if surf in ("Hard","Clay","Grass"): surfcell[(surf,level,coh)][k]+=v
                        exactcell[(rnd,coh)][k]+=v
    league_row={"group":"Liga (todas las rondas)","matches":matches,**profile(league)}
    def build(acc,suffix=""):
        rows=[]; absent=[]
        for level,llab in LEVELS:
            for coh,clab in COHORTS:
                a=acc.get((level,coh))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{llab} · {clab}{suffix}","round_pool":level,"cohort":coh,"absent":True,"player_matches":0}); continue
                rows.append({"group":f"{llab} · {clab}{suffix}","round_pool":level,"round_pool_label":llab,
                             "cohort":coh,"cohort_label":clab,"small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c["round_pool"]:c for c in rows if c["cohort"]=="directa"}
        for c in rows:
            d=direct.get(c["round_pool"])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_rival_directa_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell); direct_cells,direct_absent=build(dcell," · entrada propia directa")
    surf_rows=[]
    for surf,slab in (("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")):
        for level,llab in LEVELS[:3]:
            for coh,clab in COHORTS:
                a=surfcell.get((surf,level,coh))
                if a and a["svpt"]>0:
                    surf_rows.append({"group":f"{slab} · {llab} · {clab.lower()}",
                      "surface":surf,"round_pool":level,"cohort":coh,
                      "small_cell":bool(a["matches"]<200),**profile(a)})
    level_rows=[{"group":llab,"round_pool":level,"round_pool_label":llab,**profile(by_level[level])} for level,llab in LEVELS if by_level[level]["svpt"]>0]
    cohort_rows=[{"group":clab,"cohort":coh,"cohort_label":clab,**profile(by_cohort[coh])} for coh,clab in COHORTS]
    C={(c["round_pool"],c["cohort"]):c for c in cells}
    contrasts=[]
    for coh,clab in COHORTS:
        row={"group":clab,"cohort":coh}
        for lv in ("inicial","media","final","RR"):
            c=C.get((lv,coh)); row[f"hold_gap_{lv}_pp"]=c["hold_pct_gap_vs_rival_directa_pp"] if c else None
            row[f"n_{lv}"]=c["player_matches"] if c else 0
        if all((lv,coh) in C for lv in ("inicial","media","final")):
            row["hold_final_menos_inicial_pp"]=round(100*(C[("final",coh)]["hold_pct"]-C[("inicial",coh)]["hold_pct"]),2)
            row["hold_media_menos_inicial_pp"]=round(100*(C[("media",coh)]["hold_pct"]-C[("inicial",coh)]["hold_pct"]),2)
            row["ace_final_menos_inicial_pp"]=round(100*(C[("final",coh)]["ace_pct"]-C[("inicial",coh)]["ace_pct"]),2)
            row["return_final_menos_inicial_pp"]=round(100*(C[("final",coh)]["return_won_pct"]-C[("inicial",coh)]["return_won_pct"]),2)
        contrasts.append(row)
    base=contrasts[0]
    for row in contrasts[1:]:
        if "hold_final_menos_inicial_pp" in row and "hold_final_menos_inicial_pp" in base:
            row["interaccion_final_menos_directa_pp"]=round(row["hold_final_menos_inicial_pp"]-base["hold_final_menos_inicial_pp"],2)
            row["interaccion_media_menos_directa_pp"]=round(row["hold_media_menos_inicial_pp"]-base["hold_media_menos_inicial_pp"],2)
    corrs=[]
    gaps=[c for c in cells if c["cohort"]!="directa"]
    for lab,pairs in (("Ace% vs hold (celdas ronda×entrada rival)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas ronda×entrada rival)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (rival no directa)",[(c["hold_pct_gap_vs_rival_directa_pp"],c["return_won_pct_gap_vs_rival_directa_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    exact_rows=[]
    for rnd,rlab in EXACT:
        for coh,clab in COHORTS:
            a=exactcell.get((rnd,coh))
            if a and a["svpt"]>0:
                exact_rows.append({"group":f"{rlab} · {clab.lower()}","round":rnd,"cohort":coh,
                  "small_cell":bool(a["matches"]<200),**profile(a)})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"cohort_counts":dict(cohort_counts),
      "round_pool_counts":dict(level_counts),"exact_small_cells":sum(1 for c in exact_rows if c["small_cell"]),
      "absent_cells":absent,"direct_only_absent_cells":direct_absent,
      "tourney_date_max":date_max,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "surface_small_cells":sum(1 for c in surf_rows if c["small_cell"]),
      "limit_label":"Pool de ronda (inicial R128-R64 / media R32-R16 / final QF-F / RR) x entrada del rival, distinta de 217 (huella por ronda) y 305 (nivel x entrada rival). RR sin rival Q/WC/LL: ausentes declaradas; BR excluido (4). Perspectiva jugador-partido. La entrada rival mezcla ranking/supervivencia (un Q en ronda final ya ganó partidos) y la ronda nivel/formato/campo: brecha contra rival directa en el mismo pool, no efecto causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda pool de ronda x entrada del rival (4x4) con brecha contra rival directa en el mismo pool, contraste final/media menos inicial por entrada rival e interacción; sensibilidad solo entrada propia directa, superficie×pool×entrada rival y ronda exacta; celdas <200 marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"exact_round_cells":exact_rows,"direct_only_cells":direct_cells,"surface_cells":surf_rows,
      "by_round_pool":level_rows,"by_cohort":cohort_rows,
      "gaps_vs_rival_directa":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_round_opponent_entry.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(level_counts),dict(cohort_counts),"absent",absent,direct_absent)
    print(league_row); print(cells); print(exact_rows); print(direct_cells); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
