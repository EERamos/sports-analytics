#!/usr/bin/env python3
"""Tests pieza 414: intl designado x descanso x total (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_rest_total_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==188 and m["intl_games"]==22
    assert m["intl_rest_total_counts"]=={"normal_42_46":58,"normal_gt46":42,"normal_le42":80,"largo_42_46":8}
    assert m["intl_small_cells"]==22
    dd={x["rest_bucket"]:x for x in D["designated_did"]}
    assert dd["normal_le42"]["final_did"]==-4.94
    assert dd["normal_le42"]["n_intl_local"]==41 and dd["normal_le42"]["n_intl_visitante"]==39
    assert dd["normal_42_46"]["final_did"]==-1.21 and dd["normal_gt46"]["final_did"]==0.92
    assert dd["largo_42_46"]["final_did"]==7.67 and dd["largo_42_46"]["n_intl_local"]==4
    ti={x["total_band"]:x for x in D["total_interaction"]}
    assert ti["gt46"]["final_did"]==5.86 and ti["42_46"]["final_did"]==3.73
    print("OK test_nfl_punt_landing_international_designated_rest_total_origin")
if __name__=="__main__": main()
