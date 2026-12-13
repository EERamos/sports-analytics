#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x ENTRADA DEL RIVAL — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: 257 entrada propia marginal, 277 ranking, 281 edad, 285
altura, 289 mano y 293 siembra del rival; aquí entrada propia (directa/Q/WC/LL)
x entrada DEL RIVAL (winner_entry/loser_entry del otro lado). Matriz 4x4
simétrica en conteo de perspectivas: cada partido aporta dos jugador-partidos
(Q contra WC y WC contra Q son celdas espejo distintas). Celdas LL chicas
(<200) marcadas; LL contra LL puede ser ausente/chica y se declara.
Contraste: brecha contra directa contra la misma entrada rival, interacción
rival directa menos rival Q/WC, sensibilidad solo-dura y mano propia.
Límites: la entrada rival mezcla ranking/ronda/supervivencia (un Q en R2 ya
ganó); no es efecto de la entrada; 2026 parcial.
Uso: python3 tennis/src/atp_style_fingerprint_entry_opponent_entry.py
Salida: docs/data/atp_style_entry_opponent_entry.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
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
    cell=defaultdict(lambda: defaultdict(float)); hcell=defaultdict(lambda: defaultdict(float))
    owncell=defaultdict(lambda: defaultdict(float))
    by_entry=defaultdict(lambda: defaultdict(float)); by_cohort=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float); cohort_counts=Counter(); hand_counts=Counter()
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","loser_entry","winner_hand","loser_hand","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh_entry={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    opp_entry=(r["loser_entry"] if srv=="w" else r["winner_entry"] or "").strip().upper()
                    own_hand=(r["winner_hand"] if srv=="w" else r["loser_hand"] or "").strip().upper()
                    coh={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(opp_entry)
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((coh_entry,coh,own_hand,{"matches":1,
                      "ace":vals["ace"],"df":vals["df"],"svpt":vals["svpt"],
                      "first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                hard=(r["surface"] or "").strip()=="Hard"
                for coh_entry,coh,own_hand,a in sides:
                    if coh_entry is None:
                        excluded["entrada_otra"]+=1; continue
                    if coh is None:
                        excluded["sin_banda_rival"]+=1; continue
                    cohort_counts[coh]+=1; hand_counts[own_hand]+=1
                    for k,v in a.items():
                        cell[(coh_entry,coh)][k]+=v
                        by_entry[coh_entry][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if hard: hcell[(coh_entry,coh)][k]+=v
                        if own_hand in ("R","L"): owncell[(coh_entry,own_hand,coh)][k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    def build(acc,suffix=""):
        rows=[]; absent=[]
        for coh_entry,elab in ENTRIES:
            for coh,clab in COHORTS:
                a=acc.get((coh_entry,coh))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{elab} · {clab}{suffix}","entry":coh_entry,"cohort":coh,"absent":True,"player_matches":0}); continue
                rows.append({"group":f"{elab} · {clab}{suffix}","entry":coh_entry,"entry_label":elab,
                             "cohort":coh,"cohort_label":clab,"small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c["cohort"]:c for c in rows if c["entry"]=="directa"}
        for c in rows:
            d=direct.get(c["cohort"])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell); hard_cells,hard_absent=build(hcell," · solo dura")
    own_rows=[]
    for coh_entry,elab in ENTRIES:
        for own in ("R","L"):
            for coh,clab in COHORTS:
                a=owncell.get((coh_entry,own,coh))
                if a and a["svpt"]>0:
                    own_rows.append({"group":f"{elab} {'zurdo' if own=='L' else 'diestro'} · {clab.lower()}",
                      "entry":coh_entry,"own_hand":own,"cohort":coh,
                      "small_cell":bool(a["matches"]<200),**profile(a)})
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    cohort_rows=[{"group":clab,"cohort":coh,"cohort_label":clab,**profile(by_cohort[coh])} for coh,clab in COHORTS]
    gaps=[c for c in cells if c["entry"]!="directa"]
    contrasts=[]
    for coh_entry,elab in ENTRIES[1:]:
        g={c["cohort"]:c for c in gaps if c["entry"]==coh_entry}
        h={c["cohort"]:c for c in hard_cells if c["entry"]==coh_entry}
        def gv(d,k,f):
            return d[k][f] if k in d else None
        contrasts.append({"group":elab,"entry":coh_entry,
          "hold_gap_vs_rival_directa_pp":gv(g,"directa","hold_pct_gap_vs_direct_pp"),
          "hold_gap_vs_rival_q_pp":gv(g,"Q","hold_pct_gap_vs_direct_pp"),
          "hold_gap_vs_rival_wc_pp":gv(g,"WC","hold_pct_gap_vs_direct_pp"),
          "hold_gap_vs_rival_ll_pp":gv(g,"LL","hold_pct_gap_vs_direct_pp"),
          "hold_interaction_directa_menos_q_pp":round(g["directa"]["hold_pct_gap_vs_direct_pp"]-g["Q"]["hold_pct_gap_vs_direct_pp"],2) if "directa" in g and "Q" in g else None,
          "hold_interaction_directa_menos_wc_pp":round(g["directa"]["hold_pct_gap_vs_direct_pp"]-g["WC"]["hold_pct_gap_vs_direct_pp"],2) if "directa" in g and "WC" in g else None,
          "return_gap_vs_rival_directa_pp":gv(g,"directa","return_won_pct_gap_vs_direct_pp"),
          "return_gap_vs_rival_q_pp":gv(g,"Q","return_won_pct_gap_vs_direct_pp"),
          "hold_gap_solo_dura_directa_pp":gv(h,"directa","hold_pct_gap_vs_direct_pp"),
          "hold_gap_solo_dura_q_pp":gv(h,"Q","hold_pct_gap_vs_direct_pp"),
          "n_directa":g["directa"]["player_matches"] if "directa" in g else 0,
          "n_q":g["Q"]["player_matches"] if "Q" in g else 0})
    opponent_contrast={"group":"Rival directa menos rival Q, por entrada (nivel, no brecha)",
      **{f"hold_{e}_directa_menos_q_pp":round(100*({c["cohort"]:c for c in cells if c["entry"]==e}["directa"]["hold_pct"]-{c["cohort"]:c for c in cells if c["entry"]==e}["Q"]["hold_pct"]),2) for e,_ in ENTRIES},
      **{f"return_{e}_directa_menos_q_pp":round(100*({c["cohort"]:c for c in cells if c["entry"]==e}["directa"]["return_won_pct"]-{c["cohort"]:c for c in cells if c["entry"]==e}["Q"]["return_won_pct"]),2) for e,_ in ENTRIES}}
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas entrada×entrada rival)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas entrada×entrada rival)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (no directa)",[(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"cohort_counts":dict(cohort_counts),
      "own_hand_counts":dict(hand_counts),"absent_cells":absent,"hard_only_absent_cells":hard_absent,
      "tourney_date_max":date_max,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "own_small_cells":sum(1 for c in own_rows if c["small_cell"]),
      "limit_label":"Entrada propia (directa/Q/WC/LL) x entrada del rival (winner_entry/loser_entry del otro lado), distinta de 257 (entrada marginal), 277 (ranking), 281 (edad), 285 (altura), 289 (mano) y 293 (siembra del rival). Matriz de perspectivas: cada partido aporta dos jugador-partidos espejo. Celdas LL chicas marcadas. La entrada rival mezcla ranking/ronda/supervivencia: brecha contra directa contra la misma entrada rival, no efecto causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x entrada del rival (4x4) con brecha contra directa contra la misma entrada rival e interacción rival directa menos rival Q/WC; sensibilidad solo-dura y cruce mano propia; celdas <200 jugador-partidos marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,"own_hand_cells":own_rows,
      "opponent_contrast":opponent_contrast,"by_entry":entry_rows,"by_cohort":cohort_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_opponent_entry.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(cohort_counts),dict(hand_counts),"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(own_rows); print(contrasts); print(opponent_contrast); print(corrs); print("->",dest)
if __name__=="__main__": main()
