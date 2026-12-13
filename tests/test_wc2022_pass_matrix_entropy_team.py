#!/usr/bin/env python3
"""Tests pieza 212: entropía de matriz por equipo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_matrix_entropy_team.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["teams"]==32
    assert sum(t["passes"] for t in D["teams"])==68515
    assert D["league"]["joint_entropy_bits"]==5.257 and D["league"]["cells_used"]==76
    assert D["teams"][0]["team"]=="Iran" and D["teams"][0]["joint_entropy_bits"]==5.367
    assert D["teams"][-1]["team"]=="Spain" and D["teams"][-1]["joint_entropy_bits"]==5.034
    c={x["key"]:x for x in D["correlations"]}
    assert c["passes"]["r"]==-0.602
    assert D["passers"][0]["passer"]=="Sofyan Amrabat"
    print("OK test_wc2022_pass_matrix_entropy_team")
if __name__=="__main__": main()
