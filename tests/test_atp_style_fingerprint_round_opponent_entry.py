#!/usr/bin/env python3
"""Tests pieza 309: huella ronda x entrada rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_round_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27052 and D["meta"]["tourney_date_max"]=="20260525"
    assert D["meta"]["round_pool_counts"]=={"media":13413,"final":4363,"inicial":7499,"RR":1777}
    assert len(D["meta"]["absent_cells"])==3 and D["meta"]["small_cells"]==1
    assert D["meta"]["excluded"]["ronda_BR"]==4
    c={(x["round_pool"],x["cohort"]):x for x in D["cells"]}
    assert len(c)==13
    assert c[("inicial","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.81
    assert c[("final","Q")]["hold_pct_gap_vs_rival_directa_pp"]==1.34
    assert c[("inicial","WC")]["hold_pct_gap_vs_rival_directa_pp"]==3.47
    assert c[("final","WC")]["hold_pct_gap_vs_rival_directa_pp"]==2.02
    assert c[("final","LL")]["small_cell"] is True and c[("final","LL")]["player_matches"]==123
    q=[x for x in D["contrasts"] if x["cohort"]=="Q"][0]
    assert q["interaccion_final_menos_directa_pp"]==-1.47
    print("OK test_atp_style_fingerprint_round_opponent_entry")
if __name__=="__main__": main()
