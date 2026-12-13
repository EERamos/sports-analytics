#!/usr/bin/env python3
"""
Huella de estilo ATP: persistencia split-half (distinta de la 177).
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25.
Verificación/pivote: la huella (177) correlacionó la MISMA métrica entre
superficies (dura-arcilla r=0.942 en ace%). Aquí persistencia TEMPORAL
dentro de la misma superficie: partidos alternos (impares vs pares en el
orden cronológico del jugador-superficie, quita tendencia de edad/era) y
correlación entre mitades de ace/DF/1º dentro/1º ganado/2º ganado/saque/
resto/BP salvados/hold. Split-half alterno ya usado en clutch (15) para
residuos, no para la huella completa. Mínimos por mitad declarados.
Límites: agregado por partido, sin punto a punto; cualificados =
supervivientes; 2026 parcial hasta 2026-05-25; asociación.
Uso: python3 tennis/src/atp_style_fingerprint_split_half.py
Salida: docs/data/atp_style_split_half.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF=[("Hard","Dura"),("Clay","Arcilla"),("Grass","Hierba")]
METRICS=[("ace_pct","Ace %"),("df_pct","Doble falta %"),("first_in_pct","1º saque dentro"),
         ("first_won_pct","1º saque ganado"),("second_won_pct","2º saque ganado"),
         ("serve_won_pct","Saque ganado"),("return_won_pct","Resto ganado"),
         ("bp_saved_pct","BP salvados"),("hold_pct","Hold")]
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
    excluded=Counter(); matches=0
    # (jugador, superficie) -> lista cronológica de acumuladores por partido
    seq=defaultdict(list)
    for year in range(2016,2027):
        with open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                score=r["score"] or ""
                if any(x in score for x in ("RET","W/O","DEF")):
                    excluded["ret_wo_def"]+=1; continue
                if r["surface"] not in ("Hard","Clay","Grass"):
                    excluded["superficie_otra"]+=1; continue
                sides=[]; ok=True
                for srv,opp in (("w","l"),("l","w")):
                    vals={k:fnum(r[f"{srv}_{k}"]) for k in
                          ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                    opp_svpt=fnum(r[f"{opp}_svpt"]); opp_won=(fnum(r[f"{opp}_1stWon"]) or 0)+(fnum(r[f"{opp}_2ndWon"]) or 0)
                    if any(v is None for v in vals.values()) or vals["svpt"]<=0 or opp_svpt is None or opp_svpt<=0:
                        ok=False; break
                    name=r["winner_name"] if srv=="w" else r["loser_name"]
                    sides.append((name,{"matches":1,"ace":vals["ace"],"df":vals["df"],
                      "svpt":vals["svpt"],"first_in":vals["1stIn"],"first_won":vals["1stWon"],
                      "second_won":vals["2ndWon"],"svgms":vals["SvGms"],
                      "bp_saved":vals["bpSaved"],"bp_faced":vals["bpFaced"],
                      "ret_pts":opp_svpt,"ret_won":opp_svpt-opp_won}))
                if not ok: excluded["sin_stats"]+=1; continue
                matches+=1
                for name,acc in sides: seq[(name,r["surface"])].append(acc)
    def half_profile(games):
        tot=defaultdict(float)
        for g in games:
            for k,v in g.items(): tot[k]+=v
        return profile(tot)
    persistence=[]; qualified={}
    for surf,label in SURF:
        min_pts=400 if surf=="Grass" else 750
        halves={}
        for (name,s),games in seq.items():
            if s!=surf: continue
            a=half_profile(games[0::2]); b=half_profile(games[1::2])
            if min(a["svpt"],a["ret_pts"],b["svpt"],b["ret_pts"])>=min_pts:
                halves[name]=(a,b)
        qualified[surf]=len(halves)
        for key,mlabel in METRICS:
            r,n=corr([(a[key],b[key]) for a,b in halves.values()])
            persistence.append({"group":f"{label} · {mlabel}","surface":label,
                                "metric":mlabel,"key":key,"r":r,"players":n,"min_pts_half":min_pts})
    # jugadores dura: brecha ace/resto entre mitades (estabilidad individual)
    players=[]
    for (name,s),games in seq.items():
        if s!="Hard": continue
        a=half_profile(games[0::2]); b=half_profile(games[1::2])
        if min(a["svpt"],a["ret_pts"],b["svpt"],b["ret_pts"])<1500: continue
        players.append({"name":name,"matches":a["matches"]+b["matches"],
          "ace_a":a["ace_pct"],"ace_b":b["ace_pct"],
          "ace_gap_pp":round(100*(b["ace_pct"]-a["ace_pct"]),2),
          "return_a":a["return_won_pct"],"return_b":b["return_won_pct"],
          "return_gap_pp":round(100*(b["return_won_pct"]-a["return_won_pct"]),2),
          "hold_a":a["hold_pct"],"hold_b":b["hold_pct"]})
    players.sort(key=lambda r:-abs(r["ace_gap_pp"]))
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract ATP 2016-2026 (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "license":"CC BY-NC-SA 4.0: atribución, no comercial, compartir igual.",
      "matches":matches,"excluded":dict(excluded),"qualified":qualified,
      "limit_label":"Split-half alterno (impares vs pares) dentro de la misma superficie: persistencia temporal de la huella, distinta de la 177 (misma métrica entre superficies). Agregado por partido, sin punto a punto ni velocidad; cualificados son supervivientes; corte 2026-05-25.",
      "method":"Mitades alternas por jugador-superficie; correlación Pearson entre mitades por métrica (750+ pts saque y resto por mitad; hierba 400+)."},
      "persistence":persistence,"players":players}
    dest=REPO/"docs/data/atp_style_split_half.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,excluded,qualified)
    print(persistence); print(players[:5])
    print("->",dest)
if __name__=="__main__": main()
