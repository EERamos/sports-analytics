#!/usr/bin/env python3
"""
Distribución del portero desde saque de meta: retención y territorio — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: pass.type Goal Kick (1,002) con pass.length/end_location/height/
outcome/recipient, possession/possession_team y timestamp verificados en caché
64 partidos. Reinicios (pieza 48) ya midió xG en ventana 15/30 s por longitud:
esta mide la posesión que nace del saque de meta (retención 15/30 s, territorio
máximo, llegada al último tercio, xT del destino con la rejilla de la pieza 7).
Método: saque de meta = Pass con pass.type Goal Kick, periodos 1-4. Completo =
sin pass.outcome (convención StatsBomb). Retención 15/30 s = ningún evento con
possession_team rival en la ventana (misma periodo). Posesión = eventos con el
mismo possession tras el saque: x máxima alcanzada (location/end_location),
llegada a x>=80, tiro y xG sin penal en la posesión, duración hasta perderla.
xT destino/inicio desde docs/data/wc2022_xt.json (rejilla 16x12, pieza 7).
Cortes: longitud, altura, zona destino, equipo y portero (mín. 20).
Límites: la elección corto/largo es selección (rival, marcador, portero), no
experimento; un torneo; retención por possession_team no ve duelos sueltos
dentro de la misma posesión; xT es de rejilla gruesa de un torneo.
Uso: python3 football/src/wc2022_goal_kick_buildup.py
Salida: docs/data/wc2022_goal_kick_buildup.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def ts(e):
    h,m,s=e["timestamp"].split(":"); return int(h)*3600+int(m)*60+float(s)
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    mean=lambda k: round(fmean(r[k] for r in sel),4)
    return {"n":n,"complete_pct":mean("complete"),"length_mean":round(fmean(r["length"] for r in sel),1),
      "end_x_mean":round(fmean(r["end_x"] for r in sel),1),
      "retain15_pct":mean("retain15"),"retain30_pct":mean("retain30"),
      "max_x_mean":round(fmean(r["max_x"] for r in sel),1),
      "final_third_pct":mean("final_third"),"shot_poss_pct":mean("shot_poss"),
      "xg_poss_per":round(fmean(r["xg_poss"] for r in sel),4),
      "xg_against30_per":round(fmean(r["xg_against30"] for r in sel),4),
      "opp_shot30_pct":mean("opp_shot30"),
      "xt_end_mean":round(fmean(r["xt_end"] for r in sel),4),
      "xt_gain_mean":round(fmean(r["xt_end"]-r["xt_start"] for r in sel),4),
      "poss_seconds_median":round(statistics.median(r["poss_seconds"] for r in sel),1)}
def main():
    xt=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y):
        c=min(15,max(0,int(x/7.5))); r=min(11,max(0,int(y/(80/12))))
        return xt[r][c]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev if e.get("period",5)<5]; ev.sort(key=lambda e:e["index"])
        times=[ts(e) for e in ev]
        # agregados por posesión en una pasada
        poss_agg={}
        for e,t in zip(ev,times):
            pa=poss_agg.setdefault(e.get("possession"),{"max_x":0.0,"shot":0,"xg":0.0,"end":t})
            pa["end"]=max(pa["end"],t)
            for loc in (e.get("location"),e.get("pass",{}).get("end_location"),
                        e.get("carry",{}).get("end_location")):
                if loc: pa["max_x"]=max(pa["max_x"],loc[0])
            if e["type"]["name"]=="Shot" and e["shot"]["type"]["name"]!="Penalty":
                pa["shot"]=1; pa["xg"]+=e["shot"]["statsbomb_xg"]
        # próximo cambio de possession_team (barrido inverso por periodo)
        next_loss=[None]*len(ev); seen={}
        for i in range(len(ev)-1,-1,-1):
            e=ev[i]; team=e.get("possession_team",{}).get("name")
            cand=[t for tm,t in seen.get(e["period"],{}).items() if tm!=team]
            next_loss[i]=min(cand) if cand else None
            if team: seen.setdefault(e["period"],{})[team]=times[i]
        # tiros rivales: lista ordenada por periodo para ventana 30 s
        shots=[(times[i],ev[i]["period"],ev[i]["team"]["name"],
                ev[i]["shot"]["statsbomb_xg"]) for i in range(len(ev))
               if ev[i]["type"]["name"]=="Shot" and ev[i]["shot"]["type"]["name"]!="Penalty"]
        for i,e in enumerate(ev):
            if e["type"]["name"]!="Pass" or e.get("pass",{}).get("type",{}).get("name")!="Goal Kick":
                continue
            team=e["team"]["name"]; t0=times[i]
            loss_t=next_loss[i]; loss=None if loss_t is None else loss_t-t0
            pa=poss_agg[e.get("possession")]
            xg_against30=sum(x for t,per,tm,x in shots
                             if per==e["period"] and tm!=team and 0<t-t0<=30)
            opp_shot30=1 if any(per==e["period"] and tm!=team and 0<t-t0<=30
                                for t,per,tm,x in shots) else 0
            p=e["pass"]; ex,ey=p["end_location"]; sx,sy=e["location"]
            rows.append({"team":team,"gk":e["player"]["name"],"length":p["length"],
              "height":p["height"]["name"],"complete":0 if p.get("outcome") else 1,
              "end_x":ex,"retain15":1 if loss is None or loss>15 else 0,
              "retain30":1 if loss is None or loss>30 else 0,
              "max_x":max(pa["max_x"],ex),"final_third":1 if max(pa["max_x"],ex)>=80 else 0,
              "shot_poss":pa["shot"],"xg_poss":pa["xg"],"xg_against30":xg_against30,
              "opp_shot30":opp_shot30,"xt_start":xt_at(sx,sy),"xt_end":xt_at(ex,ey),
              "poss_seconds":max(0.0,pa["end"]-t0)})
    by_length=[]
    for label,lo,hi in (("Corto <20",0,20),("20–35",20,35),("35–50",35,50),("Largo 50+",50,999)):
        sel=[r for r in rows if lo<=r["length"]<hi]
        if sel: by_length.append({"group":label,**agg(sel)})
    by_height=[{"group":h,**agg([r for r in rows if r["height"]==h])}
               for h in ("Ground Pass","Low Pass","High Pass")
               if any(r["height"]==h for r in rows)]
    by_zone=[]
    for label,lo,hi in (("Destino x<40 (propio)",0,40),("Destino 40–60",40,60),("Destino 60+ (rival)",60,999)):
        sel=[r for r in rows if lo<=r["end_x"]<hi]
        if sel: by_zone.append({"group":label,**agg(sel)})
    by_cross=[]
    for label,lo,hi in (("Corto <35",0,35),("Largo 35+",35,999)):
        for h in ("Ground Pass","High Pass"):
            sel=[r for r in rows if lo<=r["length"]<hi and r["height"]==h]
            if sel: by_cross.append({"group":f"{label} · {h}",**agg(sel)})
    def table(key,min_n):
        mp=defaultdict(list)
        for r in rows: mp[r[key]].append(r)
        out=[{key:k,**agg(v),"short_pct":round(fmean(r["length"]<35 for r in v),4)}
             for k,v in mp.items() if len(v)>=min_n]
        return sorted(out,key=lambda r:-r["retain30_pct"])
    teams=table("team",20); gks=table("gk",20)
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"goal_kicks":len(rows),"overall":agg(rows),
      "height_counts":dict(Counter(r["height"] for r in rows)),
      "limit_label":"Selección, no experimento: corto/largo lo eligen portero y rival (presión, marcador). Retención = sin possession_team rival en la ventana; no ve duelos sueltos dentro de la posesión. xT de la rejilla 16x12 de la pieza 7 (un torneo). Reinicios (pieza 48) ya midió xG por ventana; esto mide retención y territorio de la posesión. Periodo 5 excluido.",
      "method":"Saque de meta pass.type Goal Kick, periodos 1-4: longitud/altura/destino, completo sin outcome, retención 15/30 s por possession_team, x máxima y tiro/xG sin penal de la misma posesión, xG rival en 30 s, xT destino menos inicio (rejilla pieza 7)."},
      "by_length":by_length,"by_height":by_height,"by_zone":by_zone,
      "by_cross":by_cross,"teams":teams,"goalkeepers":gks}
    dest=REPO/"docs/data/wc2022_goal_kick_buildup.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(matches),len(rows),agg(rows)); print(by_length); print(by_height)
    print(by_zone); print(by_cross); print(teams[:5]); print(teams[-3:]); print(gks[:5])
    print("->",dest)
if __name__=="__main__": main()
