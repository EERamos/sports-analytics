#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x TEMPORADA DEL AÑO (mes de inicio) — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: mes marginal en huella-mes (225 aprox., mes de inicio
declarado tourney_date, sin fecha por partido); 237/241/245/249 entrada x
superficie/nivel/ronda/cuadro. Aquí directa/Q/WC/LL x temporada de inicio
(Ene-Mar/Abr-Jun/Jul-Sep/Oct-Dic), brecha contra directa EN LA MISMA
temporada, detalle por mes exacto y sensibilidad solo-dura para separar
calendario de superficie (Abr-Jun = tierra/hierba).
Límites: la temporada ES el calendario: mezcla superficie/nivel/formato y
no es efecto del mes; torneos que cruzan de mes quedan en su mes de inicio;
2026 parcial (corte 2026-05-25); agregado por partido; sin venue/indoor/
altitud ni velocidad; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_entry_season.py
Salida: docs/data/atp_style_entry_season.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
SEASONS=[("ene_mar","Ene–Mar (dura)"),("abr_jun","Abr–Jun (tierra/hierba)"),
         ("jul_sep","Jul–Sep (mixta/dura)"),("oct_dic","Oct–Dic (dura indoor)")]
MONTHS=["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
def season(month):
    return "ene_mar" if month<=3 else "abr_jun" if month<=6 else "jul_sep" if month<=9 else "oct_dic"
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
    cell=defaultdict(lambda: defaultdict(float)); mcell=defaultdict(lambda: defaultdict(float))
    hcell=defaultdict(lambda: defaultdict(float))
    by_entry=defaultdict(lambda: defaultdict(float)); by_season=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float); surf_by_season=defaultdict(Counter); month_matches=Counter()
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","tourney_date","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)!=8 or not td.isdigit():
                    excluded["sin_tourney_date"]+=1; continue
                month=int(td[4:6])
                if not 1<=month<=12:
                    excluded["mes_invalido"]+=1; continue
                seas=season(month); date_max=max(date_max,td)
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
                matches+=1; month_matches[month]+=1
                surf_by_season[seas][(r["surface"] or "sin dato").strip() or "sin dato"]+=1
                hard=(r["surface"] or "").strip()=="Hard"
                for coh,a in sides:
                    if coh is None:
                        excluded["entrada_otra"]+=1; continue
                    for k,v in a.items():
                        cell[(coh,seas)][k]+=v; mcell[(coh,month)][k]+=v
                        by_entry[coh][k]+=v; by_season[seas][k]+=v; league[k]+=v
                        if hard: hcell[(coh,seas)][k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    def build(acc,keys,label_of,key_name):
        rows=[]; absent=[]
        for coh,elab in ENTRIES:
            for key in keys:
                a=acc.get((coh,key)); lab=label_of(key)
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{elab} · {lab}","entry":coh,
                                   key_name:key,"absent":True,"player_matches":0})
                    continue
                rows.append({"group":f"{elab} · {lab}","entry":coh,"entry_label":elab,
                             key_name:key,f"{key_name}_label":lab,
                             "small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c[key_name]:c for c in rows if c["entry"]=="directa"}
        for c in rows:
            d=direct.get(c[key_name])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell,[s for s,_ in SEASONS],dict(SEASONS).get,"season")
    hard_cells,hard_absent=build(hcell,[s for s,_ in SEASONS],
                                 lambda s:dict(SEASONS)[s]+" · solo dura","season")
    month_cells,month_absent=build(mcell,list(range(1,13)),
                                   lambda m:MONTHS[m-1],"month")
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    season_rows=[]
    for seas,slab in SEASONS:
        tot=sum(surf_by_season[seas].values())
        season_rows.append({"group":slab,"season":seas,"season_label":slab,
          "surface_mix":{k:round(v/tot,4) for k,v in surf_by_season[seas].most_common()},
          **profile(by_season[seas])})
    gaps=[c for c in cells if c["entry"]!="directa"]
    contrasts=[]
    for coh,elab in ENTRIES[1:]:
        g={c["season"]:c for c in gaps if c["entry"]==coh}
        h={c["season"]:c for c in hard_cells if c["entry"]==coh}
        contrasts.append({"group":elab,"entry":coh,
          "hold_gap_ene_mar_pp":g["ene_mar"]["hold_pct_gap_vs_direct_pp"],
          "hold_gap_abr_jun_pp":g["abr_jun"]["hold_pct_gap_vs_direct_pp"],
          "hold_gap_jul_sep_pp":g["jul_sep"]["hold_pct_gap_vs_direct_pp"],
          "hold_gap_oct_dic_pp":g["oct_dic"]["hold_pct_gap_vs_direct_pp"],
          "hold_interaction_abr_jun_menos_ene_mar_pp":round(
              g["abr_jun"]["hold_pct_gap_vs_direct_pp"]-g["ene_mar"]["hold_pct_gap_vs_direct_pp"],2),
          "hold_interaction_oct_dic_menos_ene_mar_pp":round(
              g["oct_dic"]["hold_pct_gap_vs_direct_pp"]-g["ene_mar"]["hold_pct_gap_vs_direct_pp"],2),
          "hold_gap_solo_dura_ene_mar_pp":h["ene_mar"]["hold_pct_gap_vs_direct_pp"] if "ene_mar" in h else None,
          "hold_gap_solo_dura_oct_dic_pp":h["oct_dic"]["hold_pct_gap_vs_direct_pp"] if "oct_dic" in h else None,
          "return_gap_ene_mar_pp":g["ene_mar"]["return_won_pct_gap_vs_direct_pp"],
          "return_gap_abr_jun_pp":g["abr_jun"]["return_won_pct_gap_vs_direct_pp"],
          "n_ene_mar":g["ene_mar"]["player_matches"],"n_abr_jun":g["abr_jun"]["player_matches"],
          "n_oct_dic":g["oct_dic"]["player_matches"]})
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas temporada)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas temporada)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (mes, no directa)",
                       [(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"])
                        for c in month_cells if c["entry"]!="directa"])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),
      "matches_by_start_month":{str(k):v for k,v in sorted(month_matches.items())},
      "absent_cells":absent,"hard_only_absent_cells":hard_absent,
      "month_absent_cells":month_absent,"tourney_date_max":date_max,
      "limit_label":"Interacción entrada (directa/Q/WC/LL) x temporada de INICIO declarado (Ene-Mar/Abr-Jun/Jul-Sep/Oct-Dic desde tourney_date, sin fecha por partido), distinta de huella-mes (mes marginal) y 237/241/245/249 (entrada x superficie/nivel/ronda/cuadro). La temporada es el calendario: mezcla superficie/nivel; sensibilidad solo-dura incluida. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x temporada con brecha contra directa en la misma temporada e interacciones Abr-Jun y Oct-Dic menos Ene-Mar; detalle por mes exacto y solo-dura; celdas <200 jugador-partidos marcadas chicas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,
      "month_cells":month_cells,"by_entry":entry_rows,"by_season":season_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_season.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,dict(sorted(month_matches.items())),date_max,"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
