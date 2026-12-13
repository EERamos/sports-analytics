#!/usr/bin/env python3
"""Tests pieza 92: colocación/dificultad WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_placement.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["shots_non_penalty"]==1430 and m["on_target"]==486
    assert m["end_location_lengths"]=={"2":464,"3":966}
    assert sum(x["n"] for x in D["lateral"])==486
    lat={x["group"]:x for x in D["lateral"]}
    assert lat["Pegado al poste |y−40| 3+"]["goal_pct"]>0.6>lat["Centro |y−40| <1"]["goal_pct"]
    assert D["grid"][0]["group"]=="Lateral · bajo"
    assert D["grid"][0]["difficulty_index"]>D["grid"][-1]["difficulty_index"]
    assert sum(x["n"] for x in D["grid"])==486
    assert m["projected_outside_frame"]==62
    print("OK test_wc2022_placement")
if __name__=="__main__": main()
