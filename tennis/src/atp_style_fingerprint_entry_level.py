#!/usr/bin/env python3
"""
Huella de estilo ATP: ENTRADA × NIVEL DE TORNEO — 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación: tourney_level G/M/A/D/F verificado (O excluido y contado);
237 fue entrada×superficie y 233 marginal por nivel. Aquí directa/Q/WC/LL
× nivel con brecha contra directa EN EL MISMO nivel. Celdas estructurales:
D (Copa Davis) y F (Finales) no tienen Q/WC/LL en la caché: se declaran
ausentes, no cero. LL en G es celda chica y se declara.
Límites: entrada = selección; nivel mezcla superficie, formato y campo;
agregado por partido, tourney_date=inicio; sin venue/indoor/altitud ni
velocidad de saque; asociación, no efecto de la entrada.
Uso: python3 tennis/src/atp_style_fingerprint_entry_level.py
Salida: docs/data/atp_style_entry_level.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
ENTRIES=[("directa","Directa"),("Q","Clasificado (Q)"),("WC","Wild card (WC)"),("LL","Lucky loser (LL)")]
LEVELS=[("G","Grand Slam (G)"),("M","Masters 1000 (M)"),("A","ATP 250/500 (A)"),("D","Copa Davis (D)"),("F","Finales (F)")]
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
    excluded=Counter(); raw=Counter(); matches=0; date_max="00000000"
    cell=defaultdict(lambda: defaultdict(float)); by_entry=defaultdict(lambda: defaultdict(float))
    by_level=defaultdict(lambda: defaultdict(float)); league=defaultdict(float)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert "winner_entry" in reader.fieldnames and "tourney_level" in reader.fieldnames
            for r in reader:
                if any(x in (r["score"] or "") for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                level=(r["tourney_level"] or "").strip()
                if level not in dict(LEVELS):
                    excluded[f"nivel_{level or 'vacio'}"]+=1; continue
                td=(r["tourney_date"] or "").strip()
                if len(td)==8 and td.isdigit(): date_max=max(date_max,td)
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    entry=(r["winner_entry"] if srv=="w" else r["loser_entry"] or "").strip().upper()
                    coh={ "":"directa","Q":"Q","WC":"WC","LL":"LL"}.get(entry)
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        excluded["sin_stats"]+=1; ok=False; break
                    sides.append((coh,entry,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: continue
                matches+=1
                for coh,entry,a in sides:
                    raw[entry or "(blanco)"]+=1
                    if coh is None:
                        excluded[f"entrada_{entry}"]+=1; continue
                    for k,v in a.items():
                        cell[(coh,level)][k]+=v; by_entry[coh][k]+=v; by_level[level][k]+=v; league[k]+=v
    league_row={"group":"Liga (directa/Q/WC/LL)","matches":matches,**profile(league)}
    cells=[]
    absent=[]
    for coh,elab in ENTRIES:
        for level,llab in LEVELS:
            a=cell.get((coh,level))
            if a and a["svpt"]>0:
                cells.append({"group":f"{elab} · {llab}","entry":coh,"entry_label":elab,
                              "level":level,"level_label":llab,
                              "small_cell":bool(a["matches"]<200),**profile(a)})
            else:
                absent.append({"group":f"{elab} · {llab}","entry":coh,"level":level,
                               "note":"celda estructuralmente ausente en la caché (sin Q/WC/LL en D/F)"})
    direct={c["level"]:c for c in cells if c["entry"]=="directa"}
    for c in cells:
        d=direct[c["level"]]
        for key in ("hold_pct","ace_pct","return_won_pct","serve_won_pct","df_pct"):
            c[f"{key}_gap_vs_direct_pp"]=round(100*(c[key]-d[key]),2)
    entry_rows=[{"group":elab,"entry":coh,"entry_label":elab,**profile(by_entry[coh])} for coh,elab in ENTRIES]
    level_rows=[{"group":llab,"level":level,"level_label":llab,**profile(by_level[level])} for level,llab in LEVELS]
    gaps=[c for c in cells if c["entry"]!="directa"]
    corrs=[]
    for lab,pairs in (("Ace% vs hold (celdas)",[(c["ace_pct"],c["hold_pct"]) for c in cells]),
                      ("Resto vs hold (celdas)",[(c["return_won_pct"],c["hold_pct"]) for c in cells]),
                      ("Brecha hold vs brecha resto (no directa)",[(c["hold_pct_gap_vs_direct_pp"],c["return_won_pct_gap_vs_direct_pp"]) for c in gaps])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"raw_entry_values":dict(raw),
      "tourney_date_max":date_max,
      "limit_label":"Interacción entrada (directa/Q/WC/LL) × nivel (G/M/A/D/F), distinta de 237 (entrada×superficie) y 233 (marginal por nivel). D y F no tienen Q/WC/LL en la caché: celdas ausentes declaradas, no cero; LL-G celda chica. Entrada es selección; nivel mezcla superficie/formato/campo; agregado por partido.",
      "method":"Perfil hold/ace/resto por celda entrada×nivel con brecha contra directa en el mismo nivel; marginales por entrada y nivel; nivel O y entradas PR/SE/Alt/otros excluidos y contados; celdas <200 jugador-partidos marcadas chicas."},
      "league":league_row,"cells":cells,"absent_cells":absent,"by_entry":entry_rows,"by_level":level_rows,
      "gaps_vs_direct":gaps,"correlations":corrs}
    dest=REPO/"docs/data/atp_style_entry_level.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,excluded,dict(raw),date_max); print(league_row); print(cells); print(entry_rows); print(level_rows); print("absent",absent); print(corrs); print("->",dest)
if __name__=="__main__": main()
