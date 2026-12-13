#!/usr/bin/env python3
"""
Spray / ángulo pull por tipo de lanzamiento y conteo — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026).
Verificación: hc_x/hc_y, stand, pitch_type, balls/strikes, bb_type,
launch_speed/angle, estimated_woba verificados en caché BIP. Spray por
sector ya en piezas 51/99/131 y ángulo por tipo en 135: esta cruza la
dirección (pull_angle continuo) con el lanzamiento y el conteo.
Método: BIP sin sac_bunt con hc_x/hc_y y pitch_type en familia. Ángulo
spray atan2(hc_x-125.42, 198.27-hc_y); pull_angle positivo hacia el lado
de pull según mano (R: -ángulo, L: +ángulo), como piezas 51/99/131.
Pull >15°, centro -15..15°, opuesto <-15°; pull extremo >30°.
Por tipo/familia, conteo (bolas-strikes y grupos: ventaja bateador,
parejo, dos strikes, 3-0/3-1), cruce familia x dos strikes y mano x
familia. Persistencia split-half cronológica por bateador (300+ BIP):
cuota pull y pull_angle medio; y por lanzador (300+ BIP permitidos).
Límites: BIP-only 2026, condicional a contacto (sin whiff/K/BB: el
conteo del BIP no es el conteo de todos los pitcheos; dos strikes aquí
es dos strikes que terminaron en contacto). hc_x/hc_y es punto de caída
aproximado; parque/defensa no ajustados; una temporada.
Uso: python3 mlb/src/mlb_spray_pitch_count.py
Salida: docs/data/mlb_spray_pitch_count.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
FAMILY={"FF":"Recta","SI":"Recta","FC":"Recta","SL":"Rompiente","ST":"Rompiente",
        "CU":"Rompiente","KC":"Rompiente","SV":"Rompiente","CS":"Rompiente",
        "CH":"Cambio","FS":"Cambio","FO":"Cambio"}
NAME={"FF":"Recta 4 costuras (FF)","SI":"Sinker (SI)","FC":"Cutter (FC)",
      "SL":"Slider (SL)","ST":"Sweeper (ST)","CU":"Curva (CU)",
      "KC":"Knuckle-curve (KC)","SV":"Slurve (SV)","CS":"Curva lenta (CS)",
      "CH":"Cambio (CH)","FS":"Splitter (FS)","FO":"Forkball (FO)"}
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"pull_angle_mean":round(statistics.mean(r["pull_angle"] for r in sel),1),
      "pull_angle_median":round(statistics.median(r["pull_angle"] for r in sel),1),
      "pull_pct":round(statistics.mean(r["pull_angle"]>15 for r in sel),4),
      "center_pct":round(statistics.mean(-15<=r["pull_angle"]<=15 for r in sel),4),
      "oppo_pct":round(statistics.mean(r["pull_angle"]<-15 for r in sel),4),
      "extreme_pull_pct":round(statistics.mean(r["pull_angle"]>30 for r in sel),4),
      "ev":round(statistics.mean(r["ev"] for r in sel if r["ev"] is not None),1)
        if any(r["ev"] is not None for r in sel) else None,
      "la":round(statistics.mean(r["la"] for r in sel if r["la"] is not None),1)
        if any(r["la"] is not None for r in sel) else None,
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "hit_rate":round(statistics.mean(r["hit"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4),
      "gb_pct":round(statistics.mean(r["bb_type"]=="ground_ball" for r in sel),4)}
def count_group(b,s):
    if s==2: return "Dos strikes"
    if b>=3 and s<=1: return "Ventaja bateador (3-0/3-1)"
    if b>s: return "Ventaja bateador (resto)"
    if s>b: return "Ventaja lanzador (sin 2 strikes)"
    return "Parejo (0-0/1-1)"
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                hx,hy=num(r["hc_x"]),num(r["hc_y"]); pt=r["pitch_type"]
                if hx is None or hy is None: excluded["sin_hc"]+=1; continue
                if pt not in FAMILY: excluded[f"pitch_{pt or 'vacio'}"]+=1; continue
                balls,strikes=num(r["balls"]),num(r["strikes"])
                if balls is None or strikes is None: excluded["sin_conteo"]+=1; continue
                spray=math.degrees(math.atan2(hx-125.42,198.27-hy))
                pull=-spray if r["stand"]=="R" else spray
                e=r["events"]
                rows.append({"batter":r["batter"],"pitcher":r["pitcher"],
                  "batter_name":r["player_name"],"date":r["game_date"],
                  "pitch_type":pt,"family":FAMILY[pt],"stand":r["stand"],
                  "balls":int(balls),"strikes":int(strikes),
                  "count":f"{int(balls)}-{int(strikes)}",
                  "count_group":count_group(int(balls),int(strikes)),
                  "pull_angle":round(pull,1),"bb_type":r["bb_type"],
                  "ev":num(r["launch_speed"]),"la":num(r["launch_angle"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "hit":1 if e in ("single","double","triple","home_run") else 0,
                  "hr":1 if e=="home_run" else 0})
                dates.append(r["game_date"])
    rows.sort(key=lambda r:r["date"]); total=len(rows)
    def with_share(sel):
        a=agg(sel); a["share"]=round(len(sel)/total,4) if total else None; return a
    by_type=[]
    for pt in ("FF","SI","FC","SL","ST","CU","KC","CH","FS"):
        sel=[r for r in rows if r["pitch_type"]==pt]
        if len(sel)>=500: by_type.append({"group":NAME[pt],"pitch_type":pt,**with_share(sel)})
    by_type.sort(key=lambda r:-r["pull_angle_mean"])
    by_family=[{"group":fam,**with_share([r for r in rows if r["family"]==fam])}
               for fam in ("Recta","Rompiente","Cambio")]
    by_count_group=[{"group":g,**with_share([r for r in rows if r["count_group"]==g])}
                    for g in ("Ventaja bateador (3-0/3-1)","Ventaja bateador (resto)",
                              "Parejo (0-0/1-1)","Ventaja lanzador (sin 2 strikes)",
                              "Dos strikes")]
    by_count=[]
    for b in range(4):
        for s in range(3):
            sel=[r for r in rows if r["balls"]==b and r["strikes"]==s]
            if sel: by_count.append({"group":f"Conteo {b}-{s}",**with_share(sel)})
    cross=[]
    for fam in ("Recta","Rompiente","Cambio"):
        for lab,fn in (("sin 2 strikes",lambda r:r["strikes"]<2),
                       ("2 strikes",lambda r:r["strikes"]==2)):
            sel=[r for r in rows if r["family"]==fam and fn(r)]
            if sel: cross.append({"group":f"{fam} · {lab}",**with_share(sel)})
    by_stand_family=[]
    for stand in ("R","L"):
        for fam in ("Recta","Rompiente","Cambio"):
            sel=[r for r in rows if r["stand"]==stand and r["family"]==fam]
            if sel: by_stand_family.append(
                {"group":f"{'Derecho' if stand=='R' else 'Zurdo'} · {fam}",
                 **with_share(sel)})
    def persistence(key,min_n):
        by_id=defaultdict(list)
        for r in rows: by_id[r[key]].append(r)
        halves=[]
        for pid,sel in by_id.items():
            if len(sel)>=min_n:
                h=len(sel)//2; a,b=sel[:h],sel[h:]
                halves.append({
                  "pull_1":statistics.mean(r["pull_angle"]>15 for r in a),
                  "pull_2":statistics.mean(r["pull_angle"]>15 for r in b),
                  "ang_1":statistics.mean(r["pull_angle"] for r in a),
                  "ang_2":statistics.mean(r["pull_angle"] for r in b)})
        return {"n_players":len(halves),
                "pull_pct_r":corr([(h["pull_1"],h["pull_2"]) for h in halves]),
                "pull_angle_r":corr([(h["ang_1"],h["ang_2"]) for h in halves])}
    batter_map=defaultdict(list)
    for r in rows: batter_map[r["batter"]].append(r)
    batters=[]
    for pid,sel in batter_map.items():
        if len(sel)>=300:
            batters.append({"batter":pid,"name":sel[0]["batter_name"],**agg(sel)})
    batters.sort(key=lambda r:-r["pull_pct"])
    overall=with_share(rows)
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip":total,"date_min":min(dates),"date_max":max(dates),
      "excluded":dict(excluded),"overall":overall,
      "persistence_batter":persistence("batter",300),
      "persistence_pitcher":persistence("pitcher",300),
      "batters_qualified":len(batters),
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiff/K/BB, el conteo es el del contacto, no el de todos los pitcheos. hc_x/hc_y es punto de caída aproximado; parque/defensa no ajustados. Pull >15°, centro -15..15°, opuesto <-15° (cortes editoriales, como piezas 51/99/131).",
      "method":"BIP 2026 sin sac_bunt con hc_x/hc_y, pitch_type en familia y conteo; pull_angle continuo y sectores por tipo/familia, conteo exacto y grupos, familia x dos strikes, mano x familia; persistencia split-half por bateador y lanzador (300+ BIP); bateadores 300+ BIP."},
      "by_type":by_type,"by_family":by_family,
      "by_count_group":by_count_group,"by_count":by_count,"cross":cross,
      "by_stand_family":by_stand_family,"batters":batters}
    dest=REPO/"docs/data/mlb_spray_pitch_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,min(dates),max(dates),dict(excluded),overall)
    print(by_type); print(by_family); print(by_count_group); print(by_count)
    print(cross); print(by_stand_family)
    print(out["meta"]["persistence_batter"],out["meta"]["persistence_pitcher"])
    print(batters[:5]); print(batters[-3:]); print("->",dest)
if __name__=="__main__": main()
