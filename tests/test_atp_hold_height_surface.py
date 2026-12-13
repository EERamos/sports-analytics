#!/usr/bin/env python3
"""Tests pieza 161: hold altura x superficie ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_hold_height_surface.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["player_rows"]==53350 and len(D["cross"])==15
    assert abs(m["grass_minus_clay_interaction_pp"]-0.5)<0.01
    for surf in ("Dura","Arcilla","Hierba"):
        rows=[x for x in D["cross"] if x["surface"]==surf]
        assert rows[-1]["hold_pct"]>rows[0]["hold_pct"]
        assert rows[-1]["bp_faced_per_game"]<rows[0]["bp_faced_per_game"]
    print("OK test_atp_hold_height_surface")
if __name__=="__main__": main()
