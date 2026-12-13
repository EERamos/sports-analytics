#!/usr/bin/env python3
"""
Curva de edad saque vs resto POR SUPERFICIE — ATP 2016-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25, solo agregados.
Verificación/pivote: edad y superficie (pieza 10) midió Elo/especialistas;
edad pico saque (113) y resto (117) dieron bandas por superficie sin estimar
pico por superficie ni comparar saque-resto en la misma curva. Esta estima:
pico cuadrático ponderado por puntos de saque y de resto en cada superficie,
brecha saque-resto por banda x superficie, y cambio INTRA-jugador 25-29 ->
32+ en la misma superficie (longitudinal, no solo transversal).
Método: filas jugador-partido 2016-2026 (RET/W/O/DEF fuera, stats completas);
saque = puntos de saque ganados, resto = 1 - saque ganado por el rival.
Pico: OLS cuadrático sobre edades enteras 19-38 ponderado por puntos;
vértice solo si concavidad negativa y dentro de [19,38]. Intra-jugador:
30+ partidos por ventana y superficie.
Límites: supervivencia transversal declarada; hierba muestra chica; el resto
mezcla calidad del sacador rival; sin velocidad/posición; corte 2026-05-25.
Uso: python3 tennis/src/atp_age_surface_serve_return.py
Salida: docs/data/atp_age_surface_serve_return.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SURF={"Hard":"Dura","Clay":"Arcilla","Grass":"Hierba"}
BANDS=[(17,21,"17–20"),(21,25,"21–24"),(25,30,"25–29"),(30,33,"30–32"),(33,45,"33+")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def quad_peak(points):
    # points: (edad, tasa, peso) -> vértice OLS cuadrático ponderado
    # normal equations 3x3
    S=[0.0]*5; T=[0.0]*3
    for x,y,w in points:
        xp=[1,x,x*x,x**3,x**4]
        for i in range(5): S[i]+=w*xp[i]
        for i in range(3): T[i]+=w*y*xp[i]
    A=[[S[0],S[1],S[2]],[S[1],S[2],S[3]],[S[2],S[3],S[4]]]
    # Gauss
    M=[row[:]+[T[i]] for i,row in enumerate(A)]
    for c in range(3):
        piv=max(range(c,3),key=lambda r:abs(M[r][c])); M[c],M[piv]=M[piv],M[c]
        for r in range(3):
            if r!=c:
                f=M[r][c]/M[c][c]
                for k in range(c,4): M[r][k]-=f*M[c][k]
    a,b,c2=[M[i][3]/M[i][i] for i in range(3)]
    if c2>=0: return None,None
    vertex=-b/(2*c2)
    if not 19<=vertex<=38: return round(vertex,1),None
    return round(vertex,1),round(a+b*vertex+c2*vertex*vertex,4)
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            matches+=1; score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")): excluded["ret_wo_def"]+=1; continue
            if r["surface"] not in SURF: excluded["superficie"]+=1; continue
            for pre,opp,age_key,name in (("w","l","winner_age",r["winner_name"]),
                                         ("l","w","loser_age",r["loser_name"])):
                age=fnum(r[age_key])
                sv={k:fnum(r[f"{pre}_{k}"]) for k in ("ace","svpt","1stWon","2ndWon","SvGms","bpFaced","bpSaved")}
                ov={k:fnum(r[f"{opp}_{k}"]) for k in ("svpt","1stWon","2ndWon","SvGms","bpFaced","bpSaved")}
                if age is None or any(v is None for v in sv.values()) or any(v is None for v in ov.values()) \
                   or sv["svpt"]<=0 or ov["svpt"]<=0 or sv["SvGms"]<=0 or ov["SvGms"]<=0:
                    excluded["sin_stats"]+=1; continue
                rows.append({"name":name,"age":age,"surface":SURF[r["surface"]],
                  "svpt":sv["svpt"],"ace":sv["ace"],
                  "serve_won":sv["1stWon"]+sv["2ndWon"],
                  "ret_pt":ov["svpt"],"ret_won":ov["svpt"]-ov["1stWon"]-ov["2ndWon"],
                  "breaks":ov["bpFaced"]-ov["bpSaved"],"ret_gms":ov["SvGms"]})
    def agg(sel):
        if not sel: return {"n":0}
        sv=sum(r["svpt"] for r in sel); rp=sum(r["ret_pt"] for r in sel)
        serve=sum(r["serve_won"] for r in sel)/sv; ret=sum(r["ret_won"] for r in sel)/rp
        return {"n":len(sel),"serve_pts_won":round(serve,4),
          "return_pts_won":round(ret,4),"gap_pp":round(100*(serve-ret),2),
          "ace_pct":round(sum(r["ace"] for r in sel)/sv,4),
          "break_pct":round(sum(r["breaks"] for r in sel)/sum(r["ret_gms"] for r in sel),4)}
    by_band_surface=[]
    for surf in ("Dura","Arcilla","Hierba"):
        for lo,hi,label in BANDS:
            sel=[r for r in rows if r["surface"]==surf and lo<=r["age"]<hi]
            if len(sel)>=100: by_band_surface.append({"group":f"{surf} · {label}","surface":surf,"band":label,**agg(sel)})
    peaks=[]
    for surf in ("Dura","Arcilla","Hierba","Todas"):
        sel=rows if surf=="Todas" else [r for r in rows if r["surface"]==surf]
        entry={"surface":surf,"n":len(sel)}
        for kind,pt,won in (("serve","svpt","serve_won"),("return","ret_pt","ret_won")):
            by_age=defaultdict(lambda:[0.0,0.0])
            for r in sel:
                a=int(r["age"])
                if 19<=a<=38: by_age[a][0]+=r[won]; by_age[a][1]+=r[pt]
            pts=[(a,v[0]/v[1],v[1]) for a,v in sorted(by_age.items()) if v[1]>=2000]
            vertex,rate=quad_peak(pts)
            entry[f"{kind}_peak_age"]=vertex; entry[f"{kind}_peak_rate"]=rate
            entry[f"{kind}_ages_used"]=len(pts)
        peaks.append(entry)
    # intra-jugador 25-29 -> 32+ misma superficie
    within=[]
    for surf in ("Dura","Arcilla","Hierba"):
        mp=defaultdict(lambda:{"young":[],"old":[]})
        for r in rows:
            if r["surface"]!=surf: continue
            if 25<=r["age"]<30: mp[r["name"]]["young"].append(r)
            elif r["age"]>=32: mp[r["name"]]["old"].append(r)
        deltas=[]
        for name,d in mp.items():
            if len(d["young"])>=30 and len(d["old"])>=30:
                y,o=agg(d["young"]),agg(d["old"])
                deltas.append({"name":name,"n_young":len(d["young"]),"n_old":len(d["old"]),
                  "serve_delta_pp":round(100*(o["serve_pts_won"]-y["serve_pts_won"]),2),
                  "return_delta_pp":round(100*(o["return_pts_won"]-y["return_pts_won"]),2),
                  "ace_delta_pp":round(100*(o["ace_pct"]-y["ace_pct"]),2)})
        if deltas:
            within.append({"surface":surf,"players":len(deltas),
              "serve_delta_pp":round(statistics.median(d["serve_delta_pp"] for d in deltas),2),
              "return_delta_pp":round(statistics.median(d["return_delta_pp"] for d in deltas),2),
              "ace_delta_pp":round(statistics.median(d["ace_delta_pp"] for d in deltas),2),
              "examples":sorted(deltas,key=lambda d:d["return_delta_pp"])[:3]+
                         sorted(deltas,key=lambda d:-d["return_delta_pp"])[:3]})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte 2026-05-25; solo agregados",
        "matches_seen":matches,"player_rows":len(rows),"excluded":dict(excluded),
        "limit_label":"Supervivencia transversal; hierba chica; resto sin ajuste por sacador rival; pico cuadrático editorial; corte 2026-05-25."},
      "by_band_surface":by_band_surface,"peaks":peaks,"within_player":within}
    dest=REPO/"docs/data/atp_age_surface_serve_return.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False)); print("peaks",peaks)
    for x in by_band_surface: print(x)
    print("within",json.dumps(within,ensure_ascii=False))
if __name__=="__main__": main()
