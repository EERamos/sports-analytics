#!/usr/bin/env python3
"""Tests pieza 65: entrada al cuadro vs Elo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_entry_types.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["eval_matches"]==28931
    assert "previa" in D["meta"]["limit_label"]
    g={x["key"]:x for x in D["groups"]}
    assert g["Q"]["residual_per_100"]>4 and g["WC"]["residual_per_100"]<-2
    assert -1.5<g["LL"]["residual_per_100"]<0 and abs(g["direct"]["residual_per_100"])<0.2
    assert sum(x["n"] for x in D["groups"])==2*28931
    surf={(x["key"],x["surface"]):x for x in D["by_surface"]}
    assert surf[("Q","Clay")]["residual_per_100"]>5>surf[("Q","Grass")]["residual_per_100"]
    assert surf[("WC","Clay")]["residual_per_100"]<-4
    lev={(x["key"],x["level"]):x for x in D["by_level"]}
    assert lev[("Q","M")]["residual_per_100"]>7
    print("OK test_atp_entry_types")
if __name__=="__main__": main()
