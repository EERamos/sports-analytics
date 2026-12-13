#!/usr/bin/env python3
"""
Entropía del pase POR ESTADO DEL MARCADOR StatsBomb — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: estado del marcador (pieza de tiros/xG) midió volumen y
calidad de tiro por diferencial, no el mapa de pase; entropía 212/216/220/224
fue equipo/jugador/posición/formación. Aquí cada pase lleva el diferencial
previo de su equipo (goles de tiro + Own Goal For, en orden de evento) y se
mide H(origen,destino) 3x3 y H(destino|origen) por estado, colapsado y fase.
Límites: quien lidera suele ser mejor equipo (selección); estados extremos
concentran minutos tardíos y rivales desiguales; canales sin izquierda/derecha;
un torneo; abierto no es bueno; asociación, no efecto del marcador.
Uso: python3 football/src/wc2022_pass_entropy_by_game_state.py
Salida: docs/data/wc2022_pass_entropy_game_state.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
STATES=[("≤−2",-99,-2),("−1",-1,-1),("0 empatado",0,0),("+1",1,1),("≥+2",2,99)]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def state_of(d):
    for lab,lo,hi in STATES:
        if lo<=d<=hi: return lab
def phase_of(e):
    t=e["minute"]+e["second"]/60
    if e["period"]>=3: return "Prórroga"
    return "0–30" if t<30 else "30–60" if t<60 else "60–75" if t<75 else "75+"
def entropy(counter):
    n=sum(counter.values())
    return -sum((c/n)*math.log2(c/n) for c in counter.values() if c>0) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(sel):
    joint=Counter((r["oz"],r["dz"]) for r in sel)
    orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); cond=hj-ho
    top=joint.most_common(1)[0]
    return {"passes":len(sel),"joint_entropy_bits":round(hj,3),
      "effective_cells":round(2**hj,1),"origin_entropy_bits":round(ho,3),
      "dest_entropy_bits":round(hd,3),"cond_entropy_bits":round(cond,3),
      "mutual_info_bits":round(hd-cond,3),"cells_used":len(joint),
      "top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0,
      "mean_minute":round(statistics.mean(r["minute"] for r in sel),1)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev if e.get("period",5)<5]
        ev.sort(key=lambda e:e["index"])
        teams=sorted({e["team"]["name"] for e in ev}); assert len(teams)==2
        score={t:0 for t in teams}
        for e in ev:
            tn=e["type"]["name"]; team=e["team"]["name"]
            if tn=="Shot" and (e.get("shot") or {}).get("outcome",{}).get("name")=="Goal":
                score[team]+=1; counts["goals"]+=1; continue
            if tn=="Own Goal For":
                score[team]+=1; counts["goals"]+=1; continue
            if tn!="Pass": continue
            counts["passes"]+=1
            rival=teams[1] if team==teams[0] else teams[0]
            diff=score[team]-score[rival]
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            rows.append({"team":team,"diff":diff,"state":state_of(diff),
              "collapsed":"Perdiendo" if diff<0 else "Empatado" if diff==0 else "Ganando",
              "phase":phase_of(e),"minute":e["minute"]+e["second"]/60,
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    league={"group":"Liga (todos)",**profile(rows)}
    by_state=[]
    for lab,lo,hi in STATES:
        sel=[r for r in rows if r["state"]==lab]
        prof=profile(sel)
        by_state.append({"group":lab,"state":lab,"teams":len({r["team"] for r in sel}),**prof,
          "excess_vs_tied_bits":None})
    tied=next(x for x in by_state if x["state"]=="0 empatado")
    for x in by_state:
        x["excess_vs_tied_bits"]=round(x["joint_entropy_bits"]-tied["joint_entropy_bits"],3)
    by_collapsed=[]
    for lab in ("Perdiendo","Empatado","Ganando"):
        sel=[r for r in rows if r["collapsed"]==lab]
        by_collapsed.append({"group":lab,**profile(sel)})
    cross=[]
    for lab,lo,hi in STATES:
        for ph in ("0–30","30–60","60–75","75+","Prórroga"):
            sel=[r for r in rows if r["state"]==lab and r["phase"]==ph]
            if len(sel)>=200:
                cross.append({"group":f"{lab} · {ph}","state":lab,"phase":ph,**profile(sel)})
    exact=[]
    for d in sorted({r["diff"] for r in rows}):
        sel=[r for r in rows if r["diff"]==d]
        if len(sel)>=200:
            exact.append({"group":f"Diferencial {d:+d}" if d else "Diferencial 0","diff":d,**profile(sel)})
    corrs=[]
    for key,lab,ykey in (
        ("diff","Diferencial exacto vs entropía conjunta","joint_entropy_bits"),
        ("joint_entropy_bits","Entropía conjunta vs acierto (estados)","complete_pct"),
        ("cond_entropy_bits","Entropía condicional vs xT/pase (estados)","xt_per_pass")):
        src=exact if key=="diff" else by_state
        r,n=corr([(p[key],p[ykey]) for p in src])
        corrs.append({"group":lab,"key":key,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "completed":counts["completed"],"goals_tracked":counts["goals"],
      "limit_label":"Entropía del pase por estado del marcador previo (diferencial del equipo que pasa), distinta del estado en tiros/xG y de la entropía por equipo/jugador/posición/formación (212/216/220/224). Quien lidera suele ser mejor; estados extremos concentran minutos tardíos; periodo 5 excluido; abierto no es bueno.",
      "method":"Marcador actualizado en orden de evento (gol de tiro + Own Goal For); cada pase con su diferencial previo; H(origen,destino) y H(destino|origen) 3x3 por estado ≤−2/−1/0/+1/≥+2, colapsado, cruce con fase y diferencial exacto (200+)."},
      "league":league,"by_state":by_state,"by_collapsed":by_collapsed,
      "state_x_phase":cross,"by_exact_diff":exact,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_game_state.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"league",league); print(by_state); print(by_collapsed)
    print(cross); print(exact); print(corrs); print("->",dest)
if __name__=="__main__": main()
