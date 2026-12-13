#!/usr/bin/env python3
"""Tests pieza 140: saque de meta WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_goal_kick_buildup.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["goal_kicks"]==1002
    assert abs(m["overall"]["retain30_pct"]-0.501)<0.002
    by={x["group"]:x for x in D["by_length"]}
    assert by["Corto <20"]["n"]==320 and abs(by["Corto <20"]["retain30_pct"]-0.6031)<0.002
    assert by["Largo 50+"]["n"]==452 and abs(by["Largo 50+"]["complete_pct"]-0.354)<0.002
    assert by["Corto <20"]["final_third_pct"]>by["Largo 50+"]["final_third_pct"]
    assert sum(x["n"] for x in D["by_length"])==1002
    assert D["teams"][0]["team"]=="England"
    assert D["goalkeepers"][0]["gk"].startswith("Unai")
    print("OK test_wc2022_goal_kick_buildup")
if __name__=="__main__": main()
