#!/usr/bin/env python3
"""
Huella de estilo ATP: MANO PROPIA x ENTRADA DEL RIVAL — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: entrada propia x mano propia y entrada propia x mano del
rival ya existían, igual que 321/325 edad/altura propia x entrada del rival;
MANO PROPIA (zurdo/diestro, winner_hand/loser_hand) x entrada DEL rival
(directa/Q/WC/LL) no existía. Perspectiva jugador-partido. Contraste: brecha
contra rival directa en la misma mano, zurdo menos diestro por entrada rival
e interacción; sensibilidad solo entrada propia directa, superficie y mano
del rival. Partido sin mano de algún lado excluido y contado.
Límites: zurdos minoría; mezcla saque, ranking y composición; la entrada
rival ranking/supervivencia; no causal; 2026 parcial. Celdas <200 chicas.
Uso: python3 tennis/src/atp_style_fingerprint_hand_opponent_entry.py
Salida: docs/data/atp_style_hand_opponent_entry.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
LEVELS=[("zurdo","Zurdo"),("diestro","Diestro")]
def draw_pool(hand): return "zurdo" if hand=="L" else "diestro" if hand=="R" else None
MONTHS=[]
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
      "lefty_share":round(a["ht_sum"]/a["matches"],4) if a["matches"] else None,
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
            assert {"winner_entry","loser_entry","tourney_date","surface","winner_hand","loser_hand"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)!=8 or not td.isdigit() or not (1<=int(td[4:6])<=12):
                    excluded["sin_tourney_date"]+=1; continue
                ds=None; level=None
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
                    own_age=(r["winner_hand"] if srv=="w" else r["loser_hand"] or "").strip().upper()
                    opp_hand=(r["loser_hand"] if srv=="w" else r["winner_hand"] or "").strip().upper()
                    sides.append((own,coh,(own_age,opp_hand),{"matches":1,"ht_sum":1 if own_age=="L" else 0,
                      "ace":vals["ace"],"df":vals["df"],"svpt":vals["svpt"],
                      "first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                for own,coh,own_age,a in sides:
                    if coh is None:
                        excluded["sin_banda_rival"]+=1; continue
                    own_hand,opp_hand=own_age
                    if own_hand not in ("L","R") or opp_hand not in ("L","R"):
                        excluded["sin_mano"]+=1; continue
                    level=draw_pool(own_hand); ds=opp_hand; level_counts[level]+=1
                    cohort_counts[coh]+=1
                    for k,v in a.items():
                        cell[(level,coh)][k]+=v
                        by_level[level][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if own=="directa": dcell[(level,coh)][k]+=v
                        if surf in ("Hard","Clay","Grass"): surfcell[(surf,level,coh)][k]+=v
                        exactcell[(level,ds,coh)][k]+=v
    league_row={"group":"Liga (ambas manos)","matches":matches,**profile(league)}
    def build(acc,suffix=""):
        rows=[]; absent=[]
        for level,llab in LEVELS:
            for coh,clab in COHORTS:
                a=acc.get((level,coh))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{llab} · {clab}{suffix}","hand_cohort":level,"cohort":coh,"absent":True,"player_matches":0}); continue
                rows.append({"group":f"{llab} · {clab}{suffix}","hand_cohort":level,"hand_cohort_label":llab,
                             "cohort":coh,"cohort_label":clab,"small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c["hand_cohort"]:c for c in rows if c["cohort"]=="directa"}
        for c in rows:
            d=direct.get(c["hand_cohort"])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_rival_directa_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell); direct_cells,direct_absent=build(dcell," · entrada propia directa")
    surf_rows=[]
    for surf,slab in (("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")):
        for level,llab in LEVELS:
            for coh,clab in COHORTS:
                a=surfcell.get((surf,level,coh))
                if a and a["svpt"]>0:
                    surf_rows.append({"group":f"{slab} · {llab} · {clab.lower()}",
                      "surface":surf,"hand_cohort":level,"cohort":coh,
                      "small_cell":bool(a["matches"]<200),**profile(a)})
    level_rows=[{"group":llab,"hand_cohort":level,"hand_cohort_label":llab,**profile(by_level[level])} for level,llab in LEVELS if by_level[level]["svpt"]>0]
    cohort_rows=[{"group":clab,"cohort":coh,"cohort_label":clab,**profile(by_cohort[coh])} for coh,clab in COHORTS]
    C={(c["hand_cohort"],c["cohort"]):c for c in cells}
    contrasts=[]
    for coh,clab in COHORTS:
        row={"group":clab,"cohort":coh,
          "hold_gap_zurdo_pp":C[("zurdo",coh)]["hold_pct_gap_vs_rival_directa_pp"],
          "hold_gap_diestro_pp":C[("diestro",coh)]["hold_pct_gap_vs_rival_directa_pp"],
          "n_zurdo":C[("zurdo",coh)]["player_matches"],"n_diestro":C[("diestro",coh)]["player_matches"],
          "hold_zurdo_menos_diestro_pp":round(100*(C[("zurdo",coh)]["hold_pct"]-C[("diestro",coh)]["hold_pct"]),2),
          "ace_zurdo_menos_diestro_pp":round(100*(C[("zurdo",coh)]["ace_pct"]-C[("diestro",coh)]["ace_pct"]),2),
          "return_zurdo_menos_diestro_pp":round(100*(C[("zurdo",coh)]["return_won_pct"]-C[("diestro",coh)]["return_won_pct"]),2)}
        contrasts.append(row)
    base=contrasts[0]
    for row in contrasts[1:]:
        row["interaccion_zurdo_menos_directa_pp"]=round(row["hold_zurdo_menos_diestro_pp"]-base["hold_zurdo_menos_diestro_pp"],2)
        row["interaccion_gap_zurdo_menos_diestro_pp"]=round((row["hold_gap_zurdo_pp"]-row["hold_gap_diestro_pp"])-(base["hold_gap_zurdo_pp"]-base["hold_gap_diestro_pp"]),2)
    corrs=[]
    gaps=[c for c in cells if c["cohort"]!="directa"]
    for lab,pairs in (("Ace% vs hold (celdas mano×entrada rival)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas mano×entrada rival)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (rival no directa)",[(c["hold_pct_gap_vs_rival_directa_pp"],c["return_won_pct_gap_vs_rival_directa_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    exact_rows=[]
    for level,llab in LEVELS:
        for ds in ("L","R"):
            for coh,clab in COHORTS:
                a=exactcell.get((level,ds,coh))
                if a and a["svpt"]>0:
                    exact_rows.append({"group":f"{llab} vs rival {'zurdo' if ds=='L' else 'diestro'} · {clab.lower()}","hand_cohort":level,"opp_hand":ds,"cohort":coh,
                      "small_cell":bool(a["matches"]<200),**profile(a)})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"cohort_counts":dict(cohort_counts),
      "hand_cohort_counts":dict(level_counts),"exact_small_cells":sum(1 for c in exact_rows if c["small_cell"]),
      "absent_cells":absent,"direct_only_absent_cells":direct_absent,
      "tourney_date_max":date_max,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "surface_small_cells":sum(1 for c in surf_rows if c["small_cell"]),
      "limit_label":"Mano propia (zurdo/diestro) x entrada del rival, distinta de entrada propia x mano propia, entrada propia x mano del rival y 321/325 (edad/altura propia x entrada rival). Perspectiva jugador-partido; partido sin mano de algún lado excluido y contado. Zurdos minoría y composición: brecha contra rival directa en la misma mano, no efecto causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda mano propia x entrada del rival (2x4) con brecha contra rival directa en la misma mano, contraste zurdo menos diestro por entrada rival e interacción; sensibilidad solo entrada propia directa, superficie y mano del rival; celdas <200 marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"opp_hand_cells":exact_rows,"direct_only_cells":direct_cells,"surface_cells":surf_rows,
      "by_hand_cohort":level_rows,"by_cohort":cohort_rows,
      "gaps_vs_rival_directa":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_hand_opponent_entry.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(level_counts),dict(cohort_counts),"absent",absent,direct_absent)
    print(league_row); print(cells); print(exact_rows); print(direct_cells); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
