#!/usr/bin/env python3
"""
Ángulo de salida por tipo de lanzamiento — MLB 2026.
Datos: Statcast BIP cache (solo bolas en juego, solo 2026). Jonrón por
ubicación del pitcheo imposible sin plate_x/plate_z en la caché BIP y
EV por mano ya en platoon (pieza 51): pivote a ángulo por tipo, declarado.
Verificación: pitch_type/pitch_name, launch_angle/launch_speed, bb_type,
stand, events, estimated_woba y launch_speed_angle (6=barrel) verificados.
Ángulo y sweet spot generales ya en pieza 10; contacto duro por tipo en
112: esta mide la distribución del ángulo que induce cada lanzamiento.
Método: BIP sin sac_bunt con launch_angle y pitch_type. Por tipo (mín.
500 BIP) y familia (recta FF/SI/FC, rompiente SL/ST/CU/KC/SV/CS,
cambio CH/FS/FO): ángulo medio/mediano, cuota sweet spot 8-32°, rodado
<10°, línea 10-25°, elevado 25-50°, popup 50°+ (cortes editoriales) y
bb_type, EV, hard-hit 95+, barrel, xwOBA, hit/jonrón por BIP. Cruces
familia x mano del bateador y persistencia split-half del ángulo medio
permitido por lanzador (300+ BIP) y por tipo principal.
Límites: BIP-only 2026, condicional a contacto (sin whiff/K/BB: un
lanzamiento puede inducir ángulo malo y además fallar bates, eso no se
ve); clasificación pitch_type de Statcast; una temporada.
Uso: python3 mlb/src/mlb_launch_angle_pitch_type.py
Salida: docs/data/mlb_launch_angle_pitch.json · Solo biblioteca estándar.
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
    las=sorted(r["la"] for r in sel)
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"share":None,
      "la_mean":round(statistics.mean(las),2),"la_median":round(statistics.median(las),2),
      "la_p25":round(las[n//4],1),"la_p75":round(las[(3*n)//4],1),
      "sweet_pct":round(statistics.mean(8<=r["la"]<=32 for r in sel),4),
      "gb_pct":round(statistics.mean(r["la"]<10 for r in sel),4),
      "ld_pct":round(statistics.mean(10<=r["la"]<25 for r in sel),4),
      "fb_pct":round(statistics.mean(25<=r["la"]<50 for r in sel),4),
      "pu_pct":round(statistics.mean(r["la"]>=50 for r in sel),4),
      "ev":round(statistics.mean(r["ev"] for r in sel if r["ev"] is not None),2)
        if any(r["ev"] is not None for r in sel) else None,
      "hard_hit_pct":round(statistics.mean(r["ev"]>=95 for r in sel if r["ev"] is not None),4)
        if any(r["ev"] is not None for r in sel) else None,
      "barrel_pct":round(statistics.mean(r["barrel"] for r in sel),4),
      "xwoba":round(statistics.mean(xw),3) if xw else None,
      "hit_rate":round(statistics.mean(r["hit"] for r in sel),4),
      "hr_rate":round(statistics.mean(r["hr"] for r in sel),4),
      "velo":round(statistics.mean(r["velo"] for r in sel if r["velo"] is not None),1)
        if any(r["velo"] is not None for r in sel) else None}
def main():
    rows=[]; excluded=Counter(); dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                la=num(r["launch_angle"]); pt=r["pitch_type"]
                if la is None: excluded["sin_angulo"]+=1; continue
                if pt not in FAMILY: excluded[f"pitch_{pt or 'vacio'}"]+=1; continue
                e=r["events"]
                rows.append({"pitcher":r["pitcher"],"date":r["game_date"],
                  "pitch_type":pt,"family":FAMILY[pt],"stand":r["stand"],
                  "la":la,"ev":num(r["launch_speed"]),"velo":num(r["release_speed"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "barrel":1 if r["launch_speed_angle"]=="6" else 0,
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
    by_type.sort(key=lambda r:-r["la_mean"])
    by_family=[{"group":fam,**with_share([r for r in rows if r["family"]==fam])}
               for fam in ("Recta","Rompiente","Cambio")]
    by_stand=[]
    for stand in ("R","L"):
        for fam in ("Recta","Rompiente","Cambio"):
            sel=[r for r in rows if r["stand"]==stand and r["family"]==fam]
            if sel: by_stand.append({"group":f"{'Derecho' if stand=='R' else 'Zurdo'} · {fam}",
                                     **with_share(sel)})
    # persistencia: ángulo medio permitido por lanzador, split-half cronológico
    by_pitcher=defaultdict(list)
    for r in rows: by_pitcher[r["pitcher"]].append(r)
    halves=[]
    for pid,sel in by_pitcher.items():
        if len(sel)>=300:
            h=len(sel)//2; a,b=sel[:h],sel[h:]
            halves.append({"la_1":statistics.mean(r["la"] for r in a),
                           "la_2":statistics.mean(r["la"] for r in b),
                           "sweet_1":statistics.mean(8<=r["la"]<=32 for r in a),
                           "sweet_2":statistics.mean(8<=r["la"]<=32 for r in b)})
    overall=with_share(rows)
    out={"meta":{"source":"Statcast / Baseball Savant, caché BIP 2026 (solo bolas en juego)",
      "bip":total,"date_min":min(dates),"date_max":max(dates),"excluded":dict(excluded),
      "overall":overall,
      "persistence":{"pitchers":len(halves),
        "la_r":corr([(h["la_1"],h["la_2"]) for h in halves]),
        "sweet_r":corr([(h["sweet_1"],h["sweet_2"]) for h in halves])},
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): sin whiff/K/BB, el ángulo inducido no captura los swings fallados. Sin plate_x/plate_z en caché: jonrón por ubicación imposible, pivote declarado. Cortes de ángulo editoriales; sweet spot 8-32°. Clasificación pitch_type de Statcast.",
      "method":"BIP 2026 sin sac_bunt con launch_angle y pitch_type en familia; ángulo medio/mediano, sweet spot 8-32°, bandas <10/10-25/25-50/50+, EV/hard-hit/barrel/xwOBA/hit/HR por BIP; familia x mano; persistencia split-half por lanzador 300+ BIP."},
      "by_type":by_type,"by_family":by_family,"by_stand_family":by_stand}
    dest=REPO/"docs/data/mlb_launch_angle_pitch.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,min(dates),max(dates),dict(excluded),overall)
    for r in by_type: print(r)
    print(by_family); print(by_stand); print(out["meta"]["persistence"])
    print("->",dest)
if __name__=="__main__": main()
