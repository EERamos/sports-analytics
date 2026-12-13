#!/usr/bin/env python3
"""Tests pieza 266: caída conferencia x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_conference_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372
    assert D["meta"]["conference_columns_found"]==[]
    assert D["meta"]["teams_mapped"]==32
    assert len(D["meta"]["team_conference_mapping"])==32
    assert D["meta"]["punts_analyzed"]==11944
    assert D["meta"]["conf_counts"]=={"AFC":6154,"NFC":5790}
    assert sum(x["n"] for x in D["cells"])==11944
    k={x["origin"]:x for x in D["contrasts"]}
    assert k["pin"]["final_resid_afc_menos_nfc"]==0.43
    assert k["pin"]["landing_resid_afc_menos_nfc"]==-0.41
    assert k["pin"]["touchback_resid_gap_pp"]==1.31
    assert k["medio"]["final_resid_afc_menos_nfc"]==0.32
    assert k["bombazo"]["final_resid_afc_menos_nfc"]==0.18
    assert D["interaction"]["final_resid_interaction"]==-0.25
    print("OK test_nfl_punt_landing_conference_origin")
if __name__=="__main__": main()
