#!/usr/bin/env python3
"""Tests pieza 208: matriz origen-destino (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_matrix.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["completed"]==56346
    assert len(D["matrix"])==81 and sum(x["n"] for x in D["matrix"])==68515
    assert sum(x["n"] for x in D["third_matrix"])==68515
    assert sum(x["n"] for x in D["channel_matrix"])==68515
    assert m["same_zone_n"]==30401
    c={x["group"]:x for x in D["matrix"]}
    assert c["Ataque · Canal B → Ataque · Central"]["xt_per_attempt"]==0.0246
    assert c["Ataque · Canal B → Ataque · Central"]["n"]==1589
    t={x["group"]:x for x in D["third_matrix"]}
    assert t["Ataque → Ataque"]["n"]==12980 and t["Ataque → Ataque"]["share_of_origin"]==0.855
    assert D["passers"][0]["passer"]=="Frenkie de Jong"
    print("OK test_wc2022_pass_matrix")
if __name__=="__main__": main()
