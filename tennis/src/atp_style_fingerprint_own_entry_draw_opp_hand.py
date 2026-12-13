#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA PROPIA x CUADRO x MANO DEL RIVAL.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: entrada propia x cuadro x superficie era la 393 y
entrada propia x cuadro x mano propia la 397; el TRIPLE entrada propia
(directa/Q/WC/LL) x cohorte de cuadro (chico ≤32 / mediano 48-64 / grande
96-128) x mano del rival (zurdo/diestro), que no existía. Mismo universo
que 393/397 (G/M/A, superficie válida, draw_size válido); D/F/O y sin
mano del rival válida (U/vacío) excluidos y contados.
Contrastes: brecha de entrada contra directa dentro de cuadro x mano del
rival; interacción grande menos chico; brecha rival zurdo menos rival
diestro por entrada x cuadro.
Límites: 24 celdas con chicas (<200) marcadas y ausentes declaradas;
composición/supervivencia Q/WC/LL por cuadro y mano del rival (rivales
zurdos son pocos y seleccionados; cuadro grande mezcla Slam Bo5 y
Masters); no causal; 2026 parcial, corte 2026-05-25.
Uso: python3 tennis/src/atp_style_fingerprint_own_entry_draw_opp_hand.py
Salida: docs/data/atp_style_own_entry_draw_opp_hand.json · Solo stdlib.
"""

from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
SURFACES=[("le32","Cuadro chico ≤32"),("48_64","Cuadro mediano 48–64"),("96_128","Cuadro grande 96–128")]  # cohorte de cuadro (eje heredado)
HANDS=[("L","Rival zurdo"),("R","Rival diestro")]  # mano del rival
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
    cell=defaultdict(lambda: defaultdict(float)); paircell=defaultdict(lambda: defaultdict(float))
    oppage=defaultdict(lambda: defaultdict(float)); league=defaultdict(float)
    own_counts=Counter(); opp_counts=Counter(); surface_counts=Counter(); hand_counts=opp_counts
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","loser_entry","surface","draw_size","tourney_level","winner_hand","loser_hand"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                surf_raw=(r["surface"] or "").strip()
                if (r["tourney_level"] or "").strip() not in ("G","M","A"):
                    excluded[f"nivel_{(r['tourney_level'] or '').strip() or 'vacio'}"]+=1; continue
                if surf_raw not in ("Hard","Clay","Grass"):
                    excluded[f"superficie_{surf_raw or 'vacia'}"]+=1; continue
                ds=fnum(r["draw_size"])
                if ds is None or ds<=0:
                    excluded["sin_draw_size"]+=1; continue
                draw_cohort="le32" if ds<=32 else "48_64" if ds<=64 else "96_128"
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    own_e=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    own={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(own_e)
                    surf=draw_cohort
                    oppc=(r["loser_hand"] if srv=="w" else r["winner_hand"] or "").strip().upper()
                    if oppc not in ("L","R"):
                        excluded["sin_mano"]+=1; ok=False; break
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((own,oppc,surf,{"matches":1,
                      "ace":vals["ace"],"df":vals["df"],"svpt":vals["svpt"],
                      "first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1; surface_counts[surf_raw]+=1
                for own,oppc,surf,a in sides:
                    if own is None or oppc is None:
                        excluded["entrada_otra"]+=1; continue
                    if surf is None:
                        excluded["sin_cuadro"]+=1; continue
                    own_counts[own]+=1; opp_counts[oppc]+=1
                    for k,v in a.items():
                        cell[(own,surf,oppc)][k]+=v
                        paircell[(surf,oppc)][k]+=v
                        oppage[(own,surf)][k]+=v; league[k]+=v
    league_row={"group":"Liga (todas las manos rivales)","matches":matches,**profile(league)}
    cells=[]; absent=[]
    for own,olab in ENTRIES:
        for surf,slab in SURFACES:
            for oppc,plab in HANDS:
                a=cell.get((own,surf,oppc))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"Propia {olab} · {plab} · {slab}","own_entry":own,"draw_cohort":surf,"opp_hand":oppc,"absent":True,"player_matches":0}); continue
                cells.append({"group":f"Propia {olab} · {plab} · {slab}","own_entry":own,"own_label":olab,
                  "draw_cohort":surf,"draw_cohort_label":slab,"opp_hand":oppc,"opp_hand_label":plab,
                  "small_cell":bool(a["matches"]<200),**profile(a)})
    C={(c["own_entry"],c["draw_cohort"],c["opp_hand"]):c for c in cells}
    for c in cells:
        d=C.get(("directa",c["draw_cohort"],c["opp_hand"]))
        for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
            c[f"{key}_gap_vs_propia_directa_pp"]=round(100*(c[key]-d[key]),2) if d else None
        d2=C.get((c["own_entry"],c["draw_cohort"],"R"))
        c["hold_gap_vs_diestro_pp"]=round(100*(c["hold_pct"]-d2["hold_pct"]),2) if d2 else None
        c["return_gap_vs_diestro_pp"]=round(100*(c["return_won_pct"]-d2["return_won_pct"]),2) if d2 else None
    pair_rows=[]
    for surf,slab in SURFACES:
        for oppc,plab in HANDS:
            a=paircell.get((surf,oppc))
            if a and a["svpt"]>0:
                pair_rows.append({"group":f"{plab} · {slab} (puente)","draw_cohort":surf,"draw_cohort_label":slab,
                  "opp_hand":oppc,"opp_hand_label":plab,"small_cell":bool(a["matches"]<200),**profile(a)})
    pdirect={c["draw_cohort"]:c for c in pair_rows if c["opp_hand"]=="R"}
    for c in pair_rows:
        c["hold_pct_gap_vs_diestro_pp"]=round(100*(c["hold_pct"]-pdirect[c["draw_cohort"]]["hold_pct"]),2)
    oppage_rows=[]
    for own,olab in ENTRIES:
        for surf,slab in SURFACES:
            a=oppage.get((own,surf))
            if a and a["svpt"]>0:
                oppage_rows.append({"group":f"Propia {olab} · {slab}","own_entry":own,"own_label":olab,
                  "draw_cohort":surf,"draw_cohort_label":slab,"small_cell":bool(a["matches"]<200),**profile(a)})
    contrasts=[]
    for own,olab in ENTRIES[1:]:
        for oppc,plab in HANDS:
            row={"group":f"Propia {olab} vs directa · {plab}","own_entry":own,"opp_hand":oppc}
            for surf,slab in SURFACES:
                c=C.get((own,surf,oppc))
                row[f"hold_gap_{surf}_pp"]=c["hold_pct_gap_vs_propia_directa_pp"] if c else None
                row[f"n_{surf}"]=c["player_matches"] if c else 0
                row[f"small_{surf}"]=bool(c["small_cell"]) if c else True
            row["interaccion_grande_menos_chico_pp"]=round(row["hold_gap_96_128_pp"]-row["hold_gap_le32_pp"],2) if row["hold_gap_96_128_pp"] is not None and row["hold_gap_le32_pp"] is not None else None
            contrasts.append(row)
    level_contrasts=[]
    for own,olab in ENTRIES:
        for surf,slab in SURFACES:
            for surf2,slab2 in (("L","Rival zurdo"),):
                c=C.get((own,surf,surf2)); d=C.get((own,surf,"R"))
                level_contrasts.append({"group":f"{slab2} menos rival diestro · propia {olab} · {slab}","own_entry":own,"draw_cohort":surf,"opp_hand":surf2,
                  "hold_gap_pp":round(100*(c["hold_pct"]-d["hold_pct"]),2) if c and d else None,
                  "return_gap_pp":round(100*(c["return_won_pct"]-d["return_won_pct"]),2) if c and d else None,
                  "n":c["player_matches"] if c else 0,"n_diestro":d["player_matches"] if d else 0,
                  "small_cell":bool(c["small_cell"]) if c else True})
    gaps=[c for c in cells if c["own_entry"]!="directa"]
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas triple)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas triple)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (entrada no directa)",[(c["hold_pct_gap_vs_propia_directa_pp"],c["return_won_pct_gap_vs_propia_directa_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"own_counts":dict(own_counts),"opp_hand_axis_counts":dict(opp_counts),
      "surface_counts":dict(surface_counts),"absent_cells":absent,"cells_total":len(cells)+len(absent),
      "tourney_date_max":date_max,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "limit_label":"Triple entrada propia x cohorte de cuadro (chico ≤32 / mediano 48-64 / grande 96-128) x mano del rival (zurdo/diestro); pivote verificado: entrada x cuadro x superficie ya era la 393 y entrada x cuadro x mano propia la 397. Mismo universo G/M/A con superficie y draw_size válidos; D/F/O, sin draw_size, sin superficie válida o sin mano del rival válida excluidos y contados; 24 celdas con chicas (<200) marcadas y ausentes declaradas. Composición/supervivencia Q/WC/LL por cuadro y mano del rival, rivales zurdos pocos y seleccionados, cuadro grande mezcla Slam Bo5 y Masters; no causal. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada propia x cuadro x mano del rival (4x3x2) con brecha de entrada contra directa (mismo cuadro y mano del rival), interacción grande menos chico y brecha rival zurdo menos rival diestro; pares cuadro x mano del rival y entrada x cuadro como puente; celdas <200 chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_cells":pair_rows,"draw_cohort_cells":oppage_rows,
      "gaps_vs_propia_directa":gaps,"contrasts":contrasts,"opp_hand_contrasts":level_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_own_entry_draw_opp_hand.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(surface_counts),dict(own_counts),dict(opp_counts),"absent",len(absent),"small",out["meta"]["small_cells"],"/",len(cells))
    print(league_row); print(cells); print(contrasts); print(level_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
