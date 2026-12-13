#!/usr/bin/env python3
"""
Carga del RB (touches) y EPA del partido siguiente — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0): play_by_play + players.
Verificación de fechas: game_date presente en el 100% de jugadas REG
2021-2026 (55/54/56/58/57/43 fechas por temporada; 2026 hasta
2026-12-10, en curso): el descanso en días SÍ es observable.
Pivote/distinto de: edad del RB (rb-edad, curva por edad) y targets WR
(20): aquí la pregunta es si una paliza de touches se paga la semana
siguiente. Sin datos de lesión/snap counts en la caché: EPA/touch es
proxy de rendimiento, no salud; quién no juega el siguiente partido
no aparece (supervivencia declarada).
Método: RB por position_group en players.csv. Por RB-partido REG:
touches = acarreos + recepciones; EPA/touch = (EPA de acarreos + EPA
de recepciones)/touches; oportunidades = acarreos + targets.
Siguiente partido del mismo RB en la misma temporada (con 5+ touches):
EPA/touch, touches y diferencia contra su media de temporada.
Bandas de touches previos, carga acumulada 3 partidos, descanso
corto (<=5 días) x carga alta (20+), y jugadores con 10+ partidos
tras 20+ touches.
Límites: selección (20+ touches = RB1 sano en buen guion); rival y
guion del siguiente partido no controlados; EPA/touch ruidoso;
2026 en curso; sin lesiones observables.
Uso: python3 nfl/src/nfl_rb_workload_next_game.py
Salida: docs/data/nfl_rb_workload.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,
      "next_epa_per_touch":round(statistics.mean(r["next_epa_touch"] for r in sel),3),
      "next_touches":round(statistics.mean(r["next_touches"] for r in sel),1),
      "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
      "rest_days":round(statistics.mean(r["rest"] for r in sel),1),
      "share_next_15plus":round(statistics.mean(r["next_touches"]>=15 for r in sel),4)}
def touch_band(t):
    return "0–9 touches" if t<10 else "10–14" if t<15 else "15–19" if t<20 else "20–24" if t<25 else "25+ touches"
BANDS=["0–9 touches","10–14","15–19","20–24","25+ touches"]
def main():
    pos={}; names={}
    with open(CACHE/"players.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("gsis_id"):
                pos[r["gsis_id"]]=r.get("position_group") or "?"
                names[r["gsis_id"]]=r.get("display_name") or r["gsis_id"]
    games=defaultdict(lambda:{"carries":0,"receptions":0,"targets":0,"epa":0.0,"date":None,"team":None})
    date_check={}
    for year in range(2021,2027):
        reg=miss=0; dates=set()
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG": continue
                reg+=1; miss+= not r["game_date"]; dates.add(r["game_date"])
                epa=fnum(r["epa"])
                if epa is None: continue
                if r["rush_attempt"]=="1" and pos.get(r["rusher_player_id"])=="RB":
                    g=games[(year,r["rusher_player_id"],r["game_id"])]
                    g["carries"]+=1; g["epa"]+=epa; g["date"]=r["game_date"]; g["team"]=r["posteam"]
                if r["pass_attempt"]=="1" and pos.get(r["receiver_player_id"])=="RB":
                    g=games[(year,r["receiver_player_id"],r["game_id"])]
                    g["targets"]+=1; g["date"]=r["game_date"]; g["team"]=r["posteam"]
                    if r["complete_pass"]=="1":
                        g["receptions"]+=1; g["epa"]+=epa
        date_check[str(year)]={"reg_plays":reg,"missing_game_date":miss,
          "distinct_dates":len(dates),"min":min(dates),"max":max(dates)}
    by_player=defaultdict(list)
    for (year,pid,gid),g in games.items():
        touches=g["carries"]+g["receptions"]
        if touches<=0 or not g["date"]: continue
        by_player[(year,pid)].append({"date":date.fromisoformat(g["date"]),
          "touches":touches,"opportunities":g["carries"]+g["targets"],
          "epa_touch":g["epa"]/touches,"team":g["team"]})
    pairs=[]
    for (year,pid),sel in by_player.items():
        sel.sort(key=lambda x:x["date"])
        season_mean=statistics.mean(x["epa_touch"] for x in sel)
        for i in range(len(sel)-1):
            cur,nxt=sel[i],sel[i+1]
            if nxt["touches"]<5: continue
            pairs.append({"year":year,"player":names.get(pid,pid),
              "prev_touches":cur["touches"],"band":touch_band(cur["touches"]),
              "cum3":sum(x["touches"] for x in sel[max(0,i-2):i+1]),
              "rest":(nxt["date"]-cur["date"]).days,
              "next_touches":nxt["touches"],"next_epa_touch":nxt["epa_touch"],
              "diff":nxt["epa_touch"]-season_mean})
    def groups(sel,key,order,min_n=1):
        mp=defaultdict(list)
        for r in sel: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if len(mp.get(k,[]))>=min_n]
    cum=[]
    for label,lo,hi in (("Acumulado 3 partidos <30",0,30),("30–44",30,45),
                        ("45–59",45,60),("60+ en 3 partidos",60,10**9)):
        sel=[r for r in pairs if lo<=r["cum3"]<hi]
        if sel: cum.append({"group":label,**agg(sel)})
    rest_x=[]
    for label,sel in (
        ("Descanso corto (≤5 d) tras 20+",[r for r in pairs if r["rest"]<=5 and r["prev_touches"]>=20]),
        ("Descanso corto (≤5 d) tras <20",[r for r in pairs if r["rest"]<=5 and r["prev_touches"]<20]),
        ("Descanso normal (6–9 d) tras 20+",[r for r in pairs if 6<=r["rest"]<=9 and r["prev_touches"]>=20]),
        ("Descanso largo (10+ d) tras 20+",[r for r in pairs if r["rest"]>=10 and r["prev_touches"]>=20])):
        if sel: rest_x.append({"group":label,**agg(sel)})
    players=[]; pp=defaultdict(list)
    for r in pairs:
        if r["prev_touches"]>=20: pp[r["player"]].append(r)
    for p,sel in pp.items():
        if len(sel)>=10:
            players.append({"name":p,"games_after_20plus":len(sel),
              "next_epa_per_touch":round(statistics.mean(r["next_epa_touch"] for r in sel),3),
              "diff_vs_season":round(statistics.mean(r["diff"] for r in sel),3),
              "next_touches":round(statistics.mean(r["next_touches"] for r in sel),1)})
    players.sort(key=lambda x:-x["diff_vs_season"])
    out={"meta":{"source":"nflverse CC-BY 4.0 (play_by_play + players); REG 2021-2026, 2026 en curso",
        "date_check":date_check,"rb_games":sum(len(v) for v in by_player.values()),
        "pairs":len(pairs),"overall":agg(pairs),
        "limit_label":"game_date completo 2021-2026 (descanso observable); EPA/touch proxy, sin lesiones/snap counts; supervivencia: solo quien juega el siguiente; selección RB1."},
      "by_prev_touches":groups(pairs,"band",BANDS),
      "by_cum3":cum,"rest_x_load":rest_x,"players":players}
    dest=REPO/"docs/data/nfl_rb_workload.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps({k:out["meta"][k] for k in ("rb_games","pairs","overall")},ensure_ascii=False))
    print("date_check",date_check)
    for k in ("by_prev_touches","by_cum3","rest_x_load"): print(k,out[k])
    print("players top",players[:5]); print("players bottom",players[-5:])
if __name__=="__main__": main()
