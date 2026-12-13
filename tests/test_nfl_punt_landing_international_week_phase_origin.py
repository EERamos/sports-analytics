#!/usr/bin/env python3
"""Tests pieza 334: internacional x fase de semana x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_week_phase_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24 and m["punts_analyzed"]==10469
    assert m["intl_week_min"]==1 and m["intl_week_max"]==11
    assert m["intl_small_cells"]==6
    assert len(m["phase_absent_cells"])==2 and len(m["absent_cells"])==6
    pc={x["phase"]:x for x in D["phase_contrasts"]}
    assert pc["temprana"]["final_intl_menos_home"]==-2.68 and pc["temprana"]["n_intl"]==110
    assert pc["media"]["final_intl_menos_home"]==-2.98 and pc["media"]["n_intl"]==87
    assert D["did_total"]["final_did"]==-0.3
    d={x["origin"]:x for x in D["did"]}
    assert d["pin"]["final_did"]==-10.32 and d["pin"]["n_intl_media"]==14
    assert d["medio"]["final_did"]==0.9 and d["bombazo"]["final_did"]==2.35
    f={x["window"]:x for x in D["fine_contrasts"]}
    assert f["s1_4"]["final_intl_menos_home"]==-5.16 and f["s10_12"]["final_intl_menos_home"]==-4.27
    print("OK test_nfl_punt_landing_international_week_phase_origin")
if __name__=="__main__": main()
