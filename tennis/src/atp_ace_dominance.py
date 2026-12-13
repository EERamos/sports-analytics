#!/usr/bin/env python3
"""
Persistencia de aces e índice de dominio al saque — ATP.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados por partido, sin fecha exacta.

Verificación de campos: w_ace/l_ace, df, svpt, 1stIn, 1stWon, 2ndWon,
SvGms, bpFaced/bpSaved y altura (winner_ht/loser_ht, cm) por
jugador-partido. NO hay velocidad ni dirección del saque ni secuencia:
«dominio» aquí es contable (aces, diferencial ace-DF y puntos de saque
ganados), no medición del golpe. Altura con huecos: se cuenta cobertura.

Método (propio, declarado)
--------------------------
- Ace% = ace/svpt; diferencial = (ace-df)/svpt; cuota ace de los puntos
  de saque ganados; hold exacto del agregado (breaks=bpFaced-bpSaved).
- Índice de dominio (editorial, transparente): media de tres z-scores
  entre jugadores 5,000+ svpt de ace%, diferencial ace-DF y % puntos de
  saque ganados. Es ordenación descriptiva, no modelo causal.
- Persistencia anual (1,500+ svpt/año) de ace%, diferencial e índice
  por componentes; quintiles de ace% jugador-año -> año siguiente.
- Cortes superficie/nivel/año/ganador-perdedor y bandas de altura.
Límites: agregado CC BY-NC-SA corte 2026-05-25; sin velocidad/dirección/
secuencia; altura incompleta; asociación.
Uso: python3 tennis/src/atp_ace_dominance.py
Salida: docs/data/atp_ace_dominance.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def agg(rows):
    svpt=sum(r["svpt"] for r in rows); ace=sum(r["ace"] for r in rows)
    df=sum(r["df"] for r in rows); won=sum(r["first_won"]+r["second_won"] for r in rows)
    svg=sum(r["sv_games"] for r in rows); breaks=sum(r["bp_faced"]-r["bp_saved"] for r in rows)
    return {"player_matches":len(rows),"svpt":int(svpt),"ace":int(ace),"df":int(df),
      "ace_pct":round(ace/svpt,4),"ace_per_sv_game":round(ace/svg,3) if svg else None,
      "ace_df_diff_per100":round(100*(ace-df)/svpt,2),
      "ace_share_won_pct":round(ace/won,4) if won else None,
      "serve_won_pct":round(won/svpt,4),
      "hold_pct":round(1-breaks/svg,4) if svg else None,
      "first_in_pct":round(sum(r["first_in"] for r in rows)/svpt,4)}
def main():
    rows=[]; excluded=Counter(); matches=0; ht_missing=0
    for year in range(2016,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            score=r["score"] or ""
            if "W/O" in score or "DEF" in score: excluded["wo_def"]+=1; continue
            if "RET" in score: excluded["ret"]+=1; continue
            sets=[SET_RE.match(t) for t in score.split()]
            if not sets or not all(sets): excluded["score_no_parse"]+=1; continue
            vals={}; ok=True
            for side in "wl":
                for k in ("ace","df","svpt","1stIn","1stWon","2ndWon","SvGms","bpSaved","bpFaced"):
                    v=fnum(r[f"{side}_{k}"])
                    if v is None: ok=False
                    vals[(side,k)]=v or 0
            if not ok or vals[("w","svpt")]+vals[("l","svpt")]==0:
                excluded["sin_stats_saque"]+=1; continue
            matches+=1
            for side in "wl":
                ht=fnum(r[f"{'winner' if side=='w' else 'loser'}_ht"])
                if ht is None: ht_missing+=1
                rows.append({"player":r[f"{'winner' if side=='w' else 'loser'}_name"],
                  "won":side=="w","year":year,"surface":r["surface"] or "Sin dato",
                  "level":r["tourney_level"] or "?","ht":ht,
                  "ace":vals[(side,"ace")],"df":vals[(side,"df")],"svpt":vals[(side,"svpt")],
                  "first_in":vals[(side,"1stIn")],"first_won":vals[(side,"1stWon")],
                  "second_won":vals[(side,"2ndWon")],"sv_games":vals[(side,"SvGms")],
                  "bp_saved":vals[(side,"bpSaved")],"bp_faced":vals[(side,"bpFaced")]})
    league=agg(rows)
    def cut(key,labels=None,min_n=200):
        out=[]
        for v in sorted({r[key] for r in rows},key=str):
            sel=[r for r in rows if r[key]==v]
            if len(sel)>=min_n: out.append({"group":(labels or {}).get(v,str(v)),key:v,**agg(sel)})
        return out
    by_surface=cut("surface",{"Hard":"Dura","Clay":"Arcilla","Grass":"Hierba","Carpet":"Carpeta"})
    by_level=cut("level",{"G":"Grand Slam","M":"Masters 1000","A":"Tour (A)","F":"Finales","D":"Davis"})
    by_year=cut("year",min_n=100)
    by_result=[{"group":"Ganador del partido",**agg([r for r in rows if r["won"]])},
               {"group":"Perdedor del partido",**agg([r for r in rows if not r["won"]])}]
    height_bands=[]
    for lo,hi,label in ((0,180,"<180 cm"),(180,188,"180–187 cm"),(188,196,"188–195 cm"),(196,999,"196+ cm")):
        sel=[r for r in rows if r["ht"] is not None and lo<=r["ht"]<hi]
        if sel: height_bands.append({"group":label,**agg(sel)})
    # jugadores + índice z
    pl=defaultdict(list)
    for r in rows: pl[r["player"]].append(r)
    players=[]
    for name,sel in pl.items():
        a=agg(sel)
        if a["svpt"]<5000: continue
        hts=[r["ht"] for r in sel if r["ht"] is not None]
        players.append({"player":name,"matches":len(sel),
          "ht_cm":round(statistics.median(hts)) if hts else None,
          **{k:a[k] for k in ("svpt","ace","ace_pct","ace_per_sv_game","ace_df_diff_per100",
                              "ace_share_won_pct","serve_won_pct","hold_pct","first_in_pct")}})
    for key in ("ace_pct","ace_df_diff_per100","serve_won_pct"):
        vals=[p[key] for p in players]; mu,sd=statistics.mean(vals),statistics.pstdev(vals)
        for p in players: p[key+"_z"]=(p[key]-mu)/sd if sd else 0
    for p in players:
        p["dominance_index"]=round(statistics.mean(
            [p["ace_pct_z"],p["ace_df_diff_per100_z"],p["serve_won_pct_z"]]),3)
        for key in ("ace_pct","ace_df_diff_per100","serve_won_pct"): del p[key+"_z"]
    players.sort(key=lambda x:-x["dominance_index"])
    # persistencia anual
    py=defaultdict(list)
    for r in rows: py[(r["player"],r["year"])].append(r)
    yearly={}
    for (name,year),sel in py.items():
        a=agg(sel)
        if a["svpt"]>=1500: yearly[(name,year)]=a
    pairs={k:[] for k in ("ace_pct","ace_df_diff_per100","serve_won_pct","hold_pct")}
    quintile_src=[]
    for (name,year),a in yearly.items():
        b=yearly.get((name,year+1))
        if not b: continue
        for k in pairs: pairs[k].append((a[k],b[k]))
        quintile_src.append((a["ace_pct"],b["ace_pct"],b["hold_pct"]))
    quintile_src.sort()
    quintiles=[]
    for i in range(5):
        chunk=quintile_src[i*len(quintile_src)//5:(i+1)*len(quintile_src)//5]
        if chunk: quintiles.append({"group":f"Q{i+1} ace% año t","pairs":len(chunk),
          "ace_pct_t":round(statistics.mean(c[0] for c in chunk),4),
          "ace_pct_t1":round(statistics.mean(c[1] for c in chunk),4),
          "hold_pct_t1":round(statistics.mean(c[2] for c in chunk),4)})
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25, agregados",
      "years":"2016-2026","matches":matches,"player_matches":len(rows),
      "excluded":dict(excluded),"height_missing_player_matches":ht_missing,"league":league,
      "limit_label":"Dominio contable agregado: aces, diferencial ace-DF y puntos de saque ganados. Sin velocidad, dirección ni secuencia del saque. Índice = media de z-scores entre jugadores 5,000+ svpt (ordenación editorial declarada). CC BY-NC-SA, corte 2026-05-25.",
      "method":"Ace%=ace/svpt; hold exacto (bpFaced-bpSaved)/SvGms; persistencia anual 1,500+ svpt; altura mediana por jugador."},
      "by_surface":by_surface,"by_level":by_level,"by_year":by_year,"by_result":by_result,
      "height_bands":height_bands,"players_top":players[:30],"players_bottom":players[-15:][::-1],
      "persistence":{"pairs":len(pairs["ace_pct"]),
        **{k+"_corr":corr(v) for k,v in pairs.items()}},"quintiles":quintiles}
    dest=REPO/"docs/data/atp_ace_dominance.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("matches",matches,"excluded",dict(excluded),"ht_missing",ht_missing)
    print(league);print(by_surface);print(height_bands);print(players[:8]);print(players[-5:])
    print(out["persistence"]);print(quintiles);print("->",dest)
if __name__=="__main__": main()
