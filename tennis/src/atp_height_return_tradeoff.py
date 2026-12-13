#!/usr/bin/env python3
"""
Altura contra resto: el trade-off saque/resto — ATP.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25. Solo agregados por partido.
Verificación: winner_ht/loser_ht (cm, redondeados con picos en 183/188/193),
stats de saque propias y del rival para derivar el resto. La pieza de
zurdos/altura ya dio 4 bandas absolutas: esta mide la frontera completa
(6 bandas, superficie, jugador y pendiente por 10 cm).
Método: filas jugador-partido 2016-2026 (RET/W/O fuera, altura y stats
completas): ace/df/1er saque, puntos de saque y de resto ganados (vs 1º/2º),
hold/break, puntos totales ganados (ponderado por puntos jugados) y
dominance ratio. Bandas de altura, superficie x banda gruesa, diferencia de
altura contra el rival (solo resto), jugadores 150+ partidos y correlaciones
altura-saque/resto/combinado a nivel jugador.
Límites: agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial; altura
redondeada en la fuente; sin ajuste por calidad del rival (los altos juegan
contra quien juegan); selección/supervivencia entre profesionales.
Uso: python3 tennis/src/atp_height_return_tradeoff.py
Salida: docs/data/atp_height_return.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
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
def slope(pairs):
    pairs=[p for p in pairs if None not in p]
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys); den=sum((x-mx)**2 for x in xs)
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,5) if den else None
def agg(sel):
    if not sel: return {"n":0}
    svpt=sum(r["svpt"] for r in sel); opp=sum(r["opp_svpt"] for r in sel)
    sv_won=sum(r["sv_won"] for r in sel); ret_won=sum(r["ret_won"] for r in sel)
    first_in=sum(r["first_in"] for r in sel); opp_first=sum(r["opp_first_in"] for r in sel)
    svgms=sum(r["svgms"] for r in sel); opp_gms=sum(r["opp_svgms"] for r in sel)
    breaks_against=sum(r["breaks_against"] for r in sel); breaks=sum(r["breaks"] for r in sel)
    return {"n":len(sel),"ace_pct":round(sum(r["ace"] for r in sel)/svpt,4),
      "df_pct":round(sum(r["df"] for r in sel)/svpt,4),
      "first_in_pct":round(first_in/svpt,4),
      "serve_pts_won":round(sv_won/svpt,4),
      "return_pts_won":round(ret_won/opp,4),
      "return_vs_first":round(1-sum(r["opp_first_won"] for r in sel)/opp_first,4) if opp_first else None,
      "return_vs_second":round(1-sum(r["opp_second_won"] for r in sel)/(opp-opp_first),4) if opp>opp_first else None,
      "hold_pct":round(1-breaks_against/svgms,4) if svgms else None,
      "break_pct":round(breaks/opp_gms,4) if opp_gms else None,
      "total_pts_won":round((sv_won+ret_won)/(svpt+opp),4),
      "dominance_ratio":round((ret_won/opp)/((svpt-sv_won)/svpt),3) if svpt>sv_won else None}
def main():
    rows=[]; excluded=Counter(); matches=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if any(x in score for x in ("RET","W/O","DEF")): excluded["ret_wo_def"]+=1; continue
            ok=True; sides=[]
            for pre,opp,ht_key,name in (("w","l","winner_ht",r["winner_name"]),
                                        ("l","w","loser_ht",r["loser_name"])):
                ht=fnum(r[ht_key]); opp_ht=fnum(r["loser_ht" if pre=="w" else "winner_ht"])
                vals={k:fnum(r[f"{pre}_{k}"]) for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                ovals={k:fnum(r[f"{opp}_{k}"]) for k in ("svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced")}
                if (ht is None or opp_ht is None or any(v is None for v in vals.values())
                        or any(v is None for v in ovals.values()) or vals["svpt"]<=0 or ovals["svpt"]<=0):
                    ok=False; break
                breaks_against=vals["bpFaced"]-vals["bpSaved"]; breaks=ovals["bpFaced"]-ovals["bpSaved"]
                if breaks_against<0 or breaks<0: ok=False; break
                sides.append({"player":name,"year":year,"ht":ht,"opp_ht":opp_ht,
                  "surface":r["surface"] or "?","ace":vals["ace"],"df":vals["df"],
                  "svpt":vals["svpt"],"first_in":vals["1stIn"],
                  "sv_won":vals["1stWon"]+vals["2ndWon"],"svgms":vals["SvGms"],
                  "breaks_against":breaks_against,"opp_svpt":ovals["svpt"],
                  "opp_first_in":ovals["1stIn"],"opp_first_won":ovals["1stWon"],
                  "opp_second_won":ovals["2ndWon"],
                  "ret_won":ovals["svpt"]-ovals["1stWon"]-ovals["2ndWon"],
                  "opp_svgms":ovals["SvGms"],"breaks":breaks})
            if not ok: excluded["sin_altura_o_stats"]+=1; continue
            matches+=1; rows.extend(sides)
    bands=[]
    for label,lo,hi in (("<178 cm",0,178),("178–182",178,183),("183–187",183,188),
                        ("188–192",188,193),("193–197",193,198),("198+ cm",198,999)):
        sel=[r for r in rows if lo<=r["ht"]<hi]
        if sel: bands.append({"group":label,**agg(sel)})
    surfaces=[]
    for surf in ("Hard","Clay","Grass"):
        for label,lo,hi in (("<183",0,183),("183–187",183,188),("188–192",188,193),("193+",193,999)):
            sel=[r for r in rows if r["surface"]==surf and lo<=r["ht"]<hi]
            if len(sel)>=200: surfaces.append({"group":f"{surf} · {label} cm",**agg(sel)})
    diffs=[]
    for label,lo,hi in (("10+ cm más bajo",-999,-10),("5–9 más bajo",-9,-5),
                        ("±4 cm",-4,5),("5–9 más alto",5,10),("10+ cm más alto",10,999)):
        sel=[r for r in rows if lo<=r["ht"]-r["opp_ht"]<hi] if hi<999 else [r for r in rows if r["ht"]-r["opp_ht"]>=lo]
        if label=="10+ cm más bajo": sel=[r for r in rows if r["ht"]-r["opp_ht"]<=-10]
        diffs.append({"group":label,**agg(sel)})
    by_player=defaultdict(list)
    for r in rows: by_player[r["player"]].append(r)
    players=[]
    for name,sel in by_player.items():
        if len(sel)<150: continue
        a=agg(sel)
        players.append({"player":name,"ht":int(statistics.median(r["ht"] for r in sel)),
          "matches":len(sel),**{k:a[k] for k in ("ace_pct","serve_pts_won","return_pts_won",
          "hold_pct","break_pct","total_pts_won","dominance_ratio")}})
    players.sort(key=lambda x:-x["total_pts_won"])
    def pp_per_10cm(key):
        s=slope([(p["ht"],p[key]) for p in players])
        return round(1000*s,2) if s is not None else None  # pp por 10 cm
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
      "matches":matches,"player_rows":len(rows),"excluded":dict(excluded),
      "players_qualified":len(players),"overall":agg(rows),
      "corr_ht_serve_players":corr([(p["ht"],p["serve_pts_won"]) for p in players]),
      "corr_ht_return_players":corr([(p["ht"],p["return_pts_won"]) for p in players]),
      "corr_ht_total_players":corr([(p["ht"],p["total_pts_won"]) for p in players]),
      "corr_ht_ace_players":corr([(p["ht"],p["ace_pct"]) for p in players]),
      "pp_per_10cm_serve":pp_per_10cm("serve_pts_won"),
      "pp_per_10cm_return":pp_per_10cm("return_pts_won"),
      "pp_per_10cm_total":pp_per_10cm("total_pts_won"),
      "limit_label":"Agregado CC BY-NC-SA corte 2026-05-25, 2026 parcial. Altura redondeada en la fuente (picos 183/188/193). Sin ajuste por calidad del rival ni velocidad/posición: frontera descriptiva entre profesionales, con selección/supervivencia.",
      "method":"Filas jugador-partido 2016-2026 con altura y stats completas; saque propio y resto derivado del rival; 6 bandas, superficie x banda, diferencia vs rival; jugadores 150+ y pendientes pp/10 cm a nivel jugador."},
      "bands":bands,"surfaces":surfaces,"diffs":diffs,"players":players[:40],
      "tallest":sorted(players,key=lambda x:(-x["ht"],-x["matches"]))[:10],
      "shortest":sorted(players,key=lambda x:(x["ht"],-x["matches"]))[:10]}
    dest=REPO/"docs/data/atp_height_return.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(matches,len(rows),dict(excluded),len(players))
    print(bands); print(surfaces); print(diffs)
    print({k:out["meta"][k] for k in out["meta"] if k.startswith(("corr","pp"))})
    print(players[:8]); print(out["tallest"][:5]); print(out["shortest"][:5]); print("->",dest)
if __name__=="__main__": main()
