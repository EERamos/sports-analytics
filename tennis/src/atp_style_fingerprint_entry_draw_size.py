#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x TAMAÑO DE CUADRO — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: draw_size verificado (valores 2-128); 221 huella por
cuadro solo en dura (marginal), 237/241/245 entrada x superficie/nivel/ronda.
Aquí directa/Q/WC/LL x cohorte de cuadro (<=16, 24-32, 48-64, 96-128, las
bandas de 221) en todas las superficies, brecha contra directa EN EL MISMO
cuadro e interacción cuadro grande menos chico, más detalle por tamaño exacto.
Celdas ausentes (p. ej. Q/WC/LL en cuadros <=16 de Finales/Davis) se declaran
ausentes, no cero.
Límites: entrada y cuadro son selección (128 = Slam/Masters, 32 = 250,
<=16 = élite); mezcla nivel/superficie/formato; agregado por partido;
sin venue/indoor/altitud ni velocidad; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_entry_draw_size.py
Salida: docs/data/atp_style_entry_draw_size.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
DRAWS=[("le16","Cuadro ≤16 (Finales/Davis)"),("24_32","Cuadro 24–32"),
       ("48_64","Cuadro 48–64"),("96_128","Cuadro 96–128 (Slam/Masters)")]
def cohort(ds):
    return "le16" if ds<=16 else "24_32" if ds<=32 else "48_64" if ds<=64 else "96_128"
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
    excluded=Counter(); draw_values=Counter(); matches=0; date_max="00000000"
    cell=defaultdict(lambda: defaultdict(float)); ecell=defaultdict(lambda: defaultdict(float))
    by_entry=defaultdict(lambda: defaultdict(float)); by_draw=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","draw_size"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                ds=fnum(r["draw_size"])
                if ds is None or ds<=0:
                    excluded["sin_draw_size"]+=1; continue
                coh_draw=cohort(ds)
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((coh,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1; draw_values[int(ds)]+=1
                for coh,a in sides:
                    if coh is None:
                        excluded["entrada_otra"]+=1; continue
                    for k,v in a.items():
                        cell[(coh,coh_draw)][k]+=v; ecell[(coh,int(ds))][k]+=v
                        by_entry[coh][k]+=v; by_draw[coh_draw][k]+=v; league[k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    cells=[]; absent=[]
    for coh,elab in ENTRIES:
        for dc,dlab in DRAWS:
            a=cell.get((coh,dc))
            if not a or a["svpt"]<=0:
                absent.append({"group":f"{elab} · {dlab}","entry":coh,"draw_cohort":dc,
                               "absent":True,"player_matches":0})
                continue
            cells.append({"group":f"{elab} · {dlab}","entry":coh,"entry_label":elab,
                          "draw_cohort":dc,"draw_label":dlab,
                          "small_cell":bool(a["matches"]<200),**profile(a)})
    direct={c["draw_cohort"]:c for c in cells if c["entry"]=="directa"}
    for c in cells:
        d=direct[c["draw_cohort"]]
        for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
            c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2)
    exact_cells=[]
    for coh,elab in ENTRIES:
        for ds in sorted(draw_values):
            a=ecell.get((coh,ds))
            if a and a["svpt"]>0:
                exact_cells.append({"group":f"{elab} · cuadro {ds}","entry":coh,
                                    "entry_label":elab,"draw_size":ds,
                                    "draw_cohort":cohort(ds),
                                    "small_cell":bool(a["matches"]<200),**profile(a)})
    edirect={c["draw_size"]:c for c in exact_cells if c["entry"]=="directa"}
    for c in exact_cells:
        d=edirect.get(c["draw_size"])
        for key in ("hold_pct","ace_pct","return_won_pct"):
            c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2) if d else None
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    draw_rows=[{"group":dlab,"draw_cohort":dc,"draw_label":dlab,**profile(by_draw[dc])} for dc,dlab in DRAWS]
    gaps=[c for c in cells if c["entry"]!="directa"]
    contrasts=[]
    for coh,elab in ENTRIES[1:]:
        g={c["draw_cohort"]:c for c in gaps if c["entry"]==coh}
        if "24_32" in g and "96_128" in g:
            contrasts.append({"group":elab,"entry":coh,
              "hold_gap_24_32_pp":g["24_32"]["hold_pct_gap_vs_direct_pp"],
              "hold_gap_48_64_pp":g["48_64"]["hold_pct_gap_vs_direct_pp"] if "48_64" in g else None,
              "hold_gap_96_128_pp":g["96_128"]["hold_pct_gap_vs_direct_pp"],
              "hold_interaction_grande_menos_chico_pp":round(
                  g["96_128"]["hold_pct_gap_vs_direct_pp"]-g["24_32"]["hold_pct_gap_vs_direct_pp"],2),
              "return_gap_24_32_pp":g["24_32"]["return_won_pct_gap_vs_direct_pp"],
              "return_gap_96_128_pp":g["96_128"]["return_won_pct_gap_vs_direct_pp"],
              "return_interaction_grande_menos_chico_pp":round(
                  g["96_128"]["return_won_pct_gap_vs_direct_pp"]-g["24_32"]["return_won_pct_gap_vs_direct_pp"],2),
              "n_24_32":g["24_32"]["player_matches"],"n_96_128":g["96_128"]["player_matches"]})
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas cuadro)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas cuadro)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (exacto, no directa)",
                       [(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"])
                        for c in exact_cells if c["entry"]!="directa"])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),
      "matches_by_draw_size":{str(k):v for k,v in sorted(draw_values.items())},
      "absent_cells":absent,"tourney_date_max":date_max,
      "limit_label":"Interacción entrada (directa/Q/WC/LL) x cohorte de cuadro (<=16/24-32/48-64/96-128, bandas de 221) en todas las superficies, distinta de 221 (cuadro marginal solo dura), 237/241/245 (entrada x superficie/nivel/ronda). Cuadro y entrada son selección: mezcla nivel y formato. Celdas ausentes declaradas, no cero. Agregado por partido.",
      "method":"Perfil hold/ace/resto por celda entrada x cohorte de cuadro con brecha contra directa en el mismo cuadro e interacción 96-128 menos 24-32; detalle por tamaño exacto; celdas <200 jugador-partidos marcadas chicas."},
      "league":league_row,"cells":cells,"exact_cells":exact_cells,
      "by_entry":entry_rows,"by_draw":draw_rows,"gaps_vs_direct":gaps,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_draw_size.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,dict(sorted(draw_values.items())),date_max,"absent",absent)
    print(league_row); print(cells); print(exact_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
