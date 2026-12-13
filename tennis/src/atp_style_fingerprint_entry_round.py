#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA x RONDA (temprana/tardía) — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: round R128/R64/R32/R16/QF/SF/F (+RR/BR excluidos y
contados); 237 entrada x superficie, 241 entrada x nivel, ronda marginal
anterior. Aquí directa/Q/WC/LL x fase (temprana R128-R32, tardía R16-F) con
brecha contra directa EN LA MISMA fase e interacción tardía-temprana, más
detalle por ronda. Supervivencia declarada: llegar tarde ya seleccionó forma
y rival; no es efecto de la ronda.
Límites: entrada = selección; fase mezcla nivel/superficie/formato; agregado
por partido; sin venue/indoor/altitud ni velocidad; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_entry_round.py
Salida: docs/data/atp_style_entry_round.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
PHASES=[("temprana","Temprana (R128-R32)"),("tardia","Tardía (R16-F)")]
ROUNDS=["R128","R64","R32","R16","QF","SF","F"]
def phase(r): return "temprana" if r in ("R128","R64","R32") else "tardia" if r in ("R16","QF","SF","F") else None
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
    excluded=Counter(); raw_round=Counter(); matches=0; date_max="00000000"
    cell=defaultdict(lambda: defaultdict(float)); rcell=defaultdict(lambda: defaultdict(float))
    by_entry=defaultdict(lambda: defaultdict(float)); by_phase=defaultdict(lambda: defaultdict(float))
    league=defaultdict(float)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert "winner_entry" in reader.fieldnames and "round" in reader.fieldnames
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                rnd=(r["round"] or "").strip(); raw_round[rnd or "vacio"]+=1
                ph=phase(rnd)
                if ph is None:
                    excluded[f"ronda_{rnd or 'vacio'}"]+=1; continue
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
                matches+=1
                for coh,a in sides:
                    if coh is None:
                        excluded["entrada_otra"]+=1; continue
                    for k,v in a.items():
                        cell[(coh,ph)][k]+=v; rcell[(coh,rnd)][k]+=v
                        by_entry[coh][k]+=v; by_phase[ph][k]+=v; league[k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    cells=[]
    for coh,elab in ENTRIES:
        for ph,plab in PHASES:
            a=cell[(coh,ph)]
            cells.append({"group":f"{elab} · {plab}","entry":coh,"entry_label":elab,
                          "phase":ph,"phase_label":plab,
                          "small_cell":bool(a["matches"]<200),**profile(a)})
    direct={c["phase"]:c for c in cells if c["entry"]=="directa"}
    for c in cells:
        d=direct[c["phase"]]
        for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
            c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2)
    round_cells=[]
    for coh,elab in ENTRIES:
        for rnd in ROUNDS:
            a=rcell.get((coh,rnd))
            if a and a["svpt"]>0:
                round_cells.append({"group":f"{elab} · {rnd}","entry":coh,"entry_label":elab,
                                    "round":rnd,"phase":phase(rnd),
                                    "small_cell":bool(a["matches"]<200),**profile(a)})
    rdirect={c["round"]:c for c in round_cells if c["entry"]=="directa"}
    for c in round_cells:
        d=rdirect[c["round"]]
        for key in ("hold_pct","ace_pct","return_won_pct"):
            c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2)
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    phase_rows=[{"group":plab,"phase":ph,"phase_label":plab,**profile(by_phase[ph])} for ph,plab in PHASES]
    gaps=[c for c in cells if c["entry"]!="directa"]
    contrasts=[]
    for coh,elab in ENTRIES[1:]:
        e=[c for c in gaps if c["entry"]==coh and c["phase"]=="temprana"][0]
        l=[c for c in gaps if c["entry"]==coh and c["phase"]=="tardia"][0]
        contrasts.append({"group":elab,"entry":coh,
          "hold_gap_temprana_pp":e["hold_pct_gap_vs_direct_pp"],
          "hold_gap_tardia_pp":l["hold_pct_gap_vs_direct_pp"],
          "hold_interaction_pp":round(l["hold_pct_gap_vs_direct_pp"]-e["hold_pct_gap_vs_direct_pp"],2),
          "return_gap_temprana_pp":e["return_won_pct_gap_vs_direct_pp"],
          "return_gap_tardia_pp":l["return_won_pct_gap_vs_direct_pp"],
          "return_interaction_pp":round(l["return_won_pct_gap_vs_direct_pp"]-e["return_won_pct_gap_vs_direct_pp"],2),
          "n_temprana":e["player_matches"],"n_tardia":l["player_matches"]})
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas fase)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas fase)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (ronda, no directa)",[(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"]) for c in round_cells if c["entry"]!="directa"])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"raw_round_values":dict(raw_round),
      "tourney_date_max":date_max,
      "limit_label":"Interacción entrada (directa/Q/WC/LL) x fase de ronda (temprana R128-R32, tardía R16-F; RR/BR excluidos), distinta de 237 (entrada x superficie), 241 (entrada x nivel) y la marginal por ronda. Llegar tarde es supervivencia: forma y rival ya seleccionaron. Agregado por partido.",
      "method":"Perfil hold/ace/resto por celda entrada x fase con brecha contra directa en la misma fase e interacción tardía menos temprana; detalle por ronda; celdas <200 jugador-partidos marcadas chicas."},
      "league":league_row,"cells":cells,"round_cells":round_cells,
      "by_entry":entry_rows,"by_phase":phase_rows,"gaps_vs_direct":gaps,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_round.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,dict(raw_round),date_max); print(league_row); print(cells)
    print(round_cells); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
