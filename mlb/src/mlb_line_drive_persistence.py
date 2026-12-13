#!/usr/bin/env python3
"""
Persistencia de la línea (line drive) — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).

Verificación de campos / pivote: la caché BIP no trae flag de intento
de toque (bunt attempt) ni de infield hit; solo aparece sac_bunt como
evento (sacrificio consumado, excluido en piezas previas) y no se puede
separar toque para hit de rodado lento ni infield hit de hit al cuadro
sin fielder/posiciones. Por eso NO hay pieza de toque/infield hit:
pivote declarado a bb_type=line_drive, que sí viene clasificado por
Statcast en cada bola en juego, con launch_angle/speed, xwOBA
(estimated_woba_using_speedangle), events, game_date, bateador y
pitcher (id; nombres por pitch_arsenal_2026.csv como piezas previas).

Método (propio, declarado)
--------------------------
- Perfil por bb_type: cuota de BIP, xwOBA, hit%, EV/ángulo medios.
- Persistencia bateador de cuota línea: mitades temporales por fecha
  mediana (100+ BIP/mitad), split alterno par/impar y mes a mes
  (40+ BIP/mes); correlación y pendiente mitad2~mitad1; quintiles.
- Contexto: misma persistencia temporal para fly/rodado/popup y EV.
- Lanzadores 150+ BIP/mitad: línea permitida, persistencia.
- Bateadores 250+ BIP: cuota línea mitad1/mitad2 y proyección encogida.
Límites: BIP-only 2026, condicional a contacto (sin ponches/tomados);
una temporada (persistencia dentro de 2026, no entre años); bb_type es
clasificación Statcast por ángulo, no juicio propio.
Uso: python3 mlb/src/mlb_line_drive_persistence.py
Salida: docs/data/mlb_line_drive.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr_slope(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    sxx=sum((x-mx)**2 for x in xs); syy=sum((y-my)**2 for y in ys)
    sxy=sum((x-mx)*(y-my) for x,y in pairs)
    return (round(sxy/math.sqrt(sxx*syy),3) if sxx and syy else None,
            round(sxy/sxx,3) if sxx else None)
def share(sel,kind): return statistics.mean(r["bb"]==kind for r in sel) if sel else None
def main():
    names={}
    arsenal=CACHE/"pitch_arsenal_2026.csv"
    if arsenal.exists():
        for r in csv.DictReader(open(arsenal,encoding="utf-8")):
            if r.get("pitcher") and r.get("player_name"):
                names[r["pitcher"]]=r["player_name"]
    rows=[]; sac_bunt=0; bip_total=0
    for path in sorted(glob.glob(str(CACHE/"statcast_2026-*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8",newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"]!="R": continue
                if r["events"]=="sac_bunt": sac_bunt+=1; continue
                ev=fnum(r["launch_speed"]); la=fnum(r["launch_angle"])
                if ev is None or la is None or not r["bb_type"]: continue
                bip_total+=1
                rows.append({"date":r["game_date"],"batter":r["player_name"],
                  "pitcher_id":r["pitcher"],"bb":r["bb_type"],"ev":ev,"la":la,
                  "xwoba":fnum(r["estimated_woba_using_speedangle"]),
                  "hit":r["events"] in ("single","double","triple","home_run"),
                  "hr":r["events"]=="home_run"})
    rows.sort(key=lambda r:r["date"])
    median_date=rows[len(rows)//2]["date"]
    for r in rows: r["half"]=1 if r["date"]<=median_date else 2
    by_bb=[]
    for bb,label in (("line_drive","Línea"),("fly_ball","Fly"),("ground_ball","Rodado"),("popup","Popup")):
        sel=[r for r in rows if r["bb"]==bb]
        xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
        by_bb.append({"group":label,"bb_type":bb,"n":len(sel),
          "share":round(len(sel)/len(rows),4),
          "xwoba":round(statistics.mean(xw),3) if xw else None,
          "hit_pct":round(statistics.mean(r["hit"] for r in sel),4),
          "hr_pct":round(statistics.mean(r["hr"] for r in sel),4),
          "ev_mean":round(statistics.mean(r["ev"] for r in sel),1),
          "la_mean":round(statistics.mean(r["la"] for r in sel),1)})
    # bateadores: mitades + alterno
    counters=Counter()
    for r in rows:
        r["parity"]=counters[r["batter"]]%2; counters[r["batter"]]+=1
    def persistence(key,min_n,kind="line_drive"):
        by=defaultdict(lambda:{0:[],1:[]})
        for r in rows: by[r[key]][r["half"]-1].append(r)
        pairs=[]; profs=[]
        for name,d in by.items():
            if len(d[0])<min_n or len(d[1])<min_n: continue
            a,b=share(d[0],kind),share(d[1],kind)
            pairs.append((a,b)); profs.append((name,len(d[0]),len(d[1]),a,b))
        c,s=corr_slope(pairs)
        return {"pairs":len(pairs),"corr":c,"slope":s},profs
    temporal,profs=persistence("batter",100)
    # alterno
    by_alt=defaultdict(lambda:{0:[],1:[]})
    for r in rows: by_alt[r["batter"]][r["parity"]].append(r)
    alt_pairs=[(share(d[0],"line_drive"),share(d[1],"line_drive"))
               for d in by_alt.values() if len(d[0])>=100 and len(d[1])>=100]
    ac,aslope=corr_slope(alt_pairs)
    alternate={"pairs":len(alt_pairs),"corr":ac,"slope":aslope}
    # mes a mes
    by_month=defaultdict(list)
    for r in rows: by_month[(r["batter"],r["date"][:7])].append(r)
    month_pairs=[]
    for (name,month),sel in by_month.items():
        y,m=int(month[:4]),int(month[5:7]); nxt=f"{y+(m==12):04d}-{m%12+1:02d}"
        other=by_month.get((name,nxt),[])
        if len(sel)>=40 and len(other)>=40:
            month_pairs.append((share(sel,"line_drive"),share(other,"line_drive")))
    mc,ms=corr_slope(month_pairs)
    monthly={"pairs":len(month_pairs),"corr":mc,"slope":ms}
    context=[]
    for bb,label in (("line_drive","Cuota línea"),("fly_ball","Cuota fly"),
                     ("ground_ball","Cuota rodado"),("popup","Cuota popup")):
        p,_=persistence("batter",100,bb)
        context.append({"group":label,**p})
    ev_pairs=[]
    by_b=defaultdict(lambda:{0:[],1:[]})
    for r in rows: by_b[r["batter"]][r["half"]-1].append(r)
    for d in by_b.values():
        if len(d[0])>=100 and len(d[1])>=100:
            ev_pairs.append((statistics.mean(r["ev"] for r in d[0]),
                             statistics.mean(r["ev"] for r in d[1])))
    ec,es=corr_slope(ev_pairs)
    context.append({"group":"EV medio","pairs":len(ev_pairs),"corr":ec,"slope":es})
    profs_sorted=sorted(profs,key=lambda x:x[3])
    quintiles=[]
    for i in range(5):
        chunk=profs_sorted[i*len(profs_sorted)//5:(i+1)*len(profs_sorted)//5]
        if chunk: quintiles.append({"group":f"Q{i+1} línea mitad 1","batters":len(chunk),
          "share_half1":round(statistics.mean(c[3] for c in chunk),4),
          "share_half2":round(statistics.mean(c[4] for c in chunk),4)})
    pitcher_p,_=persistence("pitcher_id",150)
    batters=[]
    league_line=share(rows,"line_drive")
    for name,d in by_b.items():
        total=len(d[0])+len(d[1])
        if total<250 or not d[0] or not d[1]: continue
        a,b=share(d[0],"line_drive"),share(d[1],"line_drive")
        proj=league_line+(temporal["slope"] or 0)*(a-league_line)
        sel=d[0]+d[1]; xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
        batters.append({"batter":name,"bip":total,"line_share":round(share(sel,"line_drive"),4),
          "share_half1":round(a,4),"share_half2":round(b,4),
          "projected_half2":round(proj,4),
          "xwoba":round(statistics.mean(xw),3) if xw else None,
          "hit_pct":round(statistics.mean(r["hit"] for r in sel),4)})
    batters.sort(key=lambda x:-x["line_share"])
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP 2026 (solo contacto)",
      "bip":len(rows),"sac_bunt_excluded":sac_bunt,"median_date":median_date,
      "league_line_share":round(league_line,4),
      "limit_label":"Pivote declarado: sin flag de intento de toque ni de infield hit en la caché BIP (solo sac_bunt como evento, excluido); no se fabrica ese proxy. Línea = bb_type Statcast. BIP-only 2026, condicional a contacto, persistencia dentro de la temporada.",
      "method":"Mitades temporales por fecha mediana 100+ BIP, split alterno, mes a mes 40+, quintiles, lanzadores 150+/mitad."},
      "by_bb_type":by_bb,"temporal":temporal,"alternate":alternate,"monthly":monthly,
      "context":context,"quintiles":quintiles,"pitcher_persistence":pitcher_p,
      "batters_top":batters[:30],"batters_bottom":batters[-15:][::-1]}
    dest=REPO/"docs/data/mlb_line_drive.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("bip",len(rows),"sac_bunt",sac_bunt,"median",median_date)
    print(by_bb);print(temporal,alternate,monthly);print(context);print(quintiles)
    print(pitcher_p);print(batters[:8]);print(batters[-5:]);print("->",dest)
if __name__=="__main__": main()
