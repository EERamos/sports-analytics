#!/usr/bin/env python3
"""Tests pieza 245: huella entrada x ronda (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_round.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==25275 and D["meta"]["tourney_date_max"]=="20260525"
    assert D["meta"]["excluded"]["ronda_RR"]==2681
    assert len(D["cells"])==8
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["LL"]["hold_gap_temprana_pp"]==-5.09 and c["LL"]["hold_gap_tardia_pp"]==-5.09
    assert c["LL"]["hold_interaction_pp"]==0.0
    assert c["Q"]["hold_interaction_pp"]==-0.75 and c["WC"]["hold_interaction_pp"]==0.95
    print("OK test_atp_style_entry_round")
if __name__=="__main__": main()
