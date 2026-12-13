#!/usr/bin/env python3
"""
Huella de estilo ATP: SUPERFICIE x ENTRADA DEL RIVAL — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: 237 entrada propia x superficie, 297 entrada propia x
entrada del rival, superficie marginal previa; aquí superficie del partido
(Hard/Clay/Grass; Carpet y sin superficie excluidos y contados) x entrada
DEL RIVAL (directa/Q/WC/LL), perspectiva jugador-partido (ambos lados).
Contraste: brecha contra rival directa dentro de la misma superficie,
arcilla menos dura dentro de la misma entrada rival e interacción;
sensibilidad solo entrada propia directa y mano propia.
Límites: la entrada rival mezcla ranking/ronda/supervivencia y la superficie
mezcla torneo/calendario; no es efecto causal; 2026 parcial.
Uso: python3 tennis/src/atp_style_fingerprint_surface_opponent_entry.py
Salida: docs/data/atp_style_surface_opponent_entry.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURFACES=[("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")]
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
    owncell=defaultdict(lambda: defaultdict(float))
    by_surface=defaultdict(lambda: defaultdict(float)); by_cohort=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float); cohort_counts=Counter(); surface_counts=Counter(); hand_counts=Counter()
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","loser_entry","winner_hand","loser_hand","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                surf=(r["surface"] or "").strip()
                if surf not in dict(SURFACES):
                    excluded[f"superficie_{surf or 'vacia'}"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    own_entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    own={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(own_entry)
                    opp_entry=(r["loser_entry"] if srv=="w" else r["winner_entry"] or "").strip().upper()
                    coh={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(opp_entry)
                    own_hand=(r["winner_hand"] if srv=="w" else r["loser_hand"] or "").strip().upper()
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((own,coh,own_hand,{"matches":1,
                      "ace":vals["ace"],"df":vals["df"],"svpt":vals["svpt"],
                      "first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1; surface_counts[surf]+=1
                for own,coh,own_hand,a in sides:
                    if coh is None:
                        excluded["sin_banda_rival"]+=1; continue
                    cohort_counts[coh]+=1; hand_counts[own_hand]+=1
                    for k,v in a.items():
                        cell[(surf,coh)][k]+=v
                        by_surface[surf][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if own=="directa": dcell[(surf,coh)][k]+=v
                        if own_hand in ("R","L"): owncell[(surf,own_hand,coh)][k]+=v
    league_row={"group":"Liga (dura/arcilla/hierba)","matches":matches,**profile(league)}
    def build(acc,suffix=""):
        rows=[]; absent=[]
        for surf,slab in SURFACES:
            for coh,clab in COHORTS:
                a=acc.get((surf,coh))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{slab} · {clab}{suffix}","surface":surf,"cohort":coh,"absent":True,"player_matches":0}); continue
                rows.append({"group":f"{slab} · {clab}{suffix}","surface":surf,"surface_label":slab,
                             "cohort":coh,"cohort_label":clab,"small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c["surface"]:c for c in rows if c["cohort"]=="directa"}
        for c in rows:
            d=direct.get(c["surface"])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_rival_directa_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell); direct_cells,direct_absent=build(dcell," · entrada propia directa")
    own_rows=[]
    for surf,slab in SURFACES:
        for own in ("R","L"):
            for coh,clab in COHORTS:
                a=owncell.get((surf,own,coh))
                if a and a["svpt"]>0:
                    own_rows.append({"group":f"{slab} {'zurdo' if own=='L' else 'diestro'} · {clab.lower()}",
                      "surface":surf,"own_hand":own,"cohort":coh,
                      "small_cell":bool(a["matches"]<200),**profile(a)})
    surface_rows=[{"group":slab,"surface":surf,"surface_label":slab,**profile(by_surface[surf])} for surf,slab in SURFACES]
    cohort_rows=[{"group":clab,"cohort":coh,"cohort_label":clab,**profile(by_cohort[coh])} for coh,clab in COHORTS]
    C={(c["surface"],c["cohort"]):c for c in cells}
    contrasts=[]
    for coh,clab in COHORTS:
        contrasts.append({"group":clab,"cohort":coh,
          "hold_arcilla_menos_dura_pp":round(100*(C[("Clay",coh)]["hold_pct"]-C[("Hard",coh)]["hold_pct"]),2),
          "hold_hierba_menos_dura_pp":round(100*(C[("Grass",coh)]["hold_pct"]-C[("Hard",coh)]["hold_pct"]),2),
          "ace_arcilla_menos_dura_pp":round(100*(C[("Clay",coh)]["ace_pct"]-C[("Hard",coh)]["ace_pct"]),2),
          "return_arcilla_menos_dura_pp":round(100*(C[("Clay",coh)]["return_won_pct"]-C[("Hard",coh)]["return_won_pct"]),2),
          "hold_gap_dura_pp":C[("Hard",coh)]["hold_pct_gap_vs_rival_directa_pp"],
          "hold_gap_arcilla_pp":C[("Clay",coh)]["hold_pct_gap_vs_rival_directa_pp"],
          "hold_gap_hierba_pp":C[("Grass",coh)]["hold_pct_gap_vs_rival_directa_pp"],
          "n_dura":C[("Hard",coh)]["player_matches"],"n_arcilla":C[("Clay",coh)]["player_matches"],
          "n_hierba":C[("Grass",coh)]["player_matches"]})
    base=contrasts[0]
    for row in contrasts[1:]:
        row["interaccion_arcilla_menos_directa_pp"]=round(row["hold_arcilla_menos_dura_pp"]-base["hold_arcilla_menos_dura_pp"],2)
        row["interaccion_hierba_menos_directa_pp"]=round(row["hold_hierba_menos_dura_pp"]-base["hold_hierba_menos_dura_pp"],2)
    corrs=[]
    gaps=[c for c in cells if c["cohort"]!="directa"]
    for lab,pairs in (("Ace% vs hold (celdas superficie×entrada rival)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas superficie×entrada rival)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (rival no directa)",[(c["hold_pct_gap_vs_rival_directa_pp"],c["return_won_pct_gap_vs_rival_directa_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"cohort_counts":dict(cohort_counts),
      "surface_counts":dict(surface_counts),"own_hand_counts":dict(hand_counts),
      "absent_cells":absent,"direct_only_absent_cells":direct_absent,
      "tourney_date_max":date_max,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "own_small_cells":sum(1 for c in own_rows if c["small_cell"]),
      "limit_label":"Superficie (dura/arcilla/hierba; Carpet y vacía excluidas y contadas) x entrada del rival, distinta de 237 (entrada propia x superficie) y 297 (entrada propia x entrada rival). Perspectiva jugador-partido, ambos lados. La entrada rival mezcla ranking/ronda/supervivencia y la superficie torneo/calendario: brecha contra rival directa en la misma superficie, no efecto causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda superficie x entrada del rival (3x4) con brecha contra rival directa en la misma superficie, contraste arcilla/hierba menos dura por entrada rival e interacción; sensibilidad solo entrada propia directa y mano propia; celdas <200 marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"direct_only_cells":direct_cells,"own_hand_cells":own_rows,
      "by_surface":surface_rows,"by_cohort":cohort_rows,
      "gaps_vs_rival_directa":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_surface_opponent_entry.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(surface_counts),dict(cohort_counts),"absent",absent,direct_absent)
    print(league_row); print(cells); print(direct_cells); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
