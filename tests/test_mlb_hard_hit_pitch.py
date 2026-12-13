#!/usr/bin/env python3
"""Tests pieza 107: contacto duro por tipo MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_hard_hit_pitch.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123382 and m["hard_hit"]==48027
    league={x["type"]:x for x in D["league_by_type"]}
    assert league["FF"]["hard_hit_pct"]>league["ST"]["hard_hit_pct"]+0.1
    assert league["SI"]["hr_pct"]<league["FF"]["hr_pct"]
    assert m["persistence"]["overall"]["r"]>m["persistence"]["FF"]["r"]
    assert D["pitchers_most_hard"][0]["hard_hit_pct"]>0.47
    assert D["pitchers_least_hard"][0]["hard_hit_pct"]<0.31
    assert m["pitchers_listed"]==132 and m["pitcher_names_matched"]==132
    print("OK test_mlb_hard_hit_pitch")
if __name__=="__main__": main()
