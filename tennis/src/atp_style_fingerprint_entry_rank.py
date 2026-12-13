#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x COHORTE DE RANKING — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella por ranking marginal en dura (pieza 205:
Top10/11-32/33-64/65-100/101+); 237/241/245/249/253/257/261/265 entrada x
superficie/nivel/ronda/cuadro/temporada/edad/altura/mano. Aquí directa/Q/WC/LL
x cohorte de ranking propio AL PARTIDO (winner_rank/loser_rank: Top 32 /
33-100 / 101+), brecha contra directa DE LA MISMA COHORTE, todas las
superficies + sensibilidad solo-dura. Partido excluido si falta el ranking
de algún lado (conteo declarado).
Límites: el ranking es resultado, no rasgo; Q/WC/LL en Top 32 son raros por
construcción (celdas chicas/ausentes declaradas) y la cohorte mezcla nivel
de torneo y rivales; 2026 parcial; agregado.
Uso: python3 tennis/src/atp_style_fingerprint_entry_rank.py
Salida: docs/data/atp_style_entry_rank.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
COHORTS=[("top32","Top 32",1,32),("33_100","33–100",33,100),("101p","101+",101,10**9)]
def cohort(rank):
    for key,_,lo,hi in COHORTS:
        if lo<=rank<=hi: return key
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
                    rank=fnum(r["winner_rank"] if srv=="w" else r["loser_rank"])
                    coh=cohort(rank) if rank is not None and rank>=1 else None
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if coh is None:
                        excluded["sin_ranking"]+=1; ok=False; break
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
    contrasts=[]
    for coh_entry,elab in ENTRIES[1:]:
        g={c["cohort"]:c for c in gaps if c["entry"]==coh_entry}
        h={c["cohort"]:c for c in hard_cells if c["entry"]==coh_entry}
        def gap(d,k): return d[k]["hold_pct_gap_vs_direct_pp"] if k in d else None
        contrasts.append({"group":elab,"entry":coh_entry,
          "hold_gap_top32_pp":gap(g,"top32"),"hold_gap_33_100_pp":gap(g,"33_100"),
          "hold_gap_101p_pp":gap(g,"101p"),
          "hold_interaction_101p_menos_top32_pp":round(gap(g,"101p")-gap(g,"top32"),2) if gap(g,"101p") is not None and gap(g,"top32") is not None else None,
          "hold_gap_solo_dura_top32_pp":gap(h,"top32"),
          "hold_gap_solo_dura_101p_pp":gap(h,"101p"),
          "return_gap_top32_pp":g["top32"]["return_won_pct_gap_vs_direct_pp"] if "top32" in g else None,
          "return_gap_101p_pp":g["101p"]["return_won_pct_gap_vs_direct_pp"] if "101p" in g else None,
          "ace_gap_top32_pp":g["top32"]["ace_pct_gap_vs_direct_pp"] if "top32" in g else None,
          "ace_gap_101p_pp":g["101p"]["ace_pct_gap_vs_direct_pp"] if "101p" in g else None,
          "n_top32":g["top32"]["player_matches"] if "top32" in g else 0,
          "n_33_100":g["33_100"]["player_matches"] if "33_100" in g else 0,
          "n_101p":g["101p"]["player_matches"] if "101p" in g else 0})
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas entrada×ranking)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas entrada×ranking)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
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
      "limit_label":"Interacción entrada (directa/Q/WC/LL) x cohorte de ranking propio al partido (Top 32/33-100/101+, winner_rank/loser_rank), distinta de huella-ranking marginal en dura y 237/241/245/249/253/257/261/265 (entrada x superficie/nivel/ronda/cuadro/temporada/edad/altura/mano). El ranking es resultado, no rasgo; Q/WC/LL Top 32 raros por construcción: brecha contra directa de la misma cohorte, no efecto causal; celdas chicas/ausentes declaradas. Partido sin ranking de algún lado excluido y contado. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x cohorte de ranking con brecha contra directa de la misma cohorte e interacción 101+ menos Top 32; sensibilidad solo-dura; celdas <200 jugador-partidos marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,
      "by_entry":entry_rows,"by_cohort":cohort_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_rank.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(cohort_counts),"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
