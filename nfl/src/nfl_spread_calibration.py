#!/usr/bin/env python3
"""
Calibración del spread (línea de cierre proxy) — NFL 2021-2026.
Datos: nflverse pbp (CC-BY 4.0). WP vs Vegas WP ya en pieza 126: esta
audita la línea de puntos, no la probabilidad.
Verificación: spread_line/total_line/result/home_team/away_team verificados
en caché 2021-2026. Convención nflfastR: spread_line positivo = local
favorito por esos puntos; result = margen local final. Se comprueba
empíricamente (correlación spread-result positiva) y se reporta.
Método: un registro por partido REG (primera fila); POST aparte en meta.
Favorito gana / cubre (margen del favorito > spread; push si igual) por
banda de |spread|, sesgo medio (margen local - spread), MAE/RMSE del
spread como predictor del margen, correlación, por temporada, favorito
local vs visitante, números clave (push con spread 3 y 7), y total_line:
over/under/push y sesgo. Línea tratada como proxy de cierre: la caché no
trae casa ni hora de la línea, declarado.
Límites: auditoría de calibración, no consejo de apuestas; sin cuotas ni
vig no hay EV calculable; 2026 en curso; empates cuentan en favorito
como no-gana y se cuentan aparte.
Uso: python3 nfl/src/nfl_spread_calibration.py
Salida: docs/data/nfl_spread_calibration.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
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
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    fav=[r for r in sel if r["spread"]!=0]
    cover=[r for r in fav if r["fav_margin"]!=abs(r["spread"])]
    return {"n":n,
      "spread_mean":round(statistics.mean(r["spread"] for r in sel),2),
      "margin_mean":round(statistics.mean(r["result"] for r in sel),2),
      "bias":round(statistics.mean(r["result"]-r["spread"] for r in sel),3),
      "mae":round(statistics.mean(abs(r["result"]-r["spread"]) for r in sel),2),
      "rmse":round(math.sqrt(statistics.mean((r["result"]-r["spread"])**2 for r in sel)),2),
      "fav_n":len(fav),
      "fav_win_pct":round(statistics.mean(r["fav_margin"]>0 for r in fav),4) if fav else None,
      "fav_cover_pct":round(statistics.mean(r["fav_margin"]>abs(r["spread"]) for r in cover),4) if cover else None,
      "push":sum(r["fav_margin"]==abs(r["spread"]) for r in fav),
      "push_pct":round(statistics.mean(r["fav_margin"]==abs(r["spread"]) for r in fav),4) if fav else None,
      "fav_bias":round(statistics.mean(r["fav_margin"]-abs(r["spread"]) for r in fav),3) if fav else None,
      "fav_margin_mean":round(statistics.mean(r["fav_margin"] for r in fav),2) if fav else None,
      "abs_spread_mean":round(statistics.mean(abs(r["spread"]) for r in fav),2) if fav else None,
      "ties":sum(r["result"]==0 for r in sel)}
def main():
    games=[]; post=[]; missing=Counter()
    for year in range(2021,2027):
        seen=set()
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                gid=r["game_id"]
                if gid in seen: continue
                seen.add(gid)
                spread=fnum(r["spread_line"]); result=fnum(r["result"]); total_line=fnum(r["total_line"])
                total=fnum(r["total"])
                if spread is None or result is None:
                    missing[r["season_type"]]+=1; continue
                fav_margin=result if spread>0 else -result if spread<0 else 0
                row={"year":year,"game_id":gid,"home":r["home_team"],"away":r["away_team"],
                  "week":r["week"],"season_type":r["season_type"],"spread":spread,
                  "result":result,"fav_margin":fav_margin,"total_line":total_line,"total":total}
                (games if r["season_type"]=="REG" else post).append(row)
    bands=[]
    for label,lo,hi in (("Pick'em (0)",0,0.01),("Favorito 0.5–2.5",0.01,3),("3–3.5",3,4),
                        ("4–6.5",4,7),("7–7.5",7,8),("8–10.5",8,11),("11+",11,999)):
        sel=[r for r in games if lo<=abs(r["spread"])<hi] if lo else [r for r in games if r["spread"]==0]
        if sel: bands.append({"group":label,**agg(sel)})
    by_year=[{"group":str(y),**agg([r for r in games if r["year"]==y])}
             for y in range(2021,2027) if any(r["year"]==y for r in games)]
    by_side=[{"group":"Local favorito",**agg([r for r in games if r["spread"]>0])},
             {"group":"Visitante favorito",**agg([r for r in games if r["spread"]<0])},
]
    key_numbers=[]
    for k in (3.0,7.0,10.0,14.0):
        sel=[r for r in games if abs(r["spread"])==k]
        if sel: key_numbers.append({"group":f"Spread exacto {k:g}",**agg(sel)})
    tot=[r for r in games if r["total_line"] is not None and r["total"] is not None]
    over=sum(r["total"]>r["total_line"] for r in tot)
    under=sum(r["total"]<r["total_line"] for r in tot)
    push=sum(r["total"]==r["total_line"] for r in tot)
    total_agg={"n":len(tot),"line_mean":round(statistics.mean(r["total_line"] for r in tot),2),
      "total_mean":round(statistics.mean(r["total"] for r in tot),2),
      "bias":round(statistics.mean(r["total"]-r["total_line"] for r in tot),3),
      "mae":round(statistics.mean(abs(r["total"]-r["total_line"]) for r in tot),2),
      "over":over,"under":under,"push":push,
      "over_pct_excl_push":round(over/(over+under),4) if over+under else None,
      "corr":corr([(r["total_line"],r["total"]) for r in tot])}
    overall=agg(games)
    out={"meta":{"source":"nflverse play-by-play 2021-2026 (CC-BY 4.0); spread_line/total_line de nflfastR",
      "games_reg":len(games),"games_post":len(post),"missing_line":dict(missing),
      "overall":overall,"post_agg":agg(post) if post else None,
      "corr_spread_result":corr([(r["spread"],r["result"]) for r in games]),
      "home_win_pct":round(statistics.mean(r["result"]>0 for r in games),4),
      "total_line_agg":total_agg,
      "limit_label":"Proxy de cierre declarado: spread_line de nflverse sin casa ni hora en la caché. Auditoría de calibración, no consejo de apuestas; sin cuotas/vig no hay EV. 2026 en curso. Empate = favorito no gana.",
      "method":"Un registro por partido REG 2021-2026; spread positivo = local favorito (convención nflfastR, verificada por correlación); favorito gana/cubre/push por banda |spread|, sesgo/MAE/RMSE margen vs spread, temporada, lado, números clave y total_line over/under."},
      "bands":bands,"by_year":by_year,"by_side":by_side,"key_numbers":key_numbers}
    dest=REPO/"docs/data/nfl_spread_calibration.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(games),len(post),dict(missing),overall)
    print("corr",out["meta"]["corr_spread_result"],"home_win",out["meta"]["home_win_pct"],total_agg)
    print(bands); print(by_year); print(by_side); print(key_numbers); print("post",out["meta"]["post_agg"])
    print("->",dest)
if __name__=="__main__": main()
