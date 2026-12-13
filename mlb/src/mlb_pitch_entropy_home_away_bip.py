#!/usr/bin/env python3
"""
Entropía de la mezcla LOCAL vs VISITANTE (lado que lanza), BIP — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: entropía 191/195 global, 199/203 conteo, 207/211/215/
219/223 marginales de estado, 227 parque proxy (home_team como sede). Aquí el
eje es el lado que lanza: inning_topbot verificado (Top = batea el visitante,
lanza el local; Bot = batea el local, lanza el visitante), H(tipo) al
contacto por lado, por equipo en casa vs fuera (mismo staff, otra sede) y
persistencia casa-fuera entre equipos. BIP-condicional declarado: no es todo
lo que se lanza (sin whiffs/K/BB); la mezcla al contacto mezcla staff, rival
y parque, y casa/fuera de un equipo no comparten rivales ni parques.
Límites: una temporada, composición confunde; asociación, no ventaja de local.
Uso: python3 mlb/src/mlb_pitch_entropy_home_away_bip.py
Salida: docs/data/mlb_pitch_entropy_home_away.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def entropy(counter):
    n=sum(counter.values())
    if not n: return None
    return -sum((c/n)*math.log2(c/n) for c in counter.values() if c>0)
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def row(label,counter,xws,hrs):
    n=sum(counter.values()); h=entropy(counter); top=counter.most_common(1)[0]
    return {"group":label,"bip":n,"entropy_bits":round(h,3),
      "effective_types":round(2**h,2),"top_type":top[0],
      "top_share":round(top[1]/n,4),
      "mix":{k:round(v/n,4) for k,v in counter.most_common()},
      "xwoba":round(statistics.mean(xws),3) if xws else None,
      "hr_share":round(statistics.mean(hrs),4) if hrs else None}
def main():
    sides=defaultdict(Counter); side_xw=defaultdict(list); side_hr=defaultdict(list)
    team_side=defaultdict(Counter); team_xw=defaultdict(list); team_hr=defaultdict(list)
    league=Counter(); league_xw=[]; league_hr=[]
    total=0; excluded=Counter(); columns=None; fields=None; checked=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                fields=[c for c in columns if c in
                        ("home_team","away_team","inning_topbot","pitch_type")]
                assert set(fields)=={"home_team","away_team","inning_topbot","pitch_type"}
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("home_team") or not r.get("away_team"):
                    excluded["sin_tipo_o_equipo"]+=1; continue
                topbot=(r.get("inning_topbot") or "").strip()
                if topbot not in ("Top","Bot"):
                    excluded["sin_topbot"]+=1; continue
                checked+=1
                # Top: batea visitante -> lanza el local. Bot: lanza el visitante.
                side="local" if topbot=="Top" else "visitante"
                team=r["home_team"] if side=="local" else r["away_team"]
                pt=r["pitch_type"]
                sides[side][pt]+=1; league[pt]+=1
                team_side[(team,side)][pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                hr=1 if r["events"]=="home_run" else 0
                side_hr[side].append(hr); league_hr.append(hr)
                team_hr[(team,side)].append(hr)
                if xw is not None:
                    side_xw[side].append(xw); league_xw.append(xw)
                    team_xw[(team,side)].append(xw)
    league_row=row("Liga (todos)",league,league_xw,league_hr)
    labels={"local":"Lanza el local (Top)","visitante":"Lanza el visitante (Bot)"}
    side_rows=[]
    for side in ("local","visitante"):
        rec=row(labels[side],sides[side],side_xw[side],side_hr[side])
        rec["side"]=side
        rec["excess_vs_league_bits"]=round(rec["entropy_bits"]-league_row["entropy_bits"],3)
        side_rows.append(rec)
    teams=[]
    for team in sorted({t for t,_ in team_side}):
        if (team,"local") not in team_side or (team,"visitante") not in team_side: continue
        rh=row(team,team_side[(team,"local")],team_xw[(team,"local")],team_hr[(team,"local")])
        ra=row(team,team_side[(team,"visitante")],team_xw[(team,"visitante")],team_hr[(team,"visitante")])
        teams.append({"group":team,"team":team,
          "bip_home":rh["bip"],"bip_away":ra["bip"],
          "entropy_home":rh["entropy_bits"],"entropy_away":ra["entropy_bits"],
          "entropy_gap_bits":round(rh["entropy_bits"]-ra["entropy_bits"],3),
          "top_home":rh["top_type"],"top_away":ra["top_type"],
          "xwoba_home":rh["xwoba"],"xwoba_away":ra["xwoba"],
          "xwoba_gap":round(rh["xwoba"]-ra["xwoba"],3) if rh["xwoba"] and ra["xwoba"] else None,
          "hr_home":rh["hr_share"],"hr_away":ra["hr_share"]})
    teams.sort(key=lambda x:-x["entropy_gap_bits"])
    qualified=[t for t in teams if min(t["bip_home"],t["bip_away"])>=1000]
    corrs=[]
    for key,lab,ykey in (
            ("entropy_home","Entropía en casa vs fuera (equipos)","entropy_away"),
            ("entropy_gap_bits","Brecha casa−fuera vs brecha xwOBA","xwoba_gap"),
            ("entropy_home","Entropía en casa vs xwOBA en casa","xwoba_home"),
            ("entropy_away","Entropía fuera vs xwOBA fuera","xwoba_away")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":lab,"key":f"{key}_vs_{ykey}","r":r,"teams":n})
    bip_total=sum(league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "side_fields":fields,"rows_checked":checked,
      "teams":len(teams),"teams_qualified":len(qualified),
      "excluded":dict(excluded),
      "side_definition":"Lado que lanza: inning_topbot=Top -> lanza el local (home_team); Bot -> lanza el visitante (away_team). El espejo bateador es la misma partición invertida y no se duplica.",
      "limit_label":"Entropía por lado que lanza, local vs visitante, al contacto (BIP-condicional: sin whiffs/K/BB), distinta de 227 (parque proxy home_team como sede) y de los marginales de estado. Casa/fuera de un equipo no comparten rivales ni parques; una temporada; asociación, no ventaja de local.",
      "method":"Liga y por lado: H(tipo), exceso vs liga, composición, xwOBA y HR/BIP; por equipo casa vs fuera (1,000+ BIP por lado para correlaciones)."},
      "league":league_row,"by_side":side_rows,"teams":teams,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_home_away.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),fields,
          "checked",checked,"teams",len(teams),excluded)
    print(league_row); print(side_rows); print(teams[:6]); print(teams[-6:])
    print(corrs); print("->",dest)
if __name__=="__main__": main()
