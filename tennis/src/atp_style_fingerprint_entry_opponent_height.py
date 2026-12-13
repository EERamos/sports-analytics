#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x ALTURA DEL RIVAL — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: 261 entrada x altura PROPIA (cohortes <180/180-185/
186-190/191-195/196+ cm), 277 ranking del rival, 281 edad del rival; aquí
entrada propia (directa/Q/WC/LL) x altura DEL RIVAL (winner_ht/loser_ht del
otro lado, mismas cohortes que 261). Campo verificado: winner_ht/loser_ht
presentes 2016-2026; sin altura del rival se excluye y se cuenta. Celdas
LL chicas se marcan (<200).
Contraste: brecha contra directa contra rival de la misma cohorte,
interacción alto (196+) menos bajo (<180), pools rival bajo (<186)/alto
(191+) y sensibilidad solo-dura.
Límites: la altura del rival mezcla saque del rival (hold propio no debería
depender de él salvo resto/composición), ranking y nivel; altura Sackmann
redondeada; enfrentar alto no es efecto de la entrada; 2026 parcial.
Uso: python3 tennis/src/atp_style_fingerprint_entry_opponent_height.py
Salida: docs/data/atp_style_entry_opponent_height.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
COHORTS=[("lt180","Rival <180 cm",0,180),("180_185","Rival 180–185 cm",180,186),
         ("186_190","Rival 186–190 cm",186,191),("191_195","Rival 191–195 cm",191,196),
         ("196p","Rival 196+ cm",196,999)]
def cohort(age):
    if age is None: return None
    for key,_,lo,hi in COHORTS:
        if lo<=age<hi: return key
    return None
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
      "opp_height_mean_cm":round(a["opp_height_sum"]/a["matches"],1) if a["matches"] else None,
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
            assert {"winner_entry","winner_ht","loser_ht","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh_entry={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    opp_age=fnum(r["loser_ht"] if srv=="w" else r["winner_ht"])
                    coh=cohort(opp_age)
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((coh_entry,coh,opp_age,{"matches":1,"opp_height_sum":opp_age or 0,
                      "ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                hard=(r["surface"] or "").strip()=="Hard"
                for coh_entry,coh,opp_age,a in sides:
                    if coh_entry is None:
                        excluded["entrada_otra"]+=1; continue
                    if coh is None:
                        excluded["sin_altura_rival"]+=1; continue
                    cohort_counts[coh]+=1
                    for k,v in a.items():
                        cell[(coh_entry,coh)][k]+=v
                        by_entry[coh_entry][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if hard: hcell[(coh_entry,coh)][k]+=v
                        pool=(f"{coh_entry}_bajo" if coh in ("lt180","180_185") else
                              f"{coh_entry}_alto" if coh in ("191_195","196p") else None)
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
        labels={}
        for coh,elab in ENTRIES:
            labels[f"{coh}_bajo"]=f"{elab} · rival bajo (<186 cm)"
            labels[f"{coh}_alto"]=f"{elab} · rival alto (191+ cm)"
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
        def gv(d,coh,key):
            return d[coh][key] if coh in d else None
        contrasts.append({"group":elab,"entry":coh_entry,
          "hold_gap_lt180_pp":gv(g,"lt180","hold_pct_gap_vs_direct_pp"),
          "hold_gap_180_185_pp":gv(g,"180_185","hold_pct_gap_vs_direct_pp"),
          "hold_gap_186_190_pp":gv(g,"186_190","hold_pct_gap_vs_direct_pp"),
          "hold_gap_191_195_pp":gv(g,"191_195","hold_pct_gap_vs_direct_pp"),
          "hold_gap_196p_pp":gv(g,"196p","hold_pct_gap_vs_direct_pp"),
          "hold_interaction_196p_menos_lt180_pp":round(g["196p"]["hold_pct_gap_vs_direct_pp"]-g["lt180"]["hold_pct_gap_vs_direct_pp"],2) if "196p" in g and "lt180" in g else None,
          "hold_gap_solo_dura_196p_pp":gv(h,"196p","hold_pct_gap_vs_direct_pp"),
          "return_gap_lt180_pp":gv(g,"lt180","return_won_pct_gap_vs_direct_pp"),
          "return_gap_196p_pp":gv(g,"196p","return_won_pct_gap_vs_direct_pp"),
          "ace_gap_196p_pp":gv(g,"196p","ace_pct_gap_vs_direct_pp"),
          "n_lt180":g["lt180"]["player_matches"] if "lt180" in g else 0,
          "n_196p":g["196p"]["player_matches"] if "196p" in g else 0})
    opponent_contrast={"group":"Rival alto (191+) menos bajo (<186 cm), pool por entrada",
      "hold_directa_alto_menos_bajo_pp":pgap(P,"directa_alto","directa_bajo"),
      "hold_q_alto_menos_bajo_pp":pgap(P,"Q_alto","Q_bajo"),
      "hold_wc_alto_menos_bajo_pp":pgap(P,"WC_alto","WC_bajo"),
      "hold_ll_alto_menos_bajo_pp":pgap(P,"LL_alto","LL_bajo"),
      "return_directa_alto_menos_bajo_pp":pgap(P,"directa_alto","directa_bajo","return_won_pct"),
      "hold_solo_dura_directa_alto_menos_bajo_pp":pgap(HP,"directa_alto","directa_bajo")}
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas entrada×altura rival)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas entrada×altura rival)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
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
      "limit_label":"Entrada propia (directa/Q/WC/LL) x altura del rival (<180/180-185/186-190/191-195/196+ cm, winner_ht/loser_ht del otro lado; mismas cohortes que 261 altura propia), distinta de 261 (altura propia), 277 (ranking del rival) y 281 (edad del rival). Celdas LL chicas marcadas; sin altura del rival excluido y contado. La altura del rival mezcla su saque/ranking/nivel y altura redondeada: brecha contra directa contra la misma cohorte, no efecto causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x cohorte de altura del rival con brecha contra directa contra la misma cohorte e interacción 196+ menos <180; pools bajo (<186)/alto (191+) por entrada; sensibilidad solo-dura; celdas <200 jugador-partidos marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,"pools":pool_list,"hard_only_pools":hard_pool_list,"opponent_contrast":opponent_contrast,
      "by_entry":entry_rows,"by_cohort":cohort_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_opponent_height.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(cohort_counts),"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
