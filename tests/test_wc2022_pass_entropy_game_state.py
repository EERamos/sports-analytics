#!/usr/bin/env python3
"""Tests pieza 228: entropía del pase por estado del marcador (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_game_state.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["goals_tracked"]==172
    assert sum(x["passes"] for x in D["by_state"])==68515
    assert sum(x["passes"] for x in D["by_collapsed"])==68515
    st={x["state"]:x for x in D["by_state"]}
    assert st["+1"]["joint_entropy_bits"]==5.281 and st["+1"]["complete_pct"]==0.8029
    assert st["≥+2"]["joint_entropy_bits"]==5.2 and st["0 empatado"]["passes"]==36494
    c={x["key"]:x for x in D["correlations"]}
    assert c["joint_entropy_bits"]["r"]==-0.941 and c["joint_entropy_bits"]["groups"]==5
    print("OK test_wc2022_pass_entropy_game_state")
if __name__=="__main__": main()
