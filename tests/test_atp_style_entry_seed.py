#!/usr/bin/env python3
"""Tests pieza 273: huella entrada x siembra (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_seed.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055
    assert len(D["meta"]["absent_cells"])==9
    assert all(x["entry"] in ("Q","LL") or x["cohort"]=="17_32" for x in D["meta"]["absent_cells"])
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert c[("directa","sin")]["hold_pct"]==0.7775
    assert c[("Q","sin")]["hold_pct_gap_vs_direct_pp"]==-1.08
    assert c[("LL","sin")]["hold_pct_gap_vs_direct_pp"]==-2.76
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["Q"]["n_sembrado"]==0 and k["LL"]["n_sembrado"]==0 and k["WC"]["n_sembrado"]==19
    sc=D["seeded_contrast"]
    assert sc["n_wc_sembrado"]==19
    assert sc["hold_wc_sembrado_menos_wc_sin_pp"]==4.7
    assert sc["hold_wc_sembrado_menos_directa_sembrada_pp"]==-1.95
    print("OK test_atp_style_entry_seed")
if __name__=="__main__": main()
