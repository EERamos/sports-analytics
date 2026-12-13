#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x COHORTE DE SIEMBRA (seed) — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella por siembra marginal en dura (pieza 209:
1-4/5-8/9-16/17-32/sin) y entrada x ranking (269) + 237/241/245/249/253/
257/261/265. Aquí directa/Q/WC/LL x siembra propia del cuadro
(winner_seed/loser_seed). VERIFICACIÓN DE CAMPO: Q y LL nunca aparecen
sembrados y el WC sembrado es mínimo, así que la mayoría de celdas
sembradas no directas son AUSENTES por construcción del cuadro, no hueco
de datos: se declaran, no se imputan. Contraste honesto: brecha contra
directa SIN siembra (misma cohorte poblada), gradiente de siembra dentro
de directa, y pool WC sembrado (1-32) chico contra WC sin siembra y contra
directa sembrada; sensibilidad solo-dura.
Límites: la siembra es del cuadro, no del jugador (cambia entre torneos;
en cuadros chicos hay menos sembrados por diseño); mezcla nivel de torneo
y rivales; 2026 parcial; agregado.
Uso: python3 tennis/src/atp_style_fingerprint_entry_seed.py
Salida: docs/data/atp_style_entry_seed.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
COHORTS=[("1_4","Sembrados 1–4",1,4),("5_8","Sembrados 5–8",5,8),
         ("9_16","Sembrados 9–16",9,16),("17_32","Sembrados 17–32",17,32),
         ("sin","Sin siembra",None,None)]
def cohort(seed):
    if seed is None: return "sin"
    for key,_,lo,hi in COHORTS[:-1]:
        if lo<=seed<=hi: return key
    return "17_32"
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
    by_entry=defaultdict(lambda: defaultdict(float)); by_cohort=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float); cohort_counts=Counter()
    pools=defaultdict(lambda: defaultdict(float)); hpools=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","winner_seed","loser_seed","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh_entry={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    seed=fnum(r["winner_seed"] if srv=="w" else r["loser_seed"])
                    if seed is not None and (seed<1 or seed>64): seed=None
                    coh=cohort(seed)
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((coh_entry,coh,{"matches":1,
                      "ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                hard=(r["surface"] or "").strip()=="Hard"
                for coh_entry,coh,a in sides:
                    if coh_entry is None:
                        excluded["entrada_otra"]+=1; continue
                    cohort_counts[coh]+=1
                    for k,v in a.items():
                        cell[(coh_entry,coh)][k]+=v
                        by_entry[coh_entry][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if hard: hcell[(coh_entry,coh)][k]+=v
                        pool=("wc_sembrado" if coh_entry=="WC" and coh!="sin" else
                              "wc_sin" if coh_entry=="WC" else
                              "directa_sembrada" if coh_entry=="directa" and coh!="sin" else
                              "directa_sin" if coh_entry=="directa" else None)
                        if pool:
                            pools[pool][k]+=v
                            if hard: hpools[pool][k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    def build(acc,suffix=""):
        rows=[]; absent=[]
        for coh_entry,elab in ENTRIES:
            for coh,clab,lo,hi in COHORTS:
                a=acc.get((coh_entry,coh))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{elab} · {clab}{suffix}","entry":coh_entry,
                                   "cohort":coh,"absent":True,"player_matches":0})
                    continue
                rows.append({"group":f"{elab} · {clab}{suffix}","entry":coh_entry,"entry_label":elab,
                             "cohort":coh,"cohort_label":clab,
                             "small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c["cohort"]:c for c in rows if c["entry"]=="directa"}
        for c in rows:
            d=direct.get(c["cohort"])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell)
    hard_cells,hard_absent=build(hcell," · solo dura")
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    cohort_rows=[{"group":clab,"cohort":coh,"cohort_label":clab,**profile(by_cohort[coh])} for coh,clab,lo,hi in COHORTS]
    gaps=[c for c in cells if c["entry"]!="directa"]
    def pool_rows(acc,suffix=""):
        labels={"wc_sembrado":"WC sembrado (1–32, pool)","wc_sin":"WC sin siembra",
                "directa_sembrada":"Directa sembrada (1–32, pool)","directa_sin":"Directa sin siembra"}
        rows=[]
        for key,lab in labels.items():
            a=acc.get(key)
            if a and a["svpt"]>0:
                rows.append({"group":lab+suffix,"pool":key,
                             "small_cell":bool(a["matches"]<200),**profile(a)})
        return rows
    pool_list=pool_rows(pools); hard_pool_list=pool_rows(hpools," · solo dura")
    P={x["pool"]:x for x in pool_list}; HP={x["pool"]:x for x in hard_pool_list}
    def pgap(d,a,b,key="hold_pct"):
        return round(100*(d[a][key]-d[b][key]),2) if a in d and b in d else None
    contrasts=[]
    for coh_entry,elab in ENTRIES[1:]:
        g={c["cohort"]:c for c in gaps if c["entry"]==coh_entry}
        h={c["cohort"]:c for c in hard_cells if c["entry"]==coh_entry}
        contrasts.append({"group":elab,"entry":coh_entry,
          "hold_gap_sin_pp":g["sin"]["hold_pct_gap_vs_direct_pp"] if "sin" in g else None,
          "hold_gap_solo_dura_sin_pp":h["sin"]["hold_pct_gap_vs_direct_pp"] if "sin" in h else None,
          "return_gap_sin_pp":g["sin"]["return_won_pct_gap_vs_direct_pp"] if "sin" in g else None,
          "ace_gap_sin_pp":g["sin"]["ace_pct_gap_vs_direct_pp"] if "sin" in g else None,
          "n_sin":g["sin"]["player_matches"] if "sin" in g else 0,
          "n_sembrado":sum(c["player_matches"] for c in g.values() if c["cohort"]!="sin")})
    seeded_contrast={"group":"WC sembrado (pool chico)",
      "n_wc_sembrado":P["wc_sembrado"]["player_matches"] if "wc_sembrado" in P else 0,
      "hold_wc_sembrado_menos_wc_sin_pp":pgap(P,"wc_sembrado","wc_sin"),
      "hold_wc_sembrado_menos_directa_sembrada_pp":pgap(P,"wc_sembrado","directa_sembrada"),
      "hold_directa_sembrada_menos_sin_pp":pgap(P,"directa_sembrada","directa_sin"),
      "hold_solo_dura_wc_sembrado_menos_wc_sin_pp":pgap(HP,"wc_sembrado","wc_sin"),
      "ace_wc_sembrado_menos_wc_sin_pp":pgap(P,"wc_sembrado","wc_sin","ace_pct"),
      "return_wc_sembrado_menos_wc_sin_pp":pgap(P,"wc_sembrado","wc_sin","return_won_pct")}
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas entrada×siembra)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas entrada×siembra)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (no directa)",
                       [(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),
      "cohort_counts":dict(cohort_counts),
      "absent_cells":absent,"hard_only_absent_cells":hard_absent,
      "tourney_date_max":date_max,
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "limit_label":"Entrada (directa/Q/WC/LL) x cohorte de siembra del cuadro (1-4/5-8/9-16/17-32/sin, winner_seed/loser_seed), distinta de huella-siembra marginal en dura (209), entrada x ranking (269) y 237/241/245/249/253/257/261/265. Q y LL nunca aparecen sembrados y el WC sembrado es mínimo: celdas sembradas no directas ausentes por construcción del cuadro, declaradas sin imputar; contraste en sin-siembra + pool WC sembrado chico. La siembra es del cuadro, no del jugador. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x cohorte de siembra con brecha contra directa de la misma cohorte donde existe; pools WC sembrado/WC sin/directa sembrada/directa sin; sensibilidad solo-dura; celdas <200 jugador-partidos marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,"pools":pool_list,"hard_only_pools":hard_pool_list,"seeded_contrast":seeded_contrast,
      "by_entry":entry_rows,"by_cohort":cohort_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_seed.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(cohort_counts),"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
