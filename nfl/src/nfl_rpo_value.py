#!/usr/bin/env python3
"""
RPO (run-pass option) FTN: valor y mezcla — NFL 2022-2026.

Datos: nflverse pbp + FTN charting (CC-BY 4.0), EPA modelo nflfastR.
2026 en curso (semanas 1-14 en caché); FTN empieza en 2022.

Verificación de campos: FTN trae is_rpo (TRUE ~4-5% de jugadas
charted), is_play_action, is_screen_pass, is_motion, qb_location,
n_offense_backfield y n_defense_box, unidos por
(nflverse_game_id, nflverse_play_id). La formación shotgun/under
center ya es la pieza de formaciones; aquí el objeto es la etiqueta
RPO de FTN. NO hay personnel/shift ni la lectura del QB: «RPO» es
juicio de charting, y run/pass es el desenlace, no la opción leída.
El residuo ajusta down x distancia x zona, no la defensa enfrentada.

Método (propio, declarado)
--------------------------
- REG, play_type run/pass con EPA y FTN, sin kneel/spike/aborted.
  Cuatro grupos: RPO carrera, RPO pase, no-RPO carrera, no-RPO pase;
  EPA crudo y residuo contra celda down x banda distancia x zona de
  todas las jugadas del universo FTN.
- Cortes por down, qb_location, caja defensiva (n_defense_box),
  año y solape con play-action/motion/screen; equipos (cuota RPO,
  mezcla run/pass, EPA) y persistencia anual de cuota por equipo.
Límites: etiqueta FTN; selección (RPO se llama en situaciones
favorables); EPA nflfastR; 2026 incompleto.
Uso: python3 nfl/src/nfl_rpo_value.py
Salida: docs/data/nfl_rpo.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2022,2027))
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
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share":round(n/total,4),
      "epa":round(statistics.mean(r["epa"] for r in sel),3),
      "resid_epa":round(statistics.mean(r["resid"] for r in sel),3),
      "yards":round(statistics.mean(r["yards"] for r in sel),2),
      "success_pct":round(statistics.mean(r["success"] for r in sel),4),
      "first_down_pct":round(statistics.mean(r["first_down"] for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4),
      "int_pct":round(statistics.mean(r["int"] for r in sel),4),
      "fumble_pct":round(statistics.mean(r["fumble"] for r in sel),4),
      "explosive_pct":round(statistics.mean(r["yards"]>=15 for r in sel),4),
      "negative_pct":round(statistics.mean(r["yards"]<0 for r in sel),4)}
def main():
    ftn={}
    for year in YEARS:
        for r in csv.DictReader(open(CACHE/f"ftn_charting_{year}.csv",encoding="utf-8")):
            ftn[(r["nflverse_game_id"],r["nflverse_play_id"])]=r
    rows=[]; excluded=Counter()
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"]!="REG" or r["play_type"] not in ("run","pass"): continue
                if fnum(r.get("qb_kneel")) or fnum(r.get("qb_spike")):
                    excluded["kneel_spike"]+=1; continue
                if "Aborted" in (r.get("desc") or ""):
                    excluded["snap_abortado"]+=1; continue
                fr=ftn.get((r["game_id"],r["play_id"]))
                if not fr: excluded["sin_ftn"]+=1; continue
                epa,down,dist,yl=(fnum(r["epa"]),fnum(r["down"]),
                                  fnum(r["ydstogo"]),fnum(r["yardline_100"]))
                if None in (epa,down,dist,yl):
                    excluded["sin_epa_down_dist_zona"]+=1; continue
                rows.append({"year":year,"team":r["posteam"],"epa":epa,
                  "down":int(down),"cell":(int(down),dist_band(dist),zone(yl)),
                  "play":r["play_type"],"rpo":fr.get("is_rpo")=="TRUE",
                  "play_action":fr.get("is_play_action")=="TRUE",
                  "motion":fr.get("is_motion")=="TRUE",
                  "screen":fr.get("is_screen_pass")=="TRUE",
                  "qb_location":fr.get("qb_location") or "Sin dato",
                  "box":fnum(fr.get("n_defense_box")),
                  "backfield":fnum(fr.get("n_offense_backfield")),
                  "yards":fnum(r["yards_gained"]) or 0.0,
                  "success":bool(fnum(r["success"])),
                  "first_down":bool(fnum(r["first_down"])),
                  "td":bool(fnum(r["touchdown"])),
                  "int":bool(fnum(r["interception"])),
                  "fumble":bool(fnum(r["fumble"]))})
    total=len(rows)
    by_cell=defaultdict(list)
    for r in rows: by_cell[r["cell"]].append(r["epa"])
    cell_epa={c:statistics.mean(v) for c,v in by_cell.items()}
    for r in rows: r["resid"]=r["epa"]-cell_epa[r["cell"]]
    rpo=[r for r in rows if r["rpo"]]
    groups=[{"group":label,**summ(sel,total)} for label,sel in (
      ("RPO · carrera",[r for r in rpo if r["play"]=="run"]),
      ("RPO · pase",[r for r in rpo if r["play"]=="pass"]),
      ("No RPO · carrera",[r for r in rows if not r["rpo"] and r["play"]=="run"]),
      ("No RPO · pase",[r for r in rows if not r["rpo"] and r["play"]=="pass"]))]
    by_down=[]
    for d in (1,2,3,4):
        sel=[r for r in rpo if r["down"]==d]; all_d=[r for r in rows if r["down"]==d]
        if sel: by_down.append({"group":f"{d}º down · RPO",
          "rpo_share_down":round(len(sel)/len(all_d),4),
          "run_share":round(statistics.mean(r["play"]=="run" for r in sel),4),
          **summ(sel,total)})
    def cut_rpo(key,min_n=100):
        by=defaultdict(list)
        for r in rpo: by[r[key]].append(r)
        return [{"group":str(k),**summ(v,total),
                 "run_share":round(statistics.mean(x["play"]=="run" for x in v),4)}
                for k,v in sorted(by.items(),key=lambda kv:-len(kv[1])) if len(v)>=min_n]
    box_bands=[]
    for lo,hi,label in ((0,6,"Caja <=5"),(6,7,"Caja 6"),(7,8,"Caja 7"),(8,99,"Caja 8+")):
        sel=[r for r in rpo if r["box"] is not None and lo<=r["box"]<hi]
        all_sel=[r for r in rows if r["box"] is not None and lo<=r["box"]<hi]
        if sel: box_bands.append({"group":label,
          "rpo_share":round(len(sel)/len(all_sel),4) if all_sel else None,
          "run_share":round(statistics.mean(r["play"]=="run" for r in sel),4),
          **summ(sel,total)})
    overlap=[]
    for label,key in (("RPO + play-action","play_action"),("RPO + motion","motion"),
                      ("RPO + screen","screen")):
        sel=[r for r in rpo if r[key]]
        if sel: overlap.append({"group":label,**summ(sel,total)})
    overlap.append({"group":"RPO sin play-action/motion/screen",
      **summ([r for r in rpo if not(r["play_action"] or r["motion"] or r["screen"])],total)})
    by_year=[]
    for y in YEARS:
        sel=[r for r in rpo if r["year"]==y]; all_y=[r for r in rows if r["year"]==y]
        by_year.append({"group":str(y),"rpo_share":round(len(sel)/len(all_y),4),
          "run_share":round(statistics.mean(r["play"]=="run" for r in sel),4),
          **summ(sel,total)})
    teams=[]
    for team in sorted(set(r["team"] for r in rows)):
        sel=[r for r in rpo if r["team"]==team]; all_t=[r for r in rows if r["team"]==team]
        if len(sel)<100: continue
        teams.append({"team":team,"n_rpo":len(sel),"plays":len(all_t),
          "rpo_share":round(len(sel)/len(all_t),4),
          "run_share":round(statistics.mean(r["play"]=="run" for r in sel),4),
          "epa":round(statistics.mean(r["epa"] for r in sel),3),
          "resid_epa":round(statistics.mean(r["resid"] for r in sel),3),
          "success_pct":round(statistics.mean(r["success"] for r in sel),4)})
    teams.sort(key=lambda x:-x["rpo_share"])
    ty={}
    for team in set(r["team"] for r in rows):
        for y in YEARS:
            all_t=[r for r in rows if r["team"]==team and r["year"]==y]
            if len(all_t)>=500:
                ty[(team,y)]=sum(r["rpo"] for r in all_t)/len(all_t)
    pairs=[(v,ty[(t,y+1)]) for (t,y),v in ty.items() if (t,y+1) in ty]
    out={"meta":{"source":"nflverse pbp + FTN charting (CC-BY 4.0), REG 2022-2026 (2026 semanas 1-14)",
      "plays":total,"rpo":len(rpo),"rpo_share":round(len(rpo)/total,4),
      "rpo_run_share":round(statistics.mean(r["play"]=="run" for r in rpo),4),
      "excluded":dict(excluded),"team_share_persistence_r":corr(pairs),
      "persistence_pairs":len(pairs),
      "qb_location_values":dict(Counter(r["qb_location"] for r in rpo)),
      "limit_label":"is_rpo es etiqueta de charting FTN (2022+), no la lectura del QB; run/pass es desenlace. Residuo solo down x distancia x zona: la selección de cuándo se llama RPO no se ajusta. Sin personnel/shift. EPA nflfastR; 2026 incompleto.",
      "method":"Universo FTN run/pass REG; 4 grupos RPO x desenlace, residuo por celda, cortes down/qb_location/caja/año/solapes, equipos y persistencia de cuota."},
      "groups":groups,"by_down":by_down,"by_qb_location":cut_rpo("qb_location"),
      "box_bands":box_bands,"overlap":overlap,"by_year":by_year,"teams":teams}
    dest=REPO/"docs/data/nfl_rpo.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("plays",total,"rpo",len(rpo),out["meta"]["rpo_share"],dict(excluded))
    print(groups);print(by_down);print(out["by_qb_location"]);print(box_bands)
    print(overlap);print(by_year);print(teams[:8]);print(teams[-5:])
    print("persist",out["meta"]["team_share_persistence_r"],len(pairs));print("->",dest)
if __name__=="__main__": main()
