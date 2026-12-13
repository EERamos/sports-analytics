#!/usr/bin/env python3
"""Tests pieza 410: internacional x designado x día x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_weekday_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_weekday_counts"]=={"Domingo":180,"Lunes":8,"Viernes":9}
    assert m["intl_hour_counts"]=={"9":180,"20":17}
    assert m["small_cells"]==12 and m["absent_cells"]==[]
    did={x["pool"]:x for x in D["designated_did"]}
    assert did["domingo"]["final_did"]==-2.38
    assert did["nodomingo"]["final_did"]==5.26
    assert did["nodomingo"]["n_intl_local"]==8 and did["nodomingo"]["n_intl_visitante"]==9
    pc={(x["designated_away"],x["pool"]):x for x in D["pool_contrasts"]}
    assert pc[(0,"nodomingo")]["final_intl_menos_home"]==-5.96
    assert pc[(1,"domingo")]["final_intl_menos_home"]==-3.93
    print("OK test_nfl_punt_landing_international_designated_weekday_origin")
if __name__=="__main__": main()
