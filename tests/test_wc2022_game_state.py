#!/usr/bin/env python3
"""Tests pieza 56: estado del marcador WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_game_state.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["goals"]==172 and m["shots_non_penalty"]==1430
    assert m["et_matches"]==5 and "selección" in m["limit_label"]
    s={r["group"]:r for r in D["by_state"]}
    assert abs(s["+1"]["minutes"]-s["−1"]["minutes"])<0.2  # simetría exposición
    assert abs(s["≥+2"]["minutes"]-s["≤−2"]["minutes"])<0.2
    assert sum(r["shots"] for r in s.values())==1430
    assert s["≥+2"]["xg_per30"]>s["≤−2"]["xg_per30"]+0.15
    late=D["late_75"]
    assert late["trailing"]["shots_per30"]>late["leading"]["shots_per30"]+1
    assert late["leading"]["xg_per_shot"]>late["trailing"]["xg_per_shot"]+0.05
    assert late["leading"]["xg_per30"]>late["trailing"]["xg_per30"]
    et=D["extra_time"]; assert et["shots"]==44 and et["xg_per30"]>0.3
    print("OK test_wc2022_game_state")
if __name__=="__main__": main()
