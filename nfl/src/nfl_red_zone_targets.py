#!/usr/bin/env python3
"""
Concentración de targets en zona roja y TE contra WR — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0), play_by_play + players, caché nfl/cache/.
Verificación: yardline_100, pass_attempt, receiver_player_id/name, epa,
complete_pass, pass_touchdown, air_yards presentes; posición vía
players.csv position_group (posición actual del archivo: límite).
Método: targets de temporada regular con yardline_100<=20; EPA/target,
recepción y TD por grupo (WR/TE/RB/otros) y zona (<=10, 11-20);
concentración equipo-temporada: HHI de cuotas, cuota top-1/top-2,
cuota TE; correlación HHI-EPA y persistencia 2021-2025 (2026 parcial
semanas 1-14 fuera de persistencia). Jugadores 40+ targets RZ.
Límites: EPA/target carga QB/cobertura/resultado; posición de hoy;
concentración alta puede ser talento, no error; 2026 parcial.
Uso: python3 nfl/src/nfl_red_zone_targets.py
Salida: docs/data/nfl_red_zone_targets.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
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
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    air=[r["air"] for r in sel if r["air"] is not None]
    return {"n":n,"epa_per_target":round(statistics.mean(r["epa"] for r in sel),3),
      "catch_pct":round(statistics.mean(r["catch"] for r in sel),4),
      "td_pct":round(statistics.mean(r["td"] for r in sel),4),
      "yards_per_target":round(statistics.mean(r["yards"] for r in sel),2),
      "adot":round(statistics.mean(air),2) if air else None,
      "success_pct":round(statistics.mean(r["epa"]>0 for r in sel),4)}
def main():
    pos={}
    for r in csv.DictReader(open(CACHE/"players.csv",encoding="utf-8")):
        pos[r["gsis_id"]]=r["position_group"] or "?"
    rows=[]; excluded=Counter()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["pass_attempt"]!="1": continue
                yl=fnum(r["yardline_100"]); epa=fnum(r["epa"])
                if yl is None or yl>20: continue
                if not r["receiver_player_id"] or epa is None:
                    excluded["sin_receptor_o_epa"]+=1; continue
                grp=pos.get(r["receiver_player_id"],"?")
                if grp not in ("WR","TE","RB"): grp="Otros"
                rows.append({"year":year,"team":r["posteam"],"player":r["receiver_player_name"],
                  "pid":r["receiver_player_id"],"group_pos":grp,"yl":yl,"epa":epa,
                  "catch":1 if r["complete_pass"]=="1" else 0,
                  "td":1 if r["pass_touchdown"]=="1" else 0,
                  "yards":fnum(r["yards_gained"]) or 0.0,"air":fnum(r["air_yards"])})
    groups=[]
    for label,sel in (("Todos RZ (<=20)",rows),
                      ("WR",[r for r in rows if r["group_pos"]=="WR"]),
                      ("TE",[r for r in rows if r["group_pos"]=="TE"]),
                      ("RB",[r for r in rows if r["group_pos"]=="RB"]),
                      ("Otros",[r for r in rows if r["group_pos"]=="Otros"]),
                      ("WR dentro de 10",[r for r in rows if r["group_pos"]=="WR" and r["yl"]<=10]),
                      ("TE dentro de 10",[r for r in rows if r["group_pos"]=="TE" and r["yl"]<=10]),
                      ("RB dentro de 10",[r for r in rows if r["group_pos"]=="RB" and r["yl"]<=10]),
                      ("WR 11-20",[r for r in rows if r["group_pos"]=="WR" and r["yl"]>10]),
                      ("TE 11-20",[r for r in rows if r["group_pos"]=="TE" and r["yl"]>10]),
                      ("RB 11-20",[r for r in rows if r["group_pos"]=="RB" and r["yl"]>10])):
        groups.append({"group":label,**agg(sel),
                       "share":round(len(sel)/len(rows),4)})
    # equipo-temporada
    by_ts=defaultdict(list)
    for r in rows: by_ts[(r["team"],r["year"])].append(r)
    team_seasons=[]
    for (team,year),sel in by_ts.items():
        if len(sel)<30: continue
        cnt=Counter(r["pid"] for r in sel); shares=sorted((c/len(sel) for c in cnt.values()),reverse=True)
        names={r["pid"]:r["player"] for r in sel}
        top_pid=max(cnt,key=cnt.get)
        a=agg(sel)
        team_seasons.append({"team":team,"year":year,"targets":len(sel),
          "hhi":round(sum(s*s for s in shares),4),
          "top1_share":round(shares[0],4),
          "top2_share":round(sum(shares[:2]),4),
          "top1_player":names[top_pid],
          "te_share":round(statistics.mean(r["group_pos"]=="TE" for r in sel),4),
          "wr_share":round(statistics.mean(r["group_pos"]=="WR" for r in sel),4),
          "epa_per_target":a["epa_per_target"],"td_pct":a["td_pct"]})
    team_seasons.sort(key=lambda x:-x["hhi"])
    idx={(t["team"],t["year"]):t for t in team_seasons}
    pairs=[(t,idx[(t["team"],t["year"]+1)]) for t in team_seasons
           if (t["team"],t["year"]+1) in idx and t["year"]<2025]
    # quintiles HHI (2021-2025)
    base=[t for t in team_seasons if t["year"]<2026]
    ordered=sorted(base,key=lambda t:t["hhi"]); quint=[]
    for q in range(5):
        sel=ordered[q*len(ordered)//5:(q+1)*len(ordered)//5]
        quint.append({"group":f"Q{q+1} HHI","n":len(sel),
          "hhi":round(statistics.mean(t["hhi"] for t in sel),4),
          "top1_share":round(statistics.mean(t["top1_share"] for t in sel),4),
          "epa_per_target":round(statistics.mean(t["epa_per_target"] for t in sel),3),
          "td_pct":round(statistics.mean(t["td_pct"] for t in sel),4)})
    by_team=defaultdict(list)
    for r in rows: by_team[r["team"]].append(r)
    teams=[]
    for team,sel in by_team.items():
        cnt=Counter(r["pid"] for r in sel); shares=sorted((c/len(sel) for c in cnt.values()),reverse=True)
        a=agg(sel)
        teams.append({"team":team,"targets":len(sel),"hhi":round(sum(s*s for s in shares),4),
          "top1_share":round(shares[0],4),
          "te_share":round(statistics.mean(r["group_pos"]=="TE" for r in sel),4),
          "wr_share":round(statistics.mean(r["group_pos"]=="WR" for r in sel),4),
          "epa_per_target":a["epa_per_target"],"td_pct":a["td_pct"]})
    teams.sort(key=lambda x:-x["hhi"])
    by_player=defaultdict(list)
    for r in rows: by_player[(r["pid"],r["player"],r["group_pos"])].append(r)
    players=[]
    for (pid,name,grp),sel in by_player.items():
        if len(sel)<40: continue
        a=agg(sel)
        players.append({"player":name,"group_pos":grp,**a})
    players.sort(key=lambda x:-x["epa_per_target"])
    out={"meta":{"source":"nflverse open data (CC-BY 4.0), play_by_play 2021-2026 + players",
      "targets":len(rows),"team_seasons":len(team_seasons),
      "excluded":dict(excluded),
      "corr_hhi_epa":corr([(t["hhi"],t["epa_per_target"]) for t in base]),
      "corr_top1_epa":corr([(t["top1_share"],t["epa_per_target"]) for t in base]),
      "corr_te_share_epa":corr([(t["te_share"],t["epa_per_target"]) for t in base]),
      "persist_pairs":len(pairs),
      "persist_hhi_r":corr([(x["hhi"],y["hhi"]) for x,y in pairs]),
      "persist_epa_r":corr([(x["epa_per_target"],y["epa_per_target"]) for x,y in pairs]),
      "persist_te_share_r":corr([(x["te_share"],y["te_share"]) for x,y in pairs]),
      "limit_label":"EPA/target carga QB, cobertura y resultado de la jugada, no es valor puro del receptor. Posición = position_group actual en players.csv (quien cambió de grupo queda en el de hoy). HHI alto puede reflejar un talento élite, no un error de diseño. Solo targets (sin carreras ni sacks RZ); 2026 parcial semanas 1-14, fuera de persistencia/quintiles.",
      "method":"Targets REG yardline_100<=20; EPA/recepción/TD por posición y zona <=10/11-20; HHI/top1/top2 y cuota TE por equipo-temporada (30+); quintiles HHI 2021-2025; persistencia año a siguiente; jugadores 40+."},
      "groups":groups,"quintiles":quint,"teams":teams,
      "team_seasons_top":team_seasons[:15],"players":players[:30]}
    dest=REPO/"docs/data/nfl_red_zone_targets.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),dict(excluded));print(groups);print(quint)
    print(teams[:8]);print(team_seasons[:8]);print(players[:12])
    print(out["meta"])
    print("->",dest)
if __name__=="__main__": main()
