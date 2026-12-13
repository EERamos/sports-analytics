#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x MANO (zurdo/diestro) — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: huella por mano marginal en dura (pieza 197,
winner_hand/loser_hand R/L); 237/241/245/249/253/257/261 entrada x
superficie/nivel/ronda/cuadro/temporada/edad/altura. Aquí directa/Q/WC/LL x
mano propia del jugador, brecha contra directa DE LA MISMA MANO, todas las
superficies + sensibilidad solo-dura. Partido excluido si falta la mano
(U/vacío) de algún lado (conteo declarado).
Límites: mano reportada; los zurdos son minoría y la mano mezcla ranking,
altura y composición (WC zurdo joven vs LL veterano); 2026 parcial; agregado.
Uso: python3 tennis/src/atp_style_fingerprint_entry_handedness.py
Salida: docs/data/atp_style_entry_handedness.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
HANDS=[("L","Zurdo"),("R","Diestro")]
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
    by_entry=defaultdict(lambda: defaultdict(float)); by_hand=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float); hand_counts=Counter()
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert {"winner_entry","winner_hand","loser_hand","surface"} <= set(reader.fieldnames)
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh_entry={"":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    hand=(r["winner_hand"] if srv=="w" else r["loser_hand"] or "").strip().upper()
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if hand not in ("R","L"):
                        excluded["sin_mano"]+=1; ok=False; break
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((coh_entry,hand,{"matches":1,
                      "ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                hard=(r["surface"] or "").strip()=="Hard"
                for coh_entry,hand,a in sides:
                    if coh_entry is None:
                        excluded["entrada_otra"]+=1; continue
                    hand_counts[hand]+=1
                    for k,v in a.items():
                        cell[(coh_entry,hand)][k]+=v
                        by_entry[coh_entry][k]+=v; by_hand[hand][k]+=v; league[k]+=v
                        if hard: hcell[(coh_entry,hand)][k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    def build(acc,suffix=""):
        rows=[]; absent=[]
        for coh,elab in ENTRIES:
            for hand,hlab in HANDS:
                a=acc.get((coh,hand))
                if not a or a["svpt"]<=0:
                    absent.append({"group":f"{elab} · {hlab}{suffix}","entry":coh,
                                   "hand":hand,"absent":True,"player_matches":0})
                    continue
                rows.append({"group":f"{elab} · {hlab}{suffix}","entry":coh,"entry_label":elab,
                             "hand":hand,"hand_label":hlab,
                             "small_cell":bool(a["matches"]<200),**profile(a)})
        direct={c["hand"]:c for c in rows if c["entry"]=="directa"}
        for c in rows:
            d=direct.get(c["hand"])
            for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
                c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2) if d else None
        return rows,absent
    cells,absent=build(cell)
    hard_cells,hard_absent=build(hcell," · solo dura")
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    hand_rows=[{"group":hlab,"hand":hand,"hand_label":hlab,**profile(by_hand[hand])} for hand,hlab in HANDS]
    gaps=[c for c in cells if c["entry"]!="directa"]
    contrasts=[]
    for coh,elab in ENTRIES[1:]:
        g={c["hand"]:c for c in gaps if c["entry"]==coh}
        h={c["hand"]:c for c in hard_cells if c["entry"]==coh}
        def gap(d,k): return d[k]["hold_pct_gap_vs_direct_pp"] if k in d else None
        contrasts.append({"group":elab,"entry":coh,
          "hold_gap_zurdo_pp":gap(g,"L"),"hold_gap_diestro_pp":gap(g,"R"),
          "hold_interaction_zurdo_menos_diestro_pp":round(gap(g,"L")-gap(g,"R"),2) if gap(g,"L") is not None and gap(g,"R") is not None else None,
          "hold_gap_solo_dura_zurdo_pp":gap(h,"L"),
          "hold_gap_solo_dura_diestro_pp":gap(h,"R"),
          "return_gap_zurdo_pp":g["L"]["return_won_pct_gap_vs_direct_pp"] if "L" in g else None,
          "return_gap_diestro_pp":g["R"]["return_won_pct_gap_vs_direct_pp"] if "R" in g else None,
          "ace_gap_zurdo_pp":g["L"]["ace_pct_gap_vs_direct_pp"] if "L" in g else None,
          "ace_gap_diestro_pp":g["R"]["ace_pct_gap_vs_direct_pp"] if "R" in g else None,
          "n_zurdo":g["L"]["player_matches"] if "L" in g else 0,
          "n_diestro":g["R"]["player_matches"] if "R" in g else 0})
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas entrada×mano)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas entrada×mano)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (no directa)",
                       [(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),
      "hand_counts":dict(hand_counts),
      "absent_cells":absent,"hard_only_absent_cells":hard_absent,
      "tourney_date_max":date_max,
      "limit_label":"Interacción entrada (directa/Q/WC/LL) x mano propia (zurdo/diestro, winner_hand/loser_hand), distinta de huella-mano (marginal en dura, pieza 197) y 237/241/245/249/253/257/261 (entrada x superficie/nivel/ronda/cuadro/temporada/edad/altura). Zurdos minoría y composición: brecha contra directa de la misma mano, no efecto causal. Partido sin mano de algún lado excluido y contado. 2026 parcial, corte 2026-05-25.",
      "method":"Perfil hold/ace/resto por celda entrada x mano con brecha contra directa de la misma mano e interacción zurdo menos diestro; sensibilidad solo-dura; celdas <200 jugador-partidos marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"hard_only_cells":hard_cells,
      "by_entry":entry_rows,"by_hand":hand_rows,
      "gaps_vs_direct":gaps,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_handedness.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,date_max,dict(hand_counts),"absent",absent,hard_absent)
    print(league_row); print(cells); print(hard_cells); print(contrasts); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
