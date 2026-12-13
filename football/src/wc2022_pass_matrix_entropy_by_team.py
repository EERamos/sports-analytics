#!/usr/bin/env python3
"""
Entropía de la matriz de pase POR EQUIPO — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: matriz (208) fue la conjunta 9x9 de LIGA y entropía
condicional por origen de liga; su tabla de equipos solo traía entropía
marginal de destino. Aquí por equipo: entropía conjunta H(origen,destino)
sobre 81 celdas, H(destino|origen), información mutua origen-destino,
celdas efectivas y celda dominante; pasadores 300+ igual.
Límites: volumen/minutos confunden (en los datos, más pases = MENOS
entropía conjunta, r=-0.602: los que avanzan juegan más estructurado); zonas 3x3 sin tracking; canales sin izquierda/derecha; un
torneo; asociación, no calidad (abierto != bueno).
Uso: python3 football/src/wc2022_pass_matrix_entropy_by_team.py
Salida: docs/data/wc2022_pass_matrix_entropy_team.json · Solo biblioteca estándar.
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
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest)
    cond=hj-ho; top=joint.most_common(1)[0]
    return {"passes":len(sel),"joint_entropy_bits":round(hj,3),
      "effective_cells":round(2**hj,1),"origin_entropy_bits":round(ho,3),
      "dest_entropy_bits":round(hd,3),"cond_entropy_bits":round(cond,3),
      "mutual_info_bits":round(hd-cond,3),"cells_used":len(joint),
      "top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter(); team_matches=defaultdict(set)
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in ev:
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            team_matches[e["team"]["name"]].add(m["match_id"])
            rows.append({"team":e["team"]["name"],"passer":e["player"]["name"],
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    league={"group":"Liga (todos los equipos)",**profile(rows)}
    tg=defaultdict(list)
    for r in rows: tg[r["team"]].append(r)
    teams=[]
    for name,sel in tg.items():
        teams.append({"group":name,"team":name,
          "matches":len(team_matches[name]),**profile(sel)})
    teams.sort(key=lambda r:-r["joint_entropy_bits"])
    pg=defaultdict(list)
    for r in rows: pg[r["passer"]].append(r)
    passers=[{"passer":n,**profile(s)} for n,s in pg.items() if len(s)>=300]
    passers.sort(key=lambda r:-r["joint_entropy_bits"])
    # Contraste por volumen: la entropía conjunta premia jugar más.
    by_volume=[]
    for label,lo,hi in (("3 partidos",3,4),("4 partidos",4,5),
                        ("5 partidos",5,6),("6–7 partidos",6,8)):
        sel=[t for t in teams if lo<=t["matches"]<hi]
        if sel: by_volume.append({"group":label,"teams":len(sel),
          "passes_mean":round(statistics.mean(t["passes"] for t in sel)),
          "joint_entropy_bits":round(statistics.mean(t["joint_entropy_bits"] for t in sel),3),
          "cond_entropy_bits":round(statistics.mean(t["cond_entropy_bits"] for t in sel),3),
          "mutual_info_bits":round(statistics.mean(t["mutual_info_bits"] for t in sel),3)})
    corrs=[]
    for key,label in (("joint_entropy_bits","Entropía conjunta vs xT/pase (equipos)"),
                      ("cond_entropy_bits","Entropía condicional vs xT/pase (equipos)"),
                      ("mutual_info_bits","Información mutua vs xT/pase (equipos)"),
                      ("passes","Pases vs entropía conjunta (equipos)")):
        ykey="joint_entropy_bits" if key=="passes" else "xt_per_pass"
        r,n=corr([(t[key],t[ykey]) for t in teams])
        corrs.append({"group":label,"key":key,"r":r,"teams":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "completed":counts["completed"],"teams":len(teams),
      "passers_qualified":len(passers),
      "limit_label":"Entropía conjunta/condicional de la matriz 9x9 POR EQUIPO, distinta de 208 (matriz de liga; equipos solo con marginal de destino). Volumen/partidos confunden (más pases, menos entropía: r=-0.602); canales sin afirmar izquierda/derecha; periodo 5 excluido; abierto no es bueno; un torneo.",
      "method":"Por equipo y pasador 300+: H(origen,destino) 81 celdas, H(destino|origen), información mutua, celdas efectivas/usadas y celda dominante; contraste por partidos jugados."},
      "league":league,"teams":teams,"by_volume":by_volume,
      "correlations":corrs,"passers":passers}
    dest=REPO/"docs/data/wc2022_pass_matrix_entropy_team.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"league",league)
    print(teams[:6]); print(teams[-4:]); print(by_volume); print(corrs)
    print(passers[:5]); print("->",dest)
if __name__=="__main__": main()
