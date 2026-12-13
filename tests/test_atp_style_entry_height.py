#!/usr/bin/env python3
"""Tests pieza 261: huella entrada x altura (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_height.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==26688
    assert D["meta"]["excluded"]["sin_altura"]==484
    assert D["meta"]["absent_cells"]==[] and len(D["cells"])==20
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert c[("Q","lt180")]["hold_pct_gap_vs_direct_pp"]==-1.94
    assert c[("Q","196p")]["hold_pct_gap_vs_direct_pp"]==-3.92
    assert c[("WC","lt180")]["hold_pct_gap_vs_direct_pp"]==-3.8
    assert c[("LL","191_195")]["hold_pct_gap_vs_direct_pp"]==-5.84
    assert c[("LL","191_195")]["small_cell"] is True
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["Q"]["hold_interaction_196p_menos_lt180_pp"]==-1.98
    assert k["WC"]["hold_interaction_196p_menos_lt180_pp"]==1.28
    print("OK test_atp_style_entry_height")
if __name__=="__main__": main()
