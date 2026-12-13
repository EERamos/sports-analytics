#!/usr/bin/env python3
"""
Entropía del pase POR POSICIÓN exacta StatsBomb — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 212 fue equipo, 216 jugador (exceso vs equipo) y su
agregado por línea solo tenía 4 líneas (posición modal). Aquí el objeto es la
posición exacta registrada en cada pase (position.name del evento, no modal):
perfil conjunto/condicional por posición, exceso contra su línea y contra la
liga, pares izquierda/derecha y correlación volumen/acierto/xT entre posiciones.
Límites: la posición del evento aplana roles dentro del partido; n muy desigual
entre posiciones (entropía crece con n); canales sin afirmar izquierda/derecha
del campo; zonas 3x3 sin tracking; un torneo; abierto no es bueno; asociación.
Uso: python3 football/src/wc2022_pass_entropy_by_position.py
Salida: docs/data/wc2022_pass_entropy_position.json · Solo biblioteca estándar.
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
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in ev:
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            rows.append({"team":e["team"]["name"],"player":e["player"]["name"],
              "position":(e.get("position") or {}).get("name","?"),
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    league={"group":"Liga (todos)","line":"Liga",**profile(rows)}
    lg=defaultdict(list)
    for r in rows: lg[line(r["position"])].append(r)
    line_prof={ln:profile(s) for ln,s in lg.items()}
    by_line=[{"group":ln,"line":ln,**line_prof[ln]}
             for ln in ("Portero","Defensa","Mediocampo","Ataque") if ln in line_prof]
    pg=defaultdict(list)
    for r in rows: pg[r["position"]].append(r)
    positions=[]
    for pos,sel in pg.items():
        prof=profile(sel); lp=line_prof[line(pos)]
        positions.append({"position":pos,"group":pos,"line":line(pos),
          "players":len({r["player"] for r in sel}),
          "teams":len({r["team"] for r in sel}),**prof,
          "excess_vs_line_bits":round(prof["joint_entropy_bits"]-lp["joint_entropy_bits"],3),
          "excess_cond_vs_line_bits":round(prof["cond_entropy_bits"]-lp["cond_entropy_bits"],3),
          "excess_vs_league_bits":round(prof["joint_entropy_bits"]-league["joint_entropy_bits"],3)})
    positions.sort(key=lambda r:-r["joint_entropy_bits"])
    # Pares izquierda/derecha (simetría de rol, no del campo).
    by_name={p["position"]:p for p in positions}; pairs=[]
    for pos in sorted(by_name):
        if pos.startswith("Left "):
            right="Right "+pos[5:]
            if right in by_name:
                a,b=by_name[pos],by_name[right]
                pairs.append({"group":pos[5:],"left":pos,"right":right,
                  "left_passes":a["passes"],"right_passes":b["passes"],
                  "left_joint_bits":a["joint_entropy_bits"],
                  "right_joint_bits":b["joint_entropy_bits"],
                  "gap_left_minus_right_bits":round(a["joint_entropy_bits"]-b["joint_entropy_bits"],3),
                  "left_cond_bits":a["cond_entropy_bits"],
                  "right_cond_bits":b["cond_entropy_bits"]})
    qualified=[p for p in positions if p["passes"]>=500]
    corrs=[]
    for key,label,ykey in (
        ("passes","Pases vs entropía conjunta (posiciones 500+)","joint_entropy_bits"),
        ("joint_entropy_bits","Entropía conjunta vs acierto","complete_pct"),
        ("cond_entropy_bits","Entropía condicional vs xT/pase","xt_per_pass"),
        ("excess_vs_line_bits","Exceso vs línea vs xT/pase","xt_per_pass")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":label,"key":key,"r":r,"positions":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "completed":counts["completed"],"positions":len(positions),
      "positions_qualified":len(qualified),
      "limit_label":"Entropía por posición exacta del evento (no modal), distinta de 212 (equipo) y 216 (jugador; línea modal de 4). n desigual entre posiciones y la entropía crece con n; canales sin izquierda/derecha del campo; periodo 5 excluido; abierto no es bueno.",
      "method":"H(origen,destino) y H(destino|origen) por posición exacta; exceso contra línea y liga; pares Left/Right; correlaciones entre posiciones 500+."},
      "league":league,"by_line":by_line,"positions":positions,
      "left_right_pairs":pairs,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_position.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"league",league); print(by_line)
    print(positions[:8]); print(positions[-5:]); print(pairs); print(corrs)
    print("->",dest)
if __name__=="__main__": main()
