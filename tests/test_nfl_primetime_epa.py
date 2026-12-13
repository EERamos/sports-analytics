#!/usr/bin/env python3
"""Tests pieza 134: primetime/divisional EPA NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_primetime_epa.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["games_reg"]==1553
    assert m["primetime_games"]==330 and m["divisional_games"]==540
    prime={x["group"]:x for x in D["by_primetime"]}
    assert prime["Primetime (proxy ≥19:00 ET)"]["epa_per_play"]>prime["No primetime"]["epa_per_play"]
    div={x["group"]:x for x in D["by_divisional"]}
    assert div["Divisional"]["epa_per_play"]<div["No divisional"]["epa_per_play"]
    assert sum(x["n"] for x in D["cross"])==1553
    day={x["group"]:x for x in D["by_weekday"]}
    assert day["Jueves"]["epa_per_play"]>day["Lunes"]["epa_per_play"]
    assert D["teams_primetime"][0]["team"]=="BUF"
    assert all(t["primetime_games"]>=8 for t in D["teams_primetime"])
    print("OK test_nfl_primetime_epa")
if __name__=="__main__": main()
