#!/usr/bin/env python3
"""
Scramble del QB contra carrera diseñada — NFL 2021-2026.

Datos: nflverse pbp (CC-BY 4.0), EPA modelo nflfastR. 2026 en curso
(semanas 1-14 en caché).

Verificación de campos: pbp trae qb_scramble (0/1), play_type,
rusher_player_id/name, qb_dropback, passer_player_name, down/ydstogo,
yardline_100, shotgun, epa, success, first_down, touchdown, fumble.
Posición del corredor vía players.csv (gsis_id): scramble es QB en la
práctica (se cuenta el residuo no-QB). «Diseñada QB» = carrera sin
scramble con corredor QB (incluye sneak: se declara y se separa el
corto/goal-line); «diseñada no-QB» = resto (RB/WR/TE). Los snaps
abortados (desc con «Aborted», 554 carreras) se excluyen: no son
carrera diseñada y contaminaban el grupo QB con fumbles de snap. NO hay campo de
intención: scramble es etiqueta de la fuente sobre jugada rota, con
selección enorme (cobertura, presión, espacio) — el residuo ajusta
solo down x distancia x zona, no la causa del scramble.

Método (propio, declarado)
--------------------------
- REG, play_type=run, sin kneel/spike, EPA presente. Tres grupos.
- EPA/yardas/éxito/1er down/TD/fumble crudos y residuo contra celda
  down x banda de distancia x zona (propia/medio/roja) de TODAS las
  carreras. Cortes por down, distancia, shotgun y situación neutral.
- QBs 50+ scrambles: EPA scramble, cuota scramble por dropback
  (denominador qb_dropback del pasador) y EPA diseñada QB.
- Persistencia anual: cuota scramble (200+ dropbacks) y EPA scramble
  (30+ scrambles) año a año.
Límites: selección de jugada rota; EPA nflfastR; 2026 incompleto.
Uso: python3 nfl/src/nfl_qb_scramble.py
Salida: docs/data/nfl_qb_scramble.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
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
def dist_band(d): return "1-3" if d<=3 else "4-6" if d<=6 else "7-9" if d<=9 else "10+"
def zone(y): return "roja" if y<=20 else "medio" if y<=50 else "propia"
def summ(sel):
    n=len(sel)
    return {"n":n,"epa":round(statistics.mean(r["epa"] for r in sel),3),
      "resid_epa":round(statistics.mean(r["resid"] for r in sel),3),
      "yards":round(statistics.mean(r["yards"] for r in sel),2),
      "yards_median":round(statistics.median(r["yards"] for r in sel),1),
      "success_pct":round(statistics.mean(r["success"] for r in sel),4),
      "first_down_pct":round(statistics.mean(r["first_down"] for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4),
      "fumble_pct":round(statistics.mean(r["fumble"] for r in sel),4),
      "explosive10_pct":round(statistics.mean(r["yards"]>=10 for r in sel),4),
      "negative_pct":round(statistics.mean(r["yards"]<0 for r in sel),4)}
def main():
    position={}
    for r in csv.DictReader(open(CACHE/"players.csv",encoding="utf-8")):
        position[r["gsis_id"]]=r["position"]
    rows=[]; excluded=Counter(); dropbacks=Counter(); scramble_non_qb=0
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"]!="REG": continue
                if fnum(r.get("qb_dropback")) and r.get("passer_player_name"):
                    dropbacks[(r["passer_player_name"],year)]+=1
                if r["play_type"]!="run":
                    if fnum(r.get("qb_scramble")): excluded["scramble_no_run"]+=1
                    continue
                if fnum(r.get("qb_kneel")) or fnum(r.get("qb_spike")):
                    excluded["kneel_spike"]+=1; continue
                if "Aborted" in (r.get("desc") or ""):
                    excluded["snap_abortado"]+=1; continue
                epa,down,dist,yl=(fnum(r["epa"]),fnum(r["down"]),
                                  fnum(r["ydstogo"]),fnum(r["yardline_100"]))
                if None in (epa,down,dist,yl):
                    excluded["sin_epa_down_dist_zona"]+=1; continue
                scramble=bool(fnum(r.get("qb_scramble")))
                pos=position.get(r["rusher_player_id"],"")
                if scramble and pos!="QB": scramble_non_qb+=1
                group=("Scramble QB" if scramble else
                       "Diseñada QB (incl. sneak)" if pos=="QB" else "Diseñada no-QB")
                rows.append({"year":year,"group":group,"team":r["posteam"],
                  "rusher":r["rusher_player_name"],"down":int(down),"dist":int(dist),
                  "yl":yl,"epa":epa,"yards":fnum(r["rushing_yards"]) or 0.0,
                  "success":bool(fnum(r.get("success"))),
                  "first_down":bool(fnum(r.get("first_down"))),
                  "td":bool(fnum(r.get("touchdown"))),
                  "fumble":bool(fnum(r.get("fumble_lost")) or fnum(r.get("fumble"))),
                  "shotgun":bool(fnum(r.get("shotgun"))),
                  "score_diff":fnum(r["score_differential"]) or 0,
                  "game_sec":fnum(r["game_seconds_remaining"]) or 0})
    cells=defaultdict(list)
    for r in rows: cells[(r["down"],dist_band(r["dist"]),zone(r["yl"]))].append(r["epa"])
    cell_mean={k:statistics.mean(v) for k,v in cells.items()}
    for r in rows:
        r["resid"]=r["epa"]-cell_mean[(r["down"],dist_band(r["dist"]),zone(r["yl"]))]
    groups=[{"group":g,**summ([r for r in rows if r["group"]==g])}
            for g in ("Scramble QB","Diseñada QB (incl. sneak)","Diseñada no-QB")]
    def cut(label,pred):
        out=[]
        for g in ("Scramble QB","Diseñada QB (incl. sneak)","Diseñada no-QB"):
            sel=[r for r in rows if r["group"]==g and pred(r)]
            if len(sel)>=30: out.append({"group":f"{label} · {g}","cut":label,"kind":g,**summ(sel)})
        return out
    by_down=[]; 
    for d in (1,2,3,4): by_down+=cut(f"Down {d}",lambda r,d=d:r["down"]==d)
    by_dist=[]
    for lab,pred in (("1-3 yardas",lambda r:r["dist"]<=3),("4-6 yardas",lambda r:4<=r["dist"]<=6),
                     ("7-9 yardas",lambda r:7<=r["dist"]<=9),("10+ yardas",lambda r:r["dist"]>=10)):
        by_dist+=cut(lab,pred)
    neutral=cut("Neutral |dif|≤8, no últimos 2:00",
                lambda r:abs(r["score_diff"])<=8 and r["game_sec"]>120)
    shotgun_cut=cut("Shotgun",lambda r:r["shotgun"])+cut("Bajo centro",lambda r:not r["shotgun"])
    short_qb=cut("Corto/goal-line (dist≤2 o yl≤3)",
                 lambda r:r["dist"]<=2 or r["yl"]<=3)
    # QBs
    qbs=[]
    by_rusher=defaultdict(list)
    for r in rows: by_rusher[r["rusher"]].append(r)
    for name,sel in by_rusher.items():
        scr=[r for r in sel if r["group"]=="Scramble QB"]
        des=[r for r in sel if r["group"].startswith("Diseñada QB")]
        if len(scr)<50: continue
        db=sum(v for (p,y),v in dropbacks.items() if p==name)
        qbs.append({"qb":name,"scrambles":len(scr),"dropbacks":db,
          "scramble_per_dropback_pct":round(len(scr)/db,4) if db else None,
          "scramble_epa":round(statistics.mean(r["epa"] for r in scr),3),
          "scramble_resid_epa":round(statistics.mean(r["resid"] for r in scr),3),
          "scramble_yards":round(statistics.mean(r["yards"] for r in scr),2),
          "designed_qb_n":len(des),
          "designed_qb_epa":round(statistics.mean(r["epa"] for r in des),3) if des else None})
    qbs.sort(key=lambda x:-x["scramble_epa"])
    # persistencia anual
    rate_pairs=[]; epa_pairs=[]
    scr_year=defaultdict(list)
    for r in rows:
        if r["group"]=="Scramble QB": scr_year[(r["rusher"],r["year"])].append(r)
    for (name,year),sel in scr_year.items():
        nxt=scr_year.get((name,year+1),[])
        db,db2=dropbacks.get((name,year),0),dropbacks.get((name,year+1),0)
        if db>=200 and db2>=200:
            rate_pairs.append((len(sel)/db,len(nxt)/db2))
        if len(sel)>=30 and len(nxt)>=30:
            epa_pairs.append((statistics.mean(r["epa"] for r in sel),
                              statistics.mean(r["epa"] for r in nxt)))
    out={"meta":{"source":"nflverse pbp (CC-BY 4.0), EPA nflfastR, REG 2021-2026 (2026 en curso)",
      "runs":len(rows),"excluded":dict(excluded),"scramble_non_qb_rusher":scramble_non_qb,
      "limit_label":"Scramble es etiqueta de jugada rota (selección: cobertura/presión/espacio), no una jugada llamada; residuo solo ajusta down x distancia x zona. Diseñada QB incluye sneak. Sin campo de intención en pbp.",
      "method":"Tres grupos por qb_scramble y posición del corredor (players.csv); residuo EPA vs celda de todas las carreras; cuota scramble por dropback."},
      "groups":groups,"by_down":by_down,"by_distance":by_dist,"neutral":neutral,
      "shotgun":shotgun_cut,"short_qb":short_qb,"qbs":qbs,
      "persistence":{"rate_pairs":len(rate_pairs),"scramble_rate_corr":corr(rate_pairs),
                     "epa_pairs":len(epa_pairs),"scramble_epa_corr":corr(epa_pairs)}}
    dest=REPO/"docs/data/nfl_qb_scramble.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("runs",len(rows),"excluded",dict(excluded),"scr_non_qb",scramble_non_qb)
    print(groups);print(by_down);print(by_dist);print(neutral);print(short_qb)
    print(qbs[:10]);print(out["persistence"]);print("->",dest)
if __name__=="__main__": main()
