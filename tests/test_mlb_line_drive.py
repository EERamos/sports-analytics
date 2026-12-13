#!/usr/bin/env python3
"""Tests pieza 95: línea/persistencia MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_line_drive.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and m["sac_bunt_excluded"]==682
    bb={x["bb_type"]:x for x in D["by_bb_type"]}
    assert bb["line_drive"]["n"]==29375 and bb["line_drive"]["xwoba"]==0.64
    assert bb["line_drive"]["xwoba"]>bb["fly_ball"]["xwoba"]>bb["ground_ball"]["xwoba"]
    assert D["temporal"]["corr"]<0.3
    ctx={x["group"]:x for x in D["context"]}
    assert ctx["EV medio"]["corr"]>ctx["Cuota línea"]["corr"]*2
    assert sum(x["n"] for x in D["by_bb_type"])==123430
    print("OK test_mlb_line_drive")
if __name__=="__main__": main()
