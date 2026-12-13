#!/usr/bin/env python3
"""
Tercer down por distancia: curva de conversión y residuos — NFL.

Datos: nflverse pbp (CC-BY 4.0), EPA modelo nflfastR. 2026 en curso
(semanas 1-14 en caché).

Verificación de campos: pbp trae down/ydstogo/first_down/touchdown/
play_type/pass_attempt/rush_attempt/qb_spike/qb_kneel/epa/posteam/
passer_player_name. Conversión = first_down o touchdown en la jugada
(el TD en 3º convierte la serie aunque no marque first_down).
Spikes/kneels excluidos y contados. QB = passer_player_name en pase
(scrambles sin pasador quedan fuera del corte QB, declarado).

Método (propio, declarado)
--------------------------
- REG 2021-2026, 3er down, play_type pass/run sin spike/kneel.
- Curva por distancia exacta 1-14 y 15+: conversión %, EPA, cuota pase.
- Bandas 1 / 2 / 3-4 / 5-6 / 7-9 / 10+ x pase-carrera: conversión y
  EPA (la selección de jugada confunde: se declara, no es causal).
- Residuos: conversión observada menos esperada por la curva de
  distancia (celda exacta, 15+ agrupada), por 100 jugadas, encogidos
  n/(n+100). QB 200+ pases en 3º; equipo 2021-2026; equipo-temporada
  80+ y persistencia entre temporadas consecutivas.
Límites: residuo ajusta solo distancia (no rival, campo, marcador ni
receptores); 2026 incompleto; asociación, no causalidad.
Uso: python3 nfl/src/nfl_third_down_distance.py
Salida: docs/data/nfl_third_down.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
BANDS=[(1,1,"3º y 1"),(2,2,"3º y 2"),(3,4,"3º y 3–4"),(5,6,"3º y 5–6"),
       (7,9,"3º y 7–9"),(10,99,"3º y 10+")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def summ(sel):
    n=len(sel)
    return {"n":n,"conv_pct":round(statistics.mean(r["conv"] for r in sel),4),
      "epa":round(statistics.mean(r["epa"] for r in sel),3),
      "pass_share":round(statistics.mean(r["play"]=="pass" for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4),
      "to_pct":round(statistics.mean(r["to"] for r in sel),4)}
def main():
    rows=[]; excluded=Counter()
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"]!="REG" or r["down"]!="3": continue
                if r["play_type"] not in ("pass","run"):
                    excluded[f"play_type_{r['play_type']}"]+=1; continue
                if fnum(r.get("qb_spike")) or fnum(r.get("qb_kneel")):
                    excluded["spike_kneel"]+=1; continue
                d=fnum(r["ydstogo"]); epa=fnum(r["epa"])
                if d is None or epa is None: excluded["sin_distancia_epa"]+=1; continue
                rows.append({"year":year,"dist":int(d),"play":r["play_type"],
                  "conv":bool(fnum(r["first_down"]) or fnum(r["touchdown"])),
                  "td":bool(fnum(r["touchdown"])),
                  "to":bool(fnum(r.get("interception")) or fnum(r.get("fumble_lost"))),
                  "epa":epa,"team":r["posteam"],"qb":r["passer_player_name"] or None})
    curve=[]
    for d in list(range(1,15))+[15]:
        sel=[r for r in rows if (r["dist"]==d if d<15 else r["dist"]>=15)]
        curve.append({"group":f"3º y {d}" if d<15 else "3º y 15+","dist":d,**summ(sel)})
    expected={c["dist"]:c["conv_pct"] for c in curve}
    for r in rows: r["exp"]=expected[min(r["dist"],15)]
    bands=[]
    for lo,hi,label in BANDS:
        for play,plabel in (("pass","pase"),("run","carrera")):
            sel=[r for r in rows if lo<=r["dist"]<=hi and r["play"]==play]
            bands.append({"group":f"{label} · {plabel}","band":label,"play":plabel,**summ(sel)})
    def residuals(key,min_n,label_key):
        groups=defaultdict(list)
        for r in rows:
            if r[key]: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if len(sel)<min_n: continue
            obs=statistics.mean(r["conv"] for r in sel)
            exp=statistics.mean(r["exp"] for r in sel)
            resid=100*(obs-exp)
            out.append({label_key:name,"n":len(sel),
              "conv_pct":round(obs,4),"expected_pct":round(exp,4),
              "resid_per100":round(resid,2),
              "resid_shrunk":round(resid*len(sel)/(len(sel)+100),2),
              "epa":round(statistics.mean(r["epa"] for r in sel),3),
              "avg_dist":round(statistics.mean(r["dist"] for r in sel),2)})
        out.sort(key=lambda x:-x["resid_shrunk"])
        return out
    qbs=residuals("qb",200,"qb"); teams=residuals("team",300,"team")
    # equipo-temporada persistencia
    ts=defaultdict(list)
    for r in rows: ts[(r["team"],r["year"])].append(r)
    def resid_of(sel):
        return 100*(statistics.mean(r["conv"] for r in sel)-statistics.mean(r["exp"] for r in sel))
    pairs=[]
    for (team,year),sel in ts.items():
        nxt=ts.get((team,year+1),[])
        if len(sel)>=80 and len(nxt)>=80: pairs.append((resid_of(sel),resid_of(nxt)))
    by_year=[{"group":str(y),**summ([r for r in rows if r["year"]==y])} for y in YEARS]
    out={"meta":{"source":"nflverse pbp CC-BY 4.0, REG 2021-2026 (2026 semanas 1-14 en caché); EPA nflfastR",
      "plays":len(rows),"excluded":dict(excluded),
      "limit_label":"Residuo ajusta solo distancia exacta (15+ agrupada): no rival/campo/marcador; QB solo pases con passer (scrambles fuera); pase vs carrera con selección situacional; 2026 incompleto.",
      "method":"Curva 1-14/15+; bandas x pase-carrera; residuos obs-esperado por distancia encogidos n/(n+100); QB 200+, equipo 300+."},
      "curve":curve,"bands":bands,"by_year":by_year,"qbs":qbs,"teams":teams,
      "team_season_persistence":{"pairs":len(pairs),"resid_corr":corr(pairs)}}
    dest=REPO/"docs/data/nfl_third_down.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("plays",len(rows),"excluded",dict(excluded));print(curve);print(bands)
    print("QB top",qbs[:6]);print("QB bottom",qbs[-6:])
    print("teams",teams[:5],teams[-5:]);print(out["team_season_persistence"]);print("->",dest)
if __name__=="__main__": main()
