#!/usr/bin/env python3
"""Tests pieza 386: caída intl designado x fase de semana x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_week_phase_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_phase_counts"]=={"temprana":110,"media":87}
    assert m["intl_designated_phase_counts"]["0_tardia"]==0 and m["intl_designated_phase_counts"]["1_tardia"]==0
    rc={(x["designated_away"],x["phase_bucket"]):x for x in D["phase_contrasts"]}
    assert rc[(0,"temprana")]["final_intl_menos_home"]==-2.65 and rc[(0,"temprana")]["n_intl"]==55
    assert rc[(1,"temprana")]["final_intl_menos_home"]==-2.7 and rc[(1,"temprana")]["n_intl"]==55
    assert rc[(0,"media")]["final_intl_menos_home"]==-0.64 and rc[(0,"media")]["n_intl"]==39
    assert rc[(1,"media")]["final_intl_menos_home"]==-4.91 and rc[(1,"media")]["n_intl"]==48
    did={x["phase_bucket"]:x for x in D["designated_did"]}
    assert did["temprana"]["final_did"]==-0.05 and did["media"]["final_did"]==-4.27
    assert any(x["phase_bucket"]=="tardia" and x["side"]==1 for x in m["phase_absent_cells"])
    print("OK test_nfl_punt_landing_international_designated_week_phase_origin")
if __name__=="__main__": main()
