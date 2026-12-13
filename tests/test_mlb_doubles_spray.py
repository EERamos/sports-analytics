#!/usr/bin/env python3
"""Tests pieza 131: dobles por spray MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_doubles_spray.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123868 and abs(m["overall"]["double_rate"]-0.0605)<0.001
    s={x["group"]:x for x in D["sectors"]}
    assert s["Pull (>15°)"]["double_rate"]>s["Opuesto (<-15°)"]["double_rate"]>s["Centro (-15° a 15°)"]["double_rate"]
    assert sum(x["n"] for x in D["fine_bands"])==123868
    fine={x["group"]:x for x in D["fine_bands"]}
    assert abs(fine["Pull extremo (30°+)"]["double_rate"]-0.1034)<0.001
    ev={x["group"]:x for x in D["by_ev_sector"]}
    assert ev["EV 95+ · Opuesto (<-15°)"]["double_rate"]>ev["EV 95+ · Pull (>15°)"]["double_rate"]
    assert m["persistence"]["double_r"]<m["persistence"]["pull_share_r"]
    print("OK test_mlb_doubles_spray")
if __name__=="__main__": main()
