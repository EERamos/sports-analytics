#!/usr/bin/env python3
"""
Entropía de la mezcla por DÍA DE SEMANA, BIP — MLB 2026 (pivote día/noche).
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación de campos/pivote: se buscaron columnas día/noche/hora de
inicio en las 119 columnas del caché (day, night, start_time, game_time,
local_time...): CERO; solo game_date. Sin campo no hay pieza día/noche; se
declara el hueco y se pivota a lo derivable sin inventar: día de semana de
game_date, H(tipo) al contacto por día, fin de semana vs entre semana y
brecha por equipo (staff que lanza, home_team/inning_topbot).
Límites: BIP-condicional (sin whiffs/K/BB); el calendario mezcla rival,
parque, rotación y series (el día no se asigna al azar); dobles jornadas
quedan en su fecha; una temporada; asociación, no efecto del día.
Uso: python3 mlb/src/mlb_pitch_entropy_weekday_bip.py
Salida: docs/data/mlb_pitch_entropy_weekday.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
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
    DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
    league=Counter(); league_xw=[]; league_hr=[]
    total=0; excluded=Counter(); columns=None; fields=None; checked=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                fields=[c for c in columns if any(k in c.lower() for k in
                        ("day_night","night","start_time","game_time","local_time","first_pitch"))]
                assert "game_date" in columns
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("home_team") or not r.get("away_team"):
                    excluded["sin_tipo_o_equipo"]+=1; continue
                try: wd=datetime.date.fromisoformat((r.get("game_date") or "").strip()).weekday()
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                checked+=1
                side=DAYS[wd]
                team=r["home_team"] if (r.get("inning_topbot") or "").strip()=="Top" else r["away_team"]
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
    side_rows=[]
    for side in DAYS:
        if side not in sides: continue
        rec=row(side,sides[side],side_xw[side],side_hr[side])
        rec["weekday"]=side
        rec["excess_vs_league_bits"]=round(rec["entropy_bits"]-league_row["entropy_bits"],3)
        side_rows.append(rec)
    weekend_rows=[]
    for lab,days in (("Entre semana (lun–vie)",DAYS[:5]),("Fin de semana (sáb–dom)",DAYS[5:])):
        c=Counter(); xws=[]; hrs=[]
        for d in days: c.update(sides[d]); xws+=side_xw[d]; hrs+=side_hr[d]
        rec=row(lab,c,xws,hrs); rec["excess_vs_league_bits"]=round(rec["entropy_bits"]-league_row["entropy_bits"],3)
        weekend_rows.append(rec)
    teams=[]
    for team in sorted({t for t,_ in team_side}):
        agg={}
        for lab,days in (("weekday",DAYS[:5]),("weekend",DAYS[5:])):
            c=Counter(); xws=[]; hrs=[]
            for d in days:
                c.update(team_side.get((team,d),Counter())); xws+=team_xw.get((team,d),[]); hrs+=team_hr.get((team,d),[])
            agg[lab]=row(team,c,xws,hrs) if sum(c.values()) else None
        if not agg["weekday"] or not agg["weekend"]: continue
        rw,re_=agg["weekday"],agg["weekend"]
        teams.append({"group":team,"team":team,
          "bip_weekday":rw["bip"],"bip_weekend":re_["bip"],
          "entropy_weekday":rw["entropy_bits"],"entropy_weekend":re_["entropy_bits"],
          "entropy_gap_bits":round(re_["entropy_bits"]-rw["entropy_bits"],3),
          "top_weekday":rw["top_type"],"top_weekend":re_["top_type"],
          "xwoba_weekday":rw["xwoba"],"xwoba_weekend":re_["xwoba"],
          "xwoba_gap":round(re_["xwoba"]-rw["xwoba"],3) if rw["xwoba"] and re_["xwoba"] else None,
          "hr_weekday":rw["hr_share"],"hr_weekend":re_["hr_share"]})
    teams.sort(key=lambda x:-x["entropy_gap_bits"])
    qualified=[t for t in teams if min(t["bip_weekday"],t["bip_weekend"])>=1000]
    corrs=[]
    for key,lab,ykey in (
            ("entropy_weekday","Entropía entre semana vs fin de semana (equipos)","entropy_weekend"),
            ("entropy_gap_bits","Brecha finde−semana vs brecha xwOBA","xwoba_gap"),
            ("entropy_weekday","Entropía entre semana vs xwOBA entre semana","xwoba_weekday"),
            ("entropy_weekend","Entropía fin de semana vs xwOBA fin de semana","xwoba_weekend")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":lab,"key":f"{key}_vs_{ykey}","r":r,"teams":n})
    bip_total=sum(league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "day_night_fields":fields,"rows_checked":checked,
      "teams":len(teams),"teams_qualified":len(qualified),
      "excluded":dict(excluded),
      "weekday_definition":"Día de semana derivado de game_date (único campo temporal); no hay campo día/noche ni hora de inicio en las 119 columnas: hueco declarado, no imputado.",
      "limit_label":"Entropía por día de semana de game_date al contacto (BIP-condicional: sin whiffs/K/BB), pivote tras verificar cero campos día/noche/hora en 119 columnas. El calendario mezcla rival, parque y rotación; una temporada; asociación, no efecto del día.",
      "method":"Liga, por día y finde vs semana: H(tipo), exceso vs liga, composición, xwOBA y HR/BIP; por equipo que lanza finde vs semana (1,000+ BIP por tramo para correlaciones)."},
      "league":league_row,"by_weekday":side_rows,"weekend":weekend_rows,"teams":teams,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_weekday.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),fields,
          "checked",checked,"teams",len(teams),excluded)
    print(league_row); print(side_rows); print(weekend_rows); print(teams[:6]); print(teams[-6:])
    print(corrs); print("->",dest)
if __name__=="__main__": main()
