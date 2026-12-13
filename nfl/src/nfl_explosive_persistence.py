#!/usr/bin/env python3
"""
Jugadas explosivas NFL: tasa ofensiva/defensiva y persistencia.

Datos: nflverse/nflfastR pbp (CC-BY 4.0), REG 2021-2026; 2026 en curso.

Verificación de campos: play_type pass/run, yards_gained, posteam,
defteam, epa, week, season. No hay flag «explosiva»: se define
declarado pase >=20 yardas ganadas o carrera >=10 (umbral habitual).
yards_gained incluye YAC y castigos aceptados en la jugada; un pase
incompleto profundo no cuenta (ganó 0), así que es explosión
realizada, no intento.

Método (propio, declarado)
--------------------------
- Tasa explosiva ofensiva (posteam) y permitida (defteam) por
  equipo-temporada, total y por pase/carrera.
- Persistencia año->siguiente en temporadas completas 2021-2025
  (2026 parcial se muestra aparte, no entra en pares), quintiles y
  split-half por semanas pares/impares dentro de temporada.
- Peso: % de yardas y de EPA ofensivo que viene de explosivas;
  EPA medio explosiva contra no explosiva.
Límites: umbral declarado; selección de calendario/rivales sin
ajustar; EPA nflfastR; 2026 incompleto a la fecha de corte.
Uso: python3 nfl/src/nfl_explosive_persistence.py
Salida: docs/data/nfl_explosive.json · Solo biblioteca estándar.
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
def main():
    rows=[]; excluded=Counter()
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"]!="REG": continue
                if r["play_type"] not in ("pass","run"):
                    excluded["no_pass_run"]+=1; continue
                yg=fnum(r["yards_gained"]); epa=fnum(r["epa"])
                if yg is None or not r["posteam"] or not r["defteam"]:
                    excluded["sin_yardas_equipo"]+=1; continue
                expl=(r["play_type"]=="pass" and yg>=20) or \
                     (r["play_type"]=="run" and yg>=10)
                rows.append({"season":year,"week":int(fnum(r["week"]) or 0),
                  "off":r["posteam"],"def":r["defteam"],"type":r["play_type"],
                  "yg":yg,"epa":epa,"expl":expl})
    total=len(rows); expl=[r for r in rows if r["expl"]]
    def rate(sel): return round(statistics.mean(r["expl"] for r in sel),4) if sel else None
    league=[]
    for year in YEARS:
        sel=[r for r in rows if r["season"]==year]
        league.append({"group":str(year),"n":len(sel),
          "explosive_rate":rate(sel),
          "pass_rate":rate([r for r in sel if r["type"]=="pass"]),
          "run_rate":rate([r for r in sel if r["type"]=="run"]),
          })
    kinds=[]
    for label,sel in (("Pase explosivo (20+)",[r for r in expl if r["type"]=="pass"]),
                      ("Carrera explosiva (10+)",[r for r in expl if r["type"]=="run"]),
                      ("Pase no explosivo",[r for r in rows if r["type"]=="pass" and not r["expl"]]),
                      ("Carrera no explosiva",[r for r in rows if r["type"]=="run" and not r["expl"]])):
        epas=[r["epa"] for r in sel if r["epa"] is not None]
        kinds.append({"group":label,"n":len(sel),"share":round(len(sel)/total,4),
          "yards_mean":round(statistics.mean(r["yg"] for r in sel),2),
          "epa_mean":round(statistics.mean(epas),3) if epas else None})
    pos_yards=sum(r["yg"] for r in rows if r["yg"]>0)
    expl_yards=sum(r["yg"] for r in expl)
    epa_pos=sum(r["epa"] for r in rows if r["epa"] is not None and r["epa"]>0)
    epa_expl=sum(r["epa"] for r in expl if r["epa"] is not None)
    # equipo-temporada
    def team_seasons(years):
        out=[]
        teams=sorted(set(r["off"] for r in rows))
        for year in years:
            for team in teams:
                off=[r for r in rows if r["season"]==year and r["off"]==team]
                de=[r for r in rows if r["season"]==year and r["def"]==team]
                if len(off)<200: continue
                out.append({"team":team,"season":year,"plays":len(off),
                  "off_rate":rate(off),"def_rate_allowed":rate(de),
                  "off_pass_rate":rate([r for r in off if r["type"]=="pass"]),
                  "off_run_rate":rate([r for r in off if r["type"]=="run"]),
                  "def_pass_rate_allowed":rate([r for r in de if r["type"]=="pass"]),
                  "def_run_rate_allowed":rate([r for r in de if r["type"]=="run"]),
                  "net_rate":round(rate(off)-rate(de),4)})
        return out
    ts_complete=team_seasons(range(2021,2026))
    ts_2026=team_seasons([2026])
    idx={(t["team"],t["season"]):t for t in ts_complete}
    pairs=[(t,idx[(t["team"],t["season"]+1)]) for t in ts_complete
           if (t["team"],t["season"]+1) in idx]
    persist={"pairs":len(pairs),
      "off_r":corr([(x["off_rate"],y["off_rate"]) for x,y in pairs]),
      "def_r":corr([(x["def_rate_allowed"],y["def_rate_allowed"]) for x,y in pairs]),
      "off_pass_r":corr([(x["off_pass_rate"],y["off_pass_rate"]) for x,y in pairs]),
      "off_run_r":corr([(x["off_run_rate"],y["off_run_rate"]) for x,y in pairs]),
      "def_pass_r":corr([(x["def_pass_rate_allowed"],y["def_pass_rate_allowed"]) for x,y in pairs]),
      "def_run_r":corr([(x["def_run_rate_allowed"],y["def_run_rate_allowed"]) for x,y in pairs]),
      "net_r":corr([(x["net_rate"],y["net_rate"]) for x,y in pairs])}
    def quintiles(key,reverse=False):
        ordered=sorted(ts_complete,key=lambda t:t[key],reverse=reverse); out=[]
        n=len(ordered)
        for q in range(5):
            sel=ordered[q*n//5:(q+1)*n//5]
            nxt=[idx[(t["team"],t["season"]+1)] for t in sel
                 if (t["team"],t["season"]+1) in idx]
            out.append({"group":f"Q{q+1}","n":len(sel),
              "rate":round(statistics.mean(t[key] for t in sel),4),
              "next_rate":round(statistics.mean(t[key] for t in nxt),4) if nxt else None,
              "next_n":len(nxt)})
        return out
    # split-half semanas pares/impares, temporadas completas
    def split_half(side):
        pairs=[]
        for year in range(2021,2026):
            for team in sorted(set(r["off"] for r in rows)):
                key="off" if side=="off" else "def"
                a=[r for r in rows if r["season"]==year and r[key]==team and r["week"]%2==0]
                b=[r for r in rows if r["season"]==year and r[key]==team and r["week"]%2==1]
                if len(a)>=200 and len(b)>=200: pairs.append((rate(a),rate(b)))
        return {"pairs":len(pairs),"r":corr(pairs)}
    weeks_2026=sorted(set(r["week"] for r in rows if r["season"]==2026))
    ts_2026_sorted=sorted(ts_2026,key=lambda t:-t["off_rate"])
    best_off=sorted(ts_complete,key=lambda t:-t["off_rate"])[:12]
    best_def=sorted(ts_complete,key=lambda t:t["def_rate_allowed"])[:12]
    out={"meta":{"source":"nflverse/nflfastR play-by-play (CC-BY 4.0), REG 2021-2026",
      "plays":total,"explosive":len(expl),
      "explosive_rate":round(len(expl)/total,4),
      "pass_explosive":sum(1 for r in expl if r["type"]=="pass"),
      "run_explosive":sum(1 for r in expl if r["type"]=="run"),
      "yards_share_positive":round(expl_yards/pos_yards,4) if pos_yards else None,
      "epa_share_of_positive":round(epa_expl/epa_pos,4) if epa_pos else None,
      "excluded":dict(excluded),"weeks_2026":weeks_2026,
      "persistence":persist,
      "split_half_off":split_half("off"),"split_half_def":split_half("def"),
      "limit_label":"Umbral declarado (pase 20+, carrera 10+ yardas ganadas): explosión realizada, no intento — el pase profundo incompleto no cuenta. Sin ajuste por rival/calendario ni por guion de partido. Persistencia solo en temporadas completas 2021-2025; 2026 va parcial y aparte. EPA de nflfastR.",
      "method":"Tasa explosiva ofensiva y permitida por equipo-temporada (total/pase/carrera), persistencia año->siguiente y split-half por paridad de semana, quintiles, peso en yardas/EPA y tabla 2026 parcial."},
      "league_by_year":league,"kinds":kinds,
      "quintiles_off":quintiles("off_rate"),
      "quintiles_def":quintiles("def_rate_allowed",reverse=True),
      "teams_2026":ts_2026_sorted,
      "best_offense_seasons":best_off,"best_defense_seasons":best_def}
    dest=REPO/"docs/data/nfl_explosive.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("plays",total,"expl",len(expl),round(len(expl)/total,4),dict(excluded))
    print(league);print(kinds)
    print("yards share",out["meta"]["yards_share_positive"],"epa share pos",out["meta"]["epa_share_of_positive"])
    print(persist);print(out["meta"]["split_half_off"],out["meta"]["split_half_def"])
    print(out["quintiles_off"]);print(out["quintiles_def"])
    print("2026 weeks",weeks_2026);print(ts_2026_sorted[:6]);print(ts_2026_sorted[-4:])
    print(best_off[:5]);print(best_def[:5])
    print("->",dest)
if __name__=="__main__": main()
