#!/usr/bin/env python3
"""
Timeouts NFL: uso y valor proxy de la jugada siguiente — 2021-2026.

Datos: nflverse/nflfastR pbp (CC-BY 4.0), REG; 2026 en curso.

Verificación de campos: timeout/timeout_team presentes; el timeout
pedido es fila no_play «Timeout #n by TEAM» (posteam vacío), mientras
que el timeout perdido por challenge fallido va pegado a la jugada
(pass/run con desc «challenged»): se excluye del análisis de uso y se
cuenta aparte. home_wp permite WP del que pide; la jugada siguiente
da posteam/EPA/down/distancia/zona. NO hay contrafactual: nadie
observa el mismo reloj sin timeout.

Método (propio, declarado) — proxy, no valor causal
---------------------------------------------------
- Uso: cuarto, reloj de mitad (<=2:00, 2-5, 5+), marcador del que
  pide (desde la jugada previa), rol en la jugada siguiente
  (ofensiva/defensiva/especiales) y timeouts no usados por mitad.
- Valor proxy: EPA de la jugada siguiente firmado para quien pide
  (ofensiva: +EPA; defensiva: -EPA rival) y residuo contra celda
  down x distancia x zona de todas las jugadas run/pass REG.
- Icing: timeout defensivo justo antes de FG: acierto por distancia
  contra FG sin timeout previo inmediato (selección declarada).
Límites: selección brutal (se pide perdiendo y sin reloj); residuo
solo down/distancia/zona; EPA/WP nflfastR; 2026 incompleto.
Uso: python3 nfl/src/nfl_timeout_value.py
Salida: docs/data/nfl_timeouts.json · Solo biblioteca estándar.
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
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    scr=[r for r in sel if r["next_epa_signed"] is not None]
    res=[r for r in sel if r["next_resid_signed"] is not None]
    return {"n":n,"share":round(n/total,4),
      "caller_wp":round(statistics.mean(r["caller_wp"] for r in sel
        if r["caller_wp"] is not None),3),
      "next_epa_signed":round(statistics.mean(r["next_epa_signed"] for r in scr),3) if scr else None,
      "next_resid_signed":round(statistics.mean(r["next_resid_signed"] for r in res),3) if res else None,
      "next_scrimmage_n":len(scr)}
def main():
    timeouts=[]; fg_rows=[]; cell_epa_raw=defaultdict(list)
    challenge_timeouts=0; games=set(); used=defaultdict(int)  # (game,team,half)->n
    team_games=Counter(); winners={}; game_teams={}
    for year in YEARS:
        by_game=defaultdict(list)
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"]!="REG": continue
                by_game[r["game_id"]].append(r)
                if r["play_type"] in ("run","pass"):
                    epa,down,dist,yl=(fnum(r["epa"]),fnum(r["down"]),
                                      fnum(r["ydstogo"]),fnum(r["yardline_100"]))
                    if None not in (epa,down,dist,yl) and not fnum(r.get("qb_kneel")) \
                       and not fnum(r.get("qb_spike")):
                        cell_epa_raw[(int(down),dist_band(dist),zone(yl))].append(epa)
        cell_epa={c:statistics.mean(v) for c,v in cell_epa_raw.items()}
        for gid,plays in by_game.items():
            plays.sort(key=lambda r:fnum(r["play_id"]) or 0)
            games.add(gid)
            home,away=plays[0]["home_team"],plays[0]["away_team"]
            team_games[home]+=1; team_games[away]+=1; game_teams[gid]=(home,away)
            if True:
                for p in reversed(plays):
                    if p.get("posteam") and fnum(p.get("posteam_score_post")) is not None:
                        ps,ds=fnum(p["posteam_score_post"]),fnum(p["defteam_score_post"])
                        winners[gid]=(p["posteam"] if ps>ds else p["defteam"] if ds>ps else None)
                        break
            prev_scr=None
            for i,r in enumerate(plays):
                if r["play_type"] in ("run","pass","punt","field_goal","kickoff","extra_point"):
                    prev_scr=r
                if r.get("timeout")!="1" or not r.get("timeout_team"): continue
                if r["play_type"]!="no_play":
                    challenge_timeouts+=1; continue
                caller=r["timeout_team"]; qtr=int(fnum(r["qtr"]) or 0)
                half=1 if qtr<=2 else 2 if qtr<=4 else 3
                used[(gid,caller,half)]+=1
                nxt=next((p for p in plays[i+1:]
                          if p["play_type"] in ("run","pass","punt","field_goal",
                                                "kickoff","extra_point","qb_kneel","qb_spike")),None)
                # marcador del que pide desde jugada previa con posteam
                score_diff=None
                if prev_scr and prev_scr.get("posteam"):
                    ps,ds=fnum(prev_scr.get("posteam_score")),fnum(prev_scr.get("defteam_score"))
                    if ps is not None and ds is not None:
                        score_diff=(ps-ds) if prev_scr["posteam"]==caller else (ds-ps)
                half_sec=fnum(r.get("half_seconds_remaining"))
                clock=("<=2:00 de mitad" if half_sec is not None and half_sec<=120 else
                       "2:00-5:00" if half_sec is not None and half_sec<=300 else "5:00+")
                role="sin jugada siguiente"
                epa_signed=resid_signed=None
                if nxt:
                    if nxt["play_type"] in ("run","pass"):
                        role="Ofensiva siguiente" if nxt["posteam"]==caller else "Defensiva siguiente"
                        epa=fnum(nxt["epa"]); down=fnum(nxt["down"])
                        dist=fnum(nxt["ydstogo"]); yl=fnum(nxt["yardline_100"])
                        if epa is not None:
                            sign=1 if nxt["posteam"]==caller else -1
                            epa_signed=sign*epa
                            if None not in (down,dist,yl):
                                base=cell_epa.get((int(down),dist_band(dist),zone(yl)))
                                if base is not None: resid_signed=sign*(epa-base)
                    elif nxt["play_type"]=="field_goal":
                        role="Antes de FG rival" if nxt["posteam"]!=caller else "Antes de FG propio"
                    else:
                        role=f"Antes de {nxt['play_type']}"
                hwp=fnum(r.get("home_wp"))
                timeouts.append({"year":year,"game":gid,"caller":caller,"qtr":qtr,
                  "half":half,"clock":clock,"half_sec":half_sec,
                  "score_diff":score_diff,"role":role,
                  "caller_wp":(hwp if caller==home else 1-hwp) if hwp is not None else None,
                  "next_epa_signed":epa_signed,"next_resid_signed":resid_signed,
                  "next_type":nxt["play_type"] if nxt else None})
            # FG con/sin timeout inmediatamente antes
            for i,r in enumerate(plays):
                if r["play_type"]!="field_goal": continue
                dist=fnum(r.get("kick_distance"))
                if dist is None: continue
                prev=plays[i-1] if i else None
                iced=bool(prev and prev.get("timeout")=="1"
                          and prev["play_type"]=="no_play"
                          and prev.get("timeout_team") not in ("",r["posteam"]))
                fg_rows.append({"dist":dist,"made":r.get("field_goal_result")=="made",
                                "iced":iced,"qtr":int(fnum(r["qtr"]) or 0)})
    total=len(timeouts)
    def cut(key,order=None):
        by=defaultdict(list)
        for r in timeouts: by[r[key]].append(r)
        keys=order or sorted(by,key=lambda k:-len(by[k]))
        return [{"group":str(k),**summ(by[k],total)} for k in keys if k in by]
    score_groups=[]
    for lo,hi,label in ((-99,-9,"Pierde por 9+"),(-8,-1,"Pierde por 1-8"),
                        (0,1,"Empate"),(1,8,"Gana por 1-8"),(9,99,"Gana por 9+")):
        sel=[r for r in timeouts if r["score_diff"] is not None and lo<=r["score_diff"]<hi]
        if sel: score_groups.append({"group":label,**summ(sel,total)})
    fg_bands=[]
    for lo,hi,label in ((0,40,"FG <40"),(40,50,"FG 40-49"),(50,99,"FG 50+")):
        for iced,lab in ((True,"con icing"),(False,"sin icing")):
            sel=[r for r in fg_rows if lo<=r["dist"]<hi and r["iced"]==iced]
            if sel: fg_bands.append({"group":f"{label} · {lab}","n":len(sel),
              "made_pct":round(statistics.mean(r["made"] for r in sel),4),
              "dist_mean":round(statistics.mean(r["dist"] for r in sel),1)})
    unused_rows=[]
    for gid,(home,away) in game_teams.items():
        for team in (home,away):
            for half in (1,2):
                u=3-used.get((gid,team,half),0)
                unused_rows.append({"game":gid,"team":team,"half":half,"unused":u,
                                    "won":winners.get(gid)==team})
    unused_groups=[]
    for half in (1,2):
        for u in (0,1,2,3):
            sel=[r for r in unused_rows if r["half"]==half and r["unused"]==u]
            if len(sel)>=30:
                unused_groups.append({"group":f"{'1ª' if half==1 else '2ª'} mitad · {u} sin usar",
                  "n":len(sel),"win_pct":round(statistics.mean(r["won"] for r in sel),4)})
    teams=[]
    for team,ng in team_games.items():
        sel=[r for r in timeouts if r["caller"]==team]
        if not sel: continue
        teams.append({"team":team,"games":ng,"timeouts":len(sel),
          "per_game":round(len(sel)/ng,2),
          "late_share":round(statistics.mean(r["clock"]=="<=2:00 de mitad" for r in sel),4),
          "early_share":round(statistics.mean(r["clock"]=="5:00+" for r in sel),4),
          "next_resid_signed":summ(sel,total)["next_resid_signed"]})
    teams.sort(key=lambda x:-x["per_game"])
    out={"meta":{"source":"nflverse/nflfastR pbp (CC-BY 4.0), REG 2021-2026 (2026 en curso)",
      "games":len(games),"timeouts":total,
      "challenge_timeouts_excluded":challenge_timeouts,
      "fg_attempts":len(fg_rows),"fg_iced":sum(r["iced"] for r in fg_rows),
      "unused_basis":"3 timeouts por equipo y mitad menos los pedidos (no_play); prórroga aparte",
      "limit_label":"Proxy declarado, no valor causal: no hay contrafactual del mismo reloj sin timeout. EPA firmado de la jugada siguiente y residuo down x distancia x zona; selección brutal (se pide perdiendo/sin reloj). Timeout de challenge fallido excluido y contado. Icing = timeout defensivo inmediatamente antes del FG. EPA/WP nflfastR; 2026 incompleto.",
      "method":"Uso por cuarto/reloj/marcador/rol siguiente, EPA firmado y residuo de la jugada siguiente, icing en FG por distancia, no usados por mitad y equipos."},
      "by_quarter":cut("qtr",order=[1,2,3,4,5]),"by_clock":cut("clock",
        order=["<=2:00 de mitad","2:00-5:00","5:00+"]),
      "by_role":cut("role"),"by_score":score_groups,"by_year":cut("year",order=YEARS),
      "fg_icing":fg_bands,"unused":unused_groups,"teams":teams}
    dest=REPO/"docs/data/nfl_timeouts.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("games",len(games),"timeouts",total,"challenge excl",challenge_timeouts)
    print(out["by_quarter"]);print(out["by_clock"]);print(out["by_role"])
    print(score_groups);print(fg_bands);print(unused_groups)
    print(teams[:8]);print(teams[-5:]);print("->",dest)
if __name__=="__main__": main()
