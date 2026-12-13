#!/usr/bin/env python3
"""
Matriz origen->destino del pase — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: zona receptor (200) fue marginal de destino 3x3 y zona
origen (204) marginal de origen 3x3; ninguna cruzó ambas. Aquí la matriz
conjunta 9x9 (origen tercio x canal -> destino tercio x canal), matrices
tercio->tercio y canal->canal, entropía condicional del destino dado el
origen y equipos/pasadores por concentración de destino.
Límites: zonas registradas sin tracking; canales A/central/B sin afirmar
izquierda/derecha; un torneo; asociación (la celda refleja dónde el equipo
ya logró estar y a dónde pudo ir).
Uso: python3 football/src/wc2022_pass_origin_destination_matrix.py
Salida: docs/data/wc2022_pass_matrix.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def entropy(counter):
    n=sum(counter.values())
    return -sum((c/n)*math.log2(c/n) for c in counter.values() if c>0) if n else None
def agg(sel,denom):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share_of_origin":round(n/denom,4) if denom else None,
      "share_total":round(n/TOTAL,4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_attempt":round(statistics.mean(r["xt"] for r in sel),4),
      "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
      "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        poss_shots=defaultdict(list)
        for i,e in enumerate(ev):
            if e.get("period",5)>=5: continue
            if e["type"]["name"]=="Shot" and (e.get("shot") or {}).get("type",{}).get("name")!="Penalty":
                poss_shots[e.get("possession")].append((i,(e.get("shot") or {}).get("statsbomb_xg") or 0.0))
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            rows.append({"team":e["team"]["name"],"passer":e["player"]["name"],
              "ot":third(loc[0]),"oc":channel(loc[1]),"dt":third(end[0]),"dc":channel(end[1]),
              "length":p.get("length") or ((end[0]-loc[0])**2+(end[1]-loc[1])**2)**.5,
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots)})
    assert counts["passes"]==TOTAL, counts
    zones=[(t,c) for t in THIRDS for c in CHANNELS]
    origin_totals={(t,c):sum(1 for r in rows if r["ot"]==t and r["oc"]==c) for t,c in zones}
    matrix=[]
    for ot,oc in zones:
        for dt,dc in zones:
            sel=[r for r in rows if r["ot"]==ot and r["oc"]==oc and r["dt"]==dt and r["dc"]==dc]
            matrix.append({"group":f"{ot} · {oc} → {dt} · {dc}",
              "origin":f"{ot} · {oc}","dest":f"{dt} · {dc}",
              **agg(sel,origin_totals[(ot,oc)])})
    third_matrix=[]
    for ot in THIRDS:
        denom=sum(1 for r in rows if r["ot"]==ot)
        for dt in THIRDS:
            sel=[r for r in rows if r["ot"]==ot and r["dt"]==dt]
            third_matrix.append({"group":f"{ot} → {dt}","origin":ot,"dest":dt,
                                 **agg(sel,denom)})
    channel_matrix=[]
    for oc in CHANNELS:
        denom=sum(1 for r in rows if r["oc"]==oc)
        for dc in CHANNELS:
            sel=[r for r in rows if r["oc"]==oc and r["dc"]==dc]
            channel_matrix.append({"group":f"{oc} → {dc}","origin":oc,"dest":dc,
                                   **agg(sel,denom)})
    cond_entropy=[]
    for ot,oc in zones:
        sel=[r for r in rows if r["ot"]==ot and r["oc"]==oc]
        dest_counter=Counter(f"{r['dt']} · {r['dc']}" for r in sel)
        h=entropy(dest_counter); top=dest_counter.most_common(1)[0]
        cond_entropy.append({"group":f"Destino desde {ot} · {oc}","origin":f"{ot} · {oc}",
          "n":len(sel),"entropy_bits":round(h,3),"effective_dests":round(2**h,2),
          "top_dest":top[0],"top_dest_share":round(top[1]/len(sel),4),
          "same_zone_share":round(dest_counter[f"{ot} · {oc}"]/len(sel),4)})
    # Diagonal y saltos de tercio en la liga
    diag=[r for r in rows if r["ot"]==r["dt"] and r["oc"]==r["dc"]]
    jump={f"{a}->{b}":sum(1 for r in rows if r["ot"]==a and r["dt"]==b)
          for a in THIRDS for b in THIRDS}
    team_groups=defaultdict(list)
    for r in rows: team_groups[r["team"]].append(r)
    teams=[]
    for name,sel in team_groups.items():
        att=[r for r in sel if r["ot"]=="Ataque"]
        teams.append({"team":name,"passes":len(sel),
          "same_zone_share":round(statistics.mean(r["ot"]==r["dt"] and r["oc"]==r["dc"] for r in sel),4),
          "forward_third_share":round(statistics.mean(THIRDS.index(r["dt"])>THIRDS.index(r["ot"]) for r in sel),4),
          "back_third_share":round(statistics.mean(THIRDS.index(r["dt"])<THIRDS.index(r["ot"]) for r in sel),4),
          "att_to_att_share":round(statistics.mean(r["dt"]=="Ataque" for r in att),4) if att else None,
          "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4),
          "dest_entropy_bits":round(entropy(Counter(f"{r['dt']} · {r['dc']}" for r in sel)),3)})
    teams.sort(key=lambda r:-r["forward_third_share"])
    pas_groups=defaultdict(list)
    for r in rows: pas_groups[r["passer"]].append(r)
    passers=[]
    for name,sel in pas_groups.items():
        if len(sel)>=300:
            passers.append({"passer":name,"passes":len(sel),
              "same_zone_share":round(statistics.mean(r["ot"]==r["dt"] and r["oc"]==r["dc"] for r in sel),4),
              "forward_third_share":round(statistics.mean(THIRDS.index(r["dt"])>THIRDS.index(r["ot"]) for r in sel),4),
              "dest_entropy_bits":round(entropy(Counter(f"{r['dt']} · {r['dc']}" for r in sel)),3),
              "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4)})
    passers.sort(key=lambda r:-r["dest_entropy_bits"])
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"completed":counts["completed"],
      "same_zone_n":len(diag),"third_jumps":jump,"passers_qualified":len(passers),
      "limit_label":"Matriz conjunta origen 3x3 -> destino 3x3 (81 celdas), distinta de 200 (marginal destino) y 204 (marginal origen). Canales sin afirmar izquierda/derecha; periodo 5 excluido; xT no completado suma 0; un torneo.",
      "method":"Celdas con cuota del origen, acierto, xT/intento, tiro/xG posterior; entropía condicional del destino por origen; equipos y pasadores 300+ por concentración."},
      "matrix":matrix,"third_matrix":third_matrix,"channel_matrix":channel_matrix,
      "cond_entropy":cond_entropy,"teams":teams,"passers":passers}
    dest=REPO/"docs/data/wc2022_pass_matrix.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"diag",len(diag),jump)
    for k in ("third_matrix","channel_matrix","cond_entropy","teams","passers"):
        print(k,out[k][:12])
    print("matrix top xt",sorted(matrix,key=lambda r:-(r.get("xt_per_attempt") or -9))[:8])
    print("->",dest)
if __name__=="__main__": main()
