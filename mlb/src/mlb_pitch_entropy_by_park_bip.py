#!/usr/bin/env python3
"""
Entropía de la mezcla por PARQUE (proxy home_team), BIP — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: entropía 191/195 global, 199/203 conteo, 207/211/215/219/
223 marginales de estado; parques fue jonrones (39) y distancia (143), no
mezcla. Aquí H(tipo de lanzamiento) al contacto por parque proxy = home_team
(la caché no trae nombre de estadio: equipos que comparten/alternan sede quedan
mezclados y se declara), exceso contra la liga, composición (FF/EP/FA…),
xwOBA/HR al contacto y persistencia split-half cronológica por parque.
BIP-condicional declarado: no es todo lo que se lanza (sin whiffs/K/BB); la
mezcla al contacto mezcla staff local, visitantes y clima del parque.
Límites: proxy home_team, una temporada, composición de lanzadores confunde;
asociación, no efecto del parque.
Uso: python3 mlb/src/mlb_pitch_entropy_by_park_bip.py
Salida: docs/data/mlb_pitch_entropy_park.json · Solo biblioteca estándar.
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
    return {"group":label,"park":label,"bip":n,"entropy_bits":round(h,3),
      "effective_types":round(2**h,2),"top_type":top[0],
      "top_share":round(top[1]/n,4),
      "mix":{k:round(v/n,4) for k,v in counter.most_common()},
      "xwoba":round(statistics.mean(xws),3) if xws else None,
      "hr_share":round(statistics.mean(hrs),4) if hrs else None}
def main():
    parks=defaultdict(Counter); park_xw=defaultdict(list); park_hr=defaultdict(list)
    park_rows=defaultdict(list)  # (fecha, tipo) para split-half cronológico
    league=Counter(); league_xw=[]; league_hr=[]
    total=0; excluded=Counter(); columns=None; fields=None; checked=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                fields=[c for c in columns if c in ("home_team","pitch_type","game_date")]
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("home_team"):
                    excluded["sin_tipo_o_parque"]+=1; continue
                checked+=1
                park=r["home_team"]; pt=r["pitch_type"]
                parks[park][pt]+=1; league[pt]+=1
                park_rows[park].append((r.get("game_date") or "",pt))
                xw=num(r.get("estimated_woba_using_speedangle"))
                hr=1 if r["events"]=="home_run" else 0
                park_hr[park].append(hr); league_hr.append(hr)
                if xw is not None:
                    park_xw[park].append(xw); league_xw.append(xw)
    league_row=row("Liga (todos)",league,league_xw,league_hr)
    park_rows_out=[]
    for park,counter in parks.items():
        rec=row(park,counter,park_xw[park],park_hr[park])
        rec["excess_vs_league_bits"]=round(rec["entropy_bits"]-league_row["entropy_bits"],3)
        dated=sorted(park_rows[park]); half=len(dated)//2
        h1=entropy(Counter(t for _,t in dated[:half]))
        h2=entropy(Counter(t for _,t in dated[half:]))
        rec["entropy_half1"]=round(h1,3); rec["entropy_half2"]=round(h2,3)
        park_rows_out.append(rec)
    park_rows_out.sort(key=lambda r:-r["entropy_bits"])
    qualified=[p for p in park_rows_out if p["bip"]>=1000]
    corrs=[]
    for key,lab,ykey in (
            ("entropy_bits","Entropía del parque vs xwOBA al contacto","xwoba"),
            ("entropy_bits","Entropía del parque vs cuota HR/BIP","hr_share"),
            ("entropy_half1","Split-half cronológico (mitad 1 vs 2)","entropy_half2"),
            ("bip","BIP vs entropía (parques 1,000+)","entropy_bits")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":lab,"key":f"{key}_vs_{ykey}","r":r,"parks":n})
    bip_total=sum(league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "park_fields":fields,"rows_checked":checked,
      "parks":len(park_rows_out),"parks_qualified":len(qualified),
      "excluded":dict(excluded),
      "park_proxy":"Parque = home_team (la caché no trae nombre de estadio; sedes compartidas/alternas quedan mezcladas).",
      "limit_label":"Entropía por parque proxy (home_team) al contacto (BIP-condicional: sin whiffs/K/BB), distinta de los marginales de estado 207/211/215/219/223 y de parques en jonrones (39)/distancia (143). La mezcla mezcla staff local, visitantes y clima; una temporada; asociación, no efecto del parque.",
      "method":"Liga y por parque: H(tipo), exceso vs liga, composición, xwOBA y HR/BIP; split-half cronológico por parque; correlaciones entre parques 1,000+ BIP."},
      "league":league_row,"parks":park_rows_out,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_park.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),fields,
          "checked",checked,"parks",len(park_rows_out),excluded)
    print(league_row); print(park_rows_out[:6]); print(park_rows_out[-6:])
    print(corrs); print("->",dest)
if __name__=="__main__": main()
