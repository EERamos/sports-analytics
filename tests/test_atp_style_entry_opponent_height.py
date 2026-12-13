#!/usr/bin/env python3
"""Tests pieza 285: huella entrada x altura del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_height.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["small_cells"]==3
    assert D["meta"]["excluded"]["sin_altura_rival"]==416
    assert len(D["cells"])==20 and not D["meta"]["absent_cells"]
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert c[("Q","lt180")]["hold_pct_gap_vs_direct_pp"]==-5.19
    assert c[("Q","196p")]["hold_pct_gap_vs_direct_pp"]==-2.14
    assert c[("LL","180_185")]["hold_pct_gap_vs_direct_pp"]==-6.27
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["Q"]["hold_interaction_196p_menos_lt180_pp"]==3.05
    assert k["WC"]["hold_interaction_196p_menos_lt180_pp"]==2.03
    print("OK test_atp_style_entry_opponent_height")
if __name__=="__main__": main()
