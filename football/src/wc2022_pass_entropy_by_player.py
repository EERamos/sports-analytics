#!/usr/bin/env python3
"""
Entropía del pase POR JUGADOR (exceso vs equipo + split-half) — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: la pieza 212 fue entropía de matriz por EQUIPO y su tabla
de pasadores 300+ solo ordenaba la conjunta cruda. Aquí el jugador es el
objeto: exceso de entropía contra su propio equipo (joint y condicional),
perfil por línea (posición modal StatsBomb), correlación volumen/xT y
persistencia split-half por partidos (primera mitad vs segunda mitad de sus
partidos, mín. 100 pases por mitad). Calificados: 200+ pases.
Límites: la entropía crece con n (sesgo de muestra finita) y con minutos;
posición modal aplana roles cambiantes; zonas 3x3 sin tracking; canales sin
izquierda/derecha; un torneo; abierto no es bueno; asociación.
Uso: python3 football/src/wc2022_pass_entropy_by_player.py
Salida: docs/data/wc2022_pass_entropy_player.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def line(pos):
    p=pos.lower()
    if "goalkeeper" in p: return "Portero"
    if "back" in p: return "Defensa"
    if "midfield" in p: return "Mediocampo"
    return "Ataque"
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
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    matches=sorted(matches,key=lambda m:(m["match_date"],m["match_id"]))
    rows=[]; counts=Counter()
    for mi,m in enumerate(matches):
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in ev:
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            rows.append({"team":e["team"]["name"],"player":e["player"]["name"],
              "position":(e.get("position") or {}).get("name","?"),
              "match_idx":mi,
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    league={"group":"Liga (todos)","line":"Liga",**profile(rows)}
    tg=defaultdict(list)
    for r in rows: tg[r["team"]].append(r)
    team_prof={t:profile(s) for t,s in tg.items()}
    pg=defaultdict(list)
    for r in rows: pg[r["player"]].append(r)
    players=[]
    for name,sel in pg.items():
        if len(sel)<200: continue
        team=Counter(r["team"] for r in sel).most_common(1)[0][0]
        pos=Counter(r["position"] for r in sel).most_common(1)[0][0]
        prof=profile(sel); tp=team_prof[team]
        # Split-half por partidos del jugador (orden cronológico del torneo).
        mids=sorted({r["match_idx"] for r in sel}); half=len(mids)//2
        first=[r for r in sel if r["match_idx"] in set(mids[:half])] if half else []
        second=[r for r in sel if r["match_idx"] in set(mids[half:])] if half else []
        sh1=round(entropy(Counter((r["oz"],r["dz"]) for r in first)),3) if len(first)>=100 else None
        sh2=round(entropy(Counter((r["oz"],r["dz"]) for r in second)),3) if len(second)>=100 else None
        players.append({"player":name,"group":name,"team":team,"position":pos,
          "line":line(pos),"matches":len(mids),**prof,
          "team_joint_bits":tp["joint_entropy_bits"],
          "excess_joint_bits":round(prof["joint_entropy_bits"]-tp["joint_entropy_bits"],3),
          "excess_cond_bits":round(prof["cond_entropy_bits"]-tp["cond_entropy_bits"],3),
          "split_first_bits":sh1,"split_second_bits":sh2,
          "split_first_passes":len(first),"split_second_passes":len(second)})
    players.sort(key=lambda r:-r["excess_joint_bits"])
    by_line=[]
    for ln in ("Portero","Defensa","Mediocampo","Ataque"):
        sel=[r for r in rows if line(r["position"])==ln]
        if sel: by_line.append({"group":ln,"line":ln,**profile(sel)})
    corrs=[]
    for key,label,ykey in (
        ("passes","Pases vs entropía conjunta (jugadores 200+)","joint_entropy_bits"),
        ("excess_joint_bits","Exceso vs equipo vs xT/pase","xt_per_pass"),
        ("excess_cond_bits","Exceso condicional vs xT/pase","xt_per_pass"),
        ("joint_entropy_bits","Entropía conjunta vs acierto","complete_pct"),
        ("split_first_bits","Split-half conjunta 1ª vs 2ª mitad (persistencia)","split_second_bits")):
        r,n=corr([(p[key],p[ykey]) for p in players])
        corrs.append({"group":label,"key":key,"r":r,"players":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "completed":counts["completed"],"players_qualified":len(players),
      "players_split_half":sum(1 for p in players if p["split_first_bits"] is not None and p["split_second_bits"] is not None),
      "limit_label":"Entropía por jugador como exceso contra su equipo + split-half por partidos, distinta de 212 (equipo; pasadores solo en conjunta cruda). La entropía crece con n/minutos; posición modal; canales sin izquierda/derecha; periodo 5 excluido; abierto no es bueno.",
      "method":"Jugadores 200+ pases: H(origen,destino), H(destino|origen), exceso vs equipo, línea por posición modal, split-half por partidos (100+ por mitad)."},
      "league":league,"by_line":by_line,"correlations":corrs,"players":players}
    dest=REPO/"docs/data/wc2022_pass_entropy_player.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"league",league); print(by_line); print(corrs)
    print(players[:6]); print(players[-4:]); print("->",dest)
if __name__=="__main__": main()
