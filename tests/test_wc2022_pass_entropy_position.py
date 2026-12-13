#!/usr/bin/env python3
"""Tests pieza 220: entropía del pase por posición (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_position.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["positions"]==23
    assert m["positions_qualified"]==21
    assert sum(x["passes"] for x in D["positions"])==68515
    assert sum(x["passes"] for x in D["by_line"])==68515
    top=D["positions"][0]
    assert top["position"]=="Left Defensive Midfield" and top["joint_entropy_bits"]==5.128
    gk=next(x for x in D["positions"] if x["position"]=="Goalkeeper")
    assert gk["joint_entropy_bits"]==3.483 and gk["cond_entropy_bits"]==2.849
    assert gk["cond_entropy_bits"]==max(x["cond_entropy_bits"] for x in D["positions"])
    c={x["key"]:x for x in D["correlations"]}
    assert c["excess_vs_line_bits"]["r"]==-0.562
    pair=next(x for x in D["left_right_pairs"] if x["group"]=="Defensive Midfield")
    assert pair["gap_left_minus_right_bits"]==0.009
    print("OK test_wc2022_pass_entropy_position")
if __name__=="__main__": main()
