#!/usr/bin/env python3
"""Tests pieza 96: portero escoba WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_gk_sweeper.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["sweeper"]==102 and m["claim"]==67 and m["clear"]==35
    assert m["collected"]==106 and m["punch"]==79 and m["actions"]==290
    assert sum(x["n"] for x in D["by_action"])==290
    v={x["group"]:x for x in D["value_proxy"]}
    assert v["Asegura (Claim+Collected)"]["opp_shot_15_pct"]==0
    assert v["Despeja de puños (Punch)"]["opp_shot_15_pct"]>0.2
    assert v["Escoba · Clear (fuera)"]["x_mean"]>18
    assert D["sweeper_x_bands"][-1]["claim_pct"]<0.25<D["sweeper_x_bands"][0]["claim_pct"]
    assert D["teams"][0]["team"]=="Saudi Arabia"
    print("OK test_wc2022_gk_sweeper")
if __name__=="__main__": main()
