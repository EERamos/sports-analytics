#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x RANKING DEL RIVAL — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: 269 entrada x ranking PROPIO (Top32/33-100/101+),
273 entrada x siembra propia, 205 ranking marginal; aquí entrada propia
(directa/Q/WC/LL) x ranking DEL RIVAL al partido (winner_rank/loser_rank
del otro lado: 1-10/11-32/33-100/101+). Campo verificado: todas las
celdas pobladas; LL contra Top 10 es la chica (n~111 jugador-partidos
antes de excluir sin stats) y se marca. Sin ranking del rival se excluye
y se cuenta. Contraste: brecha contra directa contra el mismo rival,
interacción Top 10 menos 101+ y sensibilidad solo-dura.
Límites: el ranking del rival mezcla nivel del torneo, ronda y sorteo;
enfrentar a un Top 10 ya selecciona haber avanzado o cuadro duro; el
hold contra Top 10 cae para todos por construcción competitiva, no es
efecto de la entrada; 2026 parcial; agregado.
Uso: python3 tennis/src/atp_style_fingerprint_entry_opponent_rank.py
Salida: docs/data/atp_style_entry_opponent_rank.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
COHORTS=[("1_10","Rival Top 10",1,10),("11_32","Rival 11–32",11,32),
         ("33_100","Rival 33–100",33,100),("101p","Rival 101+",101,10**9)]
def cohort(rank):
    if rank is None or rank<1: return None
    for key,_,lo,hi in COHORTS:
        if lo<=rank<=hi: return key
    return "101p"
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
            assert {"winner_entry","winner_rank","loser_rank","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh_entry={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    opp_rank=fnum(r["loser_rank"] if srv=="w" else r["winner_rank"])
                    coh=cohort(opp_rank)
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
                    if coh is None:
                        excluded["sin_ranking_rival"]+=1; continue
                    cohort_counts[coh]+=1
                    for k,v in a.items():
                        cell[(coh_entry,coh)][k]+=v
                        by_entry[coh_entry][k]+=v; by_cohort[coh][k]+=v; league[k]+=v
                        if hard: hcell[(coh_entry,coh)][k]+=v
                        pool=(f"{coh_entry}_top10" if coh=="1_10" else
                              f"{coh_entry}_101p" if coh=="101p" else None)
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
        labels={"directa_top10":"Directa · rival Top 10","directa_101p":"Directa · rival 101+",
                "Q_top10":"Clasificado (Q) · rival Top 10","Q_101p":"Clasificado (Q) · rival 101+",
                "WC_top10":"Wild card (WC) · rival Top 10","WC_101p":"Wild card (WC) · rival 101+",
                "LL_top10":"Lucky loser (LL) · rival Top 10","LL_101p":"Lucky loser (LL) · rival 101+"}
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
          "hold_gap_top10_pp":gv(g,"1_10","hold_pct_gap_vs_direct_pp"),
          "hold_gap_11_32_pp":gv(g,"11_32","hold_pct_gap_vs_direct_pp"),
          "hold_gap_33_100_pp":gv(g,"33_100","hold_pct_gap_vs_direct_pp"),
          "hold_gap_101p_pp":gv(g,"101p","hold_pct_gap_vs_direct_pp"),
          "hold_interaction_top10_menos_101p_pp":round(g["1_10"]["hold_pct_gap_vs_direct_pp"]-g["101p"]["hold_pct_gap_vs_direct_pp"],2) if "1_10" in g and "101p" in g else None,
          "hold_gap_solo_dura_top10_pp":gv(h,"1_10","hold_pct_gap_vs_direct_pp"),
          "return_gap_top10_pp":gv(g,"1_10","return_won_pct_gap_vs_direct_pp"),
          "return_gap_101p_pp":gv(g,"101p","return_won_pct_gap_vs_direct_pp"),
          "ace_gap_top10_pp":gv(g,"1_10","ace_pct_gap_vs_direct_pp"),
          "n_top10":g["1_10"]["player_matches"] if "1_10" in g else 0,
          "n_101p":g["101p"]["player_matches"] if "101p" in g else 0})
    opponent_contrast={"group":"Rival Top 10 menos 101+ (pool por entrada)",
      "hold_directa_top10_menos_101p_pp":pgap(P,"directa_top10","directa_101p"),
      "hold_q_top10_menos_101p_pp":pgap(P,"Q_top10","Q_101p"),
      "hold_wc_top10_menos_101p_pp":pgap(P,"WC_top10","WC_101p"),
      "hold_ll_top10_menos_101p_pp":pgap(P,"LL_top10","LL_101p"),
      "return_directa_top10_menos_101p_pp":pgap(P,"directa_top10","directa_101p","return_won_pct"),
      "hold_solo_dura_directa_top10_menos_101p_pp":pgap(HP,"directa_top10","directa_101p")}
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas entrada×ranking rival)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas entrada×ranking rival)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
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
      "limit_label":"Entrada propia (directa/Q/WC/LL) x ranking del rival al partido (1-10/11-32/33-100/101+, rank del otro lado), distinta de 269 (ranking propio), 273 (siembra propia) y 205 (ranking marginal). Todas las celdas pobladas; LL contra Top 10 chica marcada; sin ranking del rival excluido y contado. Enfrentar Top 10 selecciona ronda/cuadro y el hold cae para todos: brecha contra directa contra el mismo rival, no efecto causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x cohorte de ranking del rival con brecha contra directa contra el mismo rival e interacción Top 10 menos 101+; pools Top 10/101+ por entrada; sensibilidad solo-dura; celdas <200 jugador-partidos marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,"pools":pool_list,"hard_only_pools":hard_pool_list,"opponent_contrast":opponent_contrast,
      "by_entry":entry_rows,"by_cohort":cohort_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_opponent_rank.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(cohort_counts),"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
