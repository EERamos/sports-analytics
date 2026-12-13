#!/usr/bin/env python3
"""Tests pieza 349: huella entrada x superficie x edad rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_surface_opponent_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27036 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and m["small_cells"]==12 and m["absent_cells"]==[]
    assert m["excluded"]["sin_edad_rival"]==14
    c={(x["own_entry"],x["opp_age"]):x for x in D["contrasts"]}
    assert c[("Q","<25")]["hold_gap_Hard_pp"]==-2.97 and c[("Q","30+")]["hold_gap_Hard_pp"]==-3.48
    assert c[("WC","<25")]["hold_gap_Clay_pp"]==-3.57 and c[("WC","30+")]["hold_gap_Clay_pp"]==-3.21
    o={(x["own_entry"],x["surface"]):x for x in D["own_contrasts"]}
    assert o[("directa","Hard")]["hold_gap_pp"]==-0.76 and o[("directa","Grass")]["hold_gap_pp"]==0.01
    assert D["correlations"][0]["r"]==0.89
    print("OK test_atp_style_own_entry_surface_opponent_age")
if __name__=="__main__": main()
