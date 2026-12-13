#!/usr/bin/env python3
"""
Revés a una mano: verificación de campos y pivote a huella de estilo.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación: 49 columnas; winner_hand/loser_hand solo R/L/U (sin campo de
revés a una/dos manos, sin charting): el revés NO es observable, declarado.
Pivote agregado de estilo: huella saque/resto por jugador-superficie
(ace%, 1º ganado, 2º ganado, resto ganado, BP salvados) y su persistencia
entre superficies (dura-arcilla, dura-hierba, arcilla-hierba) en jugadores
cualificados en ambas. Distinto de estilos (25: arquetipos de carrera y
matchup) y superficies (45: residuo Elo por superficie).
Límites: agregado por partido, sin punto a punto; cualificados = supervivientes;
2026 parcial hasta 2026-05-25; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_surface.py
Salida: docs/data/atp_style_fingerprint.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF=[("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(a):
    svpt,ret=a["svpt"],a["ret_pts"]
    return {"matches":int(a["matches"]),"svpt":int(svpt),"ret_pts":int(ret),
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
    columns=None; hand_values=Counter(); excluded=Counter(); matches=0
    prof=defaultdict(lambda: defaultdict(float)); surf_tot=defaultdict(lambda: defaultdict(float))
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                hand_values[r["winner_hand"]]+=1; hand_values[r["loser_hand"]]+=1
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                if r["surface"] not in ("Hard","Clay","Grass"):
                    excluded["superficie_otra"]+=1; continue
                sides=[]
                ok=True
                for srv,opp in (("w","l"),("l","w")):
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,vals,opp_svpt,opp_svpt-opp_won))
                if not ok: excluded["sin_stats"]+=1; continue
                matches+=1
                for name,vals,ret_pts,ret_won in sides:
                    for store in (prof[(name,r["surface"])],surf_tot[r["surface"]]):
                        store["matches"]+=1; store["ace"]+=vals["ace"]; store["df"]+=vals["df"]
                        store["svpt"]+=vals["svpt"]; store["first_in"]+=vals["1stIn"]
                        store["first_won"]+=vals["1stWon"]; store["second_won"]+=vals["2ndWon"]
                        store["svgms"]+=vals["SvGms"]; store["bp_saved"]+=vals["bpSaved"]
                        store["bp_faced"]+=vals["bpFaced"]; store["ret_pts"]+=ret_pts
                        store["ret_won"]+=ret_won
    backhand_like=[c for c in columns if any(k in c.lower() for k in ("backhand","reves","one_hand","two_hand"))]
    by_surface=[]
    for surf,label in SURF:
        pr=profile(surf_tot[surf]); pr["matches"]//=2
        by_surface.append({"group":label,"surface":surf,**pr})
    metrics=[("ace_pct","Ace %"),("first_won_pct","1º saque ganado"),
             ("second_won_pct","2º saque ganado"),("serve_won_pct","Saque ganado"),
             ("return_won_pct","Resto ganado"),("bp_saved_pct","BP salvados"),
             ("hold_pct","Hold"),("df_pct","Doble falta %")]
    persistence=[]
    for (s1,l1),(s2,l2) in ((SURF[0],SURF[1]),(SURF[0],SURF[2]),(SURF[1],SURF[2])):
        min_pts=800 if "Grass" in (s1,s2) else 1500
        names=[n for (n,s) in prof if s==s1 and (n,s2) in prof
               and prof[(n,s1)]["svpt"]>=min_pts and prof[(n,s1)]["ret_pts"]>=min_pts
               and prof[(n,s2)]["svpt"]>=min_pts and prof[(n,s2)]["ret_pts"]>=min_pts]
        for key,label in metrics:
            r,n=corr([(profile(prof[(nm,s1)])[key],profile(prof[(nm,s2)])[key]) for nm in names])
            persistence.append({"group":f"{l1}–{l2} · {label}","pair":f"{l1}–{l2}",
                                "metric":label,"key":key,"r":r,"players":n,"min_pts":min_pts})
    # jugadores con huella en dura y arcilla: brecha ace/resto
    players=[]
    for (name,s) in list(prof):
        if s!="Hard" or (name,"Clay") not in prof: continue
        h,c=prof[(name,"Hard")],prof[(name,"Clay")]
        if h["svpt"]<3000 or c["svpt"]<3000 or h["ret_pts"]<3000 or c["ret_pts"]<3000: continue
        ph,pc=profile(h),profile(c)
        players.append({"name":name,"hard_matches":ph["matches"],"clay_matches":pc["matches"],
          "ace_hard":ph["ace_pct"],"ace_clay":pc["ace_pct"],
          "ace_gap_pp":round(100*(ph["ace_pct"]-pc["ace_pct"]),2),
          "return_hard":ph["return_won_pct"],"return_clay":pc["return_won_pct"],
          "return_gap_pp":round(100*(pc["return_won_pct"]-ph["return_won_pct"]),2),
          "hold_hard":ph["hold_pct"],"hold_clay":pc["hold_pct"]})
    players.sort(key=lambda r:-r["ace_gap_pp"])
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"columns":len(columns),"backhand_like_columns":backhand_like,
      "hand_values":dict(hand_values),"excluded":dict(excluded),
      "limit_label":"Sin campo de revés a una/dos manos: 49 columnas, winner_hand/loser_hand solo R/L/U; el revés no es observable y no se infiere. Pivote: huella agregada saque/resto por jugador-superficie y persistencia entre superficies. Agregado por partido, sin punto a punto; cualificados son supervivientes; corte 2026-05-25.",
      "method":"Perfiles por superficie (totales) y correlación entre superficies de ace/1º/2º/saque/resto/BP/hold/DF en cualificados (1,500+ pts saque y resto; hierba 800+)."},
      "by_surface":by_surface,"persistence":persistence,"players":players}
    dest=REPO/"docs/data/atp_style_fingerprint.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"cols",len(columns),backhand_like,hand_values,excluded)
    print(by_surface); print(persistence); print(players[:5],players[-5:])
    print("->",dest)
if __name__=="__main__": main()
