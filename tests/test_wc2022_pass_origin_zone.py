#!/usr/bin/env python3
"""Tests pieza 204: zona de origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_origin_zone.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["completed"]==56346
    assert sum(x["n"] for x in D["by_zone"])==68515
    assert sum(x["n"] for x in D["by_third"])==68515
    assert sum(x["n"] for x in D["transitions"])==68515
    z={x["group"]:x for x in D["by_zone"]}
    assert z["Ataque · Central"]["n"]==2411 and z["Ataque · Central"]["xg_after_per_100"]==3.91
    assert z["Ataque · Canal B"]["xt_per_attempt"]==0.0062
    assert D["passers"][0]["passer"]=="Antoine Griezmann" and D["passers"][0]["xt_per_pass"]==0.0095
    print("OK test_wc2022_pass_origin_zone")
if __name__=="__main__": main()
