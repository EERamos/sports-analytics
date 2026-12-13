#!/usr/bin/env python3
"""Tests pieza 181: huella split-half (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_split_half.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27038
    assert D["meta"]["qualified"]=={"Hard":271,"Clay":222,"Grass":185}
    p={(x["surface"],x["key"]):x for x in D["persistence"]}
    assert p[("Dura","ace_pct")]["r"]==0.957
    assert p[("Dura","bp_saved_pct")]["r"]==0.382
    assert p[("Arcilla","bp_saved_pct")]["r"]==0.069
    assert p[("Dura","ace_pct")]["r"]>p[("Dura","return_won_pct")]["r"]>p[("Dura","bp_saved_pct")]["r"]
    print("OK test_atp_style_split_half")
if __name__=="__main__": main()
