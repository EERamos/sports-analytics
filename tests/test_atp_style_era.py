#!/usr/bin/env python3
"""Tests pieza 185: huella ATP por era (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_era.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==15884
    assert m["qualified"]=={"2016–2019":182,"2020–2022":146,"2023–2026":171}
    p={(x["era_from"],x["era_to"],x["key"]):x for x in D["persistence"]}
    assert p[("2016–2019","2023–2026","ace_pct")]["r"]==0.902
    assert p[("2016–2019","2023–2026","bp_saved_pct")]["r"]==0.406
    assert D["league"][0]["hold_pct"]==0.7969 and D["league"][2]["hold_pct"]==0.812
    assert D["players"][0]["name"]=="Hubert Hurkacz" and D["players"][0]["ace_gap_pp"]==7.64
    print("OK test_atp_style_era")
if __name__=="__main__": main()
