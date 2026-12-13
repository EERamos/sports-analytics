#!/usr/bin/env python3
"""Tests pieza 305: huella nivel x entrada del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_level_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==26995 and D["meta"]["tourney_date_max"]=="20260525"
    assert len(D["cells"])==14 and len(D["meta"]["absent_cells"])==6
    assert D["meta"]["small_cells"]==1 and D["meta"]["excluded"]["nivel_O"]==63
    c={(x["level"],x["cohort"]):x for x in D["cells"]}
    assert c[("G","Q")]["hold_pct_gap_vs_rival_directa_pp"]==3.33
    assert c[("A","Q")]["hold_pct_gap_vs_rival_directa_pp"]==1.66
    assert c[("G","LL")]["small_cell"] is True and c[("G","LL")]["player_matches"]==159
    q=[x for x in D["contrasts"] if x["cohort"]=="Q"][0]
    assert q["interaccion_g_menos_directa_pp"]==1.67
    print("OK test_atp_style_fingerprint_level_opponent_entry")
if __name__=="__main__": main()
