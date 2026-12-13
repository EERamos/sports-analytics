#!/usr/bin/env python3
"""
Entropía de la mezcla por MES, BIP — MLB 2026 + persistencia equipo-mes.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (game_date verificado).
Verificación/pivote: 235 fue día de semana y 213 entrada; el mes de game_date
no se había usado como eje de entropía. Aquí H(tipo) al contacto por mes
(marzo/septiembre parciales declarados), composición, y persistencia por
equipo que lanza: meses adyacentes y primera vs segunda mitad de temporada.
Límites: BIP-condicional (sin whiffs/K/BB/tomas); el mes mezcla clima,
rotación, rival y parque; marzo arranca el 25 y septiembre cierra el 27 en
la caché; una temporada; asociación, no efecto del mes.
Uso: python3 mlb/src/mlb_pitch_entropy_by_month_bip.py
Salida: docs/data/mlb_pitch_entropy_month.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
MONTHS=[(3,"Marzo (desde 25)"),(4,"Abril"),(5,"Mayo"),(6,"Junio"),(7,"Julio"),(8,"Agosto"),(9,"Septiembre (hasta 27)")]
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def row(label,counter,xws,hrs):
    n=sum(counter.values()); h=entropy(counter); top=counter.most_common(1)[0]
    return {"group":label,"bip":n,"entropy_bits":round(h,3),"effective_types":round(2**h,2),
      "top_type":top[0],"top_share":round(top[1]/n,4),
      "mix":{k:round(v/n,4) for k,v in counter.most_common()},
      "xwoba":round(statistics.mean(xws),3) if xws else None,
      "hr_share":round(statistics.mean(hrs),4) if hrs else None}
def main():
    sides=defaultdict(Counter); sx=defaultdict(list); sh=defaultdict(list)
    team_month=defaultdict(Counter); league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None; dates=[]
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames; assert "game_date" in columns and "pitch_type" in columns
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("home_team") or not r.get("away_team"):
                    excluded["sin_tipo_o_equipo"]+=1; continue
                try: d=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                dates.append(d); m=d.month
                team=r["home_team"] if (r.get("inning_topbot") or "").strip()=="Top" else r["away_team"]
                pt=r["pitch_type"]; sides[m][pt]+=1; league[pt]+=1; team_month[(team,m)][pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                sh[m].append(hr); lh.append(hr)
                if xw is not None: sx[m].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    by_month=[]
    for m,lab in MONTHS:
        if m not in sides: continue
        rec=row(lab,sides[m],sx[m],sh[m]); rec["month"]=m; rec["month_label"]=lab
        rec["excess_vs_league_bits"]=round(rec["entropy_bits"]-league_row["entropy_bits"],3)
        by_month.append(rec)
    # Persistencia equipo: adyacentes (abr-may, may-jun, jun-jul, jul-ago, ago-sep) y mitades
    def team_ent(team,months):
        c=Counter()
        for m in months: c.update(team_month.get((team,m),Counter()))
        return (entropy(c),sum(c.values())) if sum(c.values()) else (None,0)
    teams=sorted({t for t,_ in team_month})
    team_rows=[]
    for team in teams:
        e1,n1=team_ent(team,(3,4,5,6)); e2,n2=team_ent(team,(7,8,9))
        if e1 is None or e2 is None: continue
        monthly={str(m):(round(team_ent(team,(m,))[0],3) if team_ent(team,(m,))[0] is not None else None) for m,_ in MONTHS}
        team_rows.append({"group":team,"team":team,"bip_first":n1,"bip_second":n2,
          "entropy_first":round(e1,3),"entropy_second":round(e2,3),
          "entropy_gap_bits":round(e2-e1,3),"monthly_entropy":monthly})
    team_rows.sort(key=lambda x:-x["entropy_gap_bits"])
    corrs=[]
    r,n=corr([(t["entropy_first"],t["entropy_second"]) for t in team_rows])
    corrs.append({"group":"Equipo: 1ª mitad (mar–jun) vs 2ª (jul–sep)","key":"halves","r":r,"teams":n})
    adj=[]
    for (m1,_),(m2,_) in zip(MONTHS[1:],MONTHS[2:]):
        pairs=[]
        for team in teams:
            a,na=team_ent(team,(m1,)); b,nb=team_ent(team,(m2,))
            if a is not None and b is not None and min(na,nb)>=300: pairs.append((a,b))
        r,n=corr(pairs); adj.append({"group":f"Equipo: mes {m1} vs mes {m2}","key":f"m{m1}_m{m2}","r":r,"teams":n})
    corrs+=adj
    r,n=corr([(x["month"],x["entropy_bits"]) for x in by_month if x["month"] not in (3,9)])
    corrs.append({"group":"Mes (abr–ago) vs entropía de liga","key":"month_trend","r":r,"groups":n})
    bip=sum(league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "date_min":str(min(dates)),"date_max":str(max(dates)),"teams":len(team_rows),
      "limit_label":"Entropía por mes de game_date al contacto (BIP-condicional: sin whiffs/K/BB), distinta de 235 (día de semana) y 213 (entrada). Marzo desde el 25 y septiembre hasta el 27: parciales. El mes mezcla clima, rotación y rival; una temporada.",
      "method":"H(tipo) por mes con composición/xwOBA/HR; persistencia por equipo que lanza: mitades mar–jun vs jul–sep y meses adyacentes abr–sep (300+ BIP por mes)."},
      "league":league_row,"by_month":by_month,"teams":team_rows,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),excluded,min(dates),max(dates))
    print(league_row); print(by_month); print(team_rows[:6]); print(team_rows[-6:]); print(corrs); print("->",dest)
if __name__=="__main__": main()
