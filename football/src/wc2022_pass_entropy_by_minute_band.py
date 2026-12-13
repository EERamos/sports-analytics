#!/usr/bin/env python3
"""
Entropía del pase POR BANDA DE MINUTO StatsBomb — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: entropía 212/216/220/224/228 fue equipo/jugador/
posición/formación/estado (228 cruzó estado x fase gruesa 0-30/30-60/60-75/
75+, no el marginal por reloj). Aquí bandas de 15' por minuto del evento
(0-14 ... 75-89, 90+ reglamentario, prórroga por periodo) con H(origen,
destino) 3x3, acierto, xT y brecha tardía por equipo.
Límites: el reloj mezcla marcador, cambios, fatiga y selección de partidos
que llegan a prórroga; bandas tardías concentran estados extremos; un
torneo; abierto no es bueno; asociación, no efecto del minuto.
Uso: python3 football/src/wc2022_pass_entropy_by_minute_band.py
Salida: docs/data/wc2022_pass_entropy_minute_band.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
BANDS=["0–14","15–29","30–44","45–59","60–74","75–89","90+ reg.","Prórroga 1","Prórroga 2"]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def band_of(e):
    if e["period"]==3: return "Prórroga 1"
    if e["period"]==4: return "Prórroga 2"
    m=e["minute"]
    if m>=90: return "90+ reg."
    return BANDS[min(5,m//15)]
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
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            rows.append({"team":e["team"]["name"],"band":band_of(e),"period":e["period"],
              "minute":e["minute"]+e["second"]/60,
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    league={"group":"Liga (todos)",**profile(rows)}
    by_band=[]
    for lab in BANDS:
        sel=[r for r in rows if r["band"]==lab]
        if sel: by_band.append({"group":lab,"band":lab,"teams":len({r["team"] for r in sel}),**profile(sel),"excess_vs_first_bits":None})
    first=by_band[0]
    for x in by_band: x["excess_vs_first_bits"]=round(x["joint_entropy_bits"]-first["joint_entropy_bits"],3)
    by_period=[]
    for per,lab in ((1,"1ª parte"),(2,"2ª parte"),(3,"Prórroga 1"),(4,"Prórroga 2")):
        sel=[r for r in rows if r["period"]==per]
        if sel: by_period.append({"group":lab,"period":per,**profile(sel)})
    reg=[x for x in by_band if x["band"] not in ("Prórroga 1","Prórroga 2")]
    corrs=[]
    for lab,pairs in (("Banda (orden) vs entropía conjunta, reglamentario",[(i,x["joint_entropy_bits"]) for i,x in enumerate(reg)]),
                      ("Entropía conjunta vs acierto (bandas)",[(x["joint_entropy_bits"],x["complete_pct"]) for x in by_band]),
                      ("Entropía condicional vs xT/pase (bandas)",[(x["cond_entropy_bits"],x["xt_per_pass"]) for x in by_band])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    teams=[]
    for team in sorted({r["team"] for r in rows}):
        early=[r for r in rows if r["team"]==team and r["band"] in ("0–14","15–29")]
        late=[r for r in rows if r["team"]==team and r["band"] in ("75–89","90+ reg.")]
        if min(len(early),len(late))>=300:
            pe,pl=profile(early),profile(late)
            teams.append({"group":team,"team":team,"passes_early":len(early),"passes_late":len(late),
              "entropy_early":pe["joint_entropy_bits"],"entropy_late":pl["joint_entropy_bits"],
              "entropy_gap_bits":round(pl["joint_entropy_bits"]-pe["joint_entropy_bits"],3),
              "complete_early":pe["complete_pct"],"complete_late":pl["complete_pct"],
              "complete_gap_pp":round(100*(pl["complete_pct"]-pe["complete_pct"]),2)})
    teams.sort(key=lambda x:-x["entropy_gap_bits"])
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"completed":counts["completed"],
      "limit_label":"Entropía del pase por banda de minuto de 15' (90+ reglamentario y prórroga por periodo separados), distinta de 228 (estado, con cruce de fase gruesa) y de 212/216/220/224. El reloj mezcla marcador, cambios y fatiga; prórroga es selección de partidos empatados; periodo 5 excluido; abierto no es bueno.",
      "method":"Cada pase en su banda por minute/period; H(origen,destino) y H(destino|origen) 3x3 por banda y periodo; brecha 75+ vs 0-29 por equipo (300+ pases por tramo)."},
      "league":league,"by_band":by_band,"by_period":by_period,"teams":teams,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_minute_band.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"league",league); print(by_band); print(by_period)
    print(teams[:5]); print(teams[-5:]); print(corrs); print("->",dest)
if __name__=="__main__": main()
