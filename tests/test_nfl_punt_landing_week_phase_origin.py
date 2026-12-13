#!/usr/bin/env python3
"""Tests pieza 270: caída fase de temporada x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_week_phase_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==11944
    assert D["meta"]["week_field_present"] is True
    assert D["meta"]["phase_counts"]=={"temprana":4275,"media":4058,"tardia":3611}
    assert D["meta"]["absent_cells"]==[]
    c={(x["phase"],x["origin"]):x for x in D["cells"]}
    assert len(c)==9 and sum(x["n"] for x in c.values())==11944
    k={x["origin"]:x for x in D["contrasts"]}
    assert k["bombazo"]["landing_resid_tardia_menos_temprana"]==1.47
    assert k["bombazo"]["final_resid_tardia_menos_temprana"]==0.6
    assert k["pin"]["final_resid_tardia_menos_temprana"]==-0.03
    assert D["interaction"]["final_resid_interaction"]==0.63
    assert D["interaction"]["landing_resid_interaction"]==1.64
    print("OK test_nfl_punt_landing_week_phase_origin")
if __name__=="__main__": main()
