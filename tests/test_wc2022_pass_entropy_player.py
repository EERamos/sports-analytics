#!/usr/bin/env python3
"""Tests pieza 216: entropía del pase por jugador (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_player.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["players_qualified"]==87
    assert m["players_split_half"]==65
    assert sum(x["passes"] for x in D["by_line"])==68515
    assert D["players"][0]["player"]=="Sofyan Amrabat"
    assert D["players"][0]["excess_joint_bits"]==-0.155
    assert all(p["excess_joint_bits"]<0 for p in D["players"])
    c={x["key"]:x for x in D["correlations"]}
    assert c["split_first_bits"]["r"]==0.875 and c["excess_cond_bits"]["r"]==-0.29
    gk=next(x for x in D["by_line"] if x["line"]=="Portero")
    assert gk["joint_entropy_bits"]==3.483 and gk["cond_entropy_bits"]==2.849
    print("OK test_wc2022_pass_entropy_player")
if __name__=="__main__": main()
