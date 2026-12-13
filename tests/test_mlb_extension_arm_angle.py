#!/usr/bin/env python3
"""Tests pieza 159: extensión y ángulo del brazo MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_extension_arm_angle.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip_used"]==123512 and m["total_rows"]==124611
    e={x["group"]:x for x in D["by_extension"]}
    assert sum(x["n"] for x in D["by_extension"])==123512
    assert e["Extensión <5.5 ft"]["xwoba"]>e["6.5+ ft"]["xwoba"]
    assert abs(e["6.5+ ft"]["xwoba"]-e["5.5–6.0 ft"]["xwoba"])<=0.002
    a={x["group"]:x for x in D["by_arm_angle"]}
    assert a["Ángulo <20° (bajo)"]["xwoba"]==a["50°+ (alto)"]["xwoba"]
    assert D["pitchers"][0]["name"]=="Jacob Misiorowski"
    print("OK test_mlb_extension_arm_angle")
if __name__=="__main__": main()
