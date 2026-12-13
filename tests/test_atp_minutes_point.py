#!/usr/bin/env python3
"""Tests pieza 97: minutos por punto ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_minutes_point.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==26478 and m["league_sec_per_point"]==42.3
    assert m["persistence_r"]>0.85 and m["persistence_pairs"]==848
    surf={x["group"]:x for x in D["by_surface"]}
    assert surf["Clay"]["sec_per_point"]>surf["Hard"]["sec_per_point"]>surf["Grass"]["sec_per_point"]
    assert D["quintiles"][-1]["sec_per_point_next"]>D["quintiles"][0]["sec_per_point_next"]+5
    assert D["slowest"][0]["sec_per_point"]>D["fastest"][0]["sec_per_point"]+10
    assert m["corr_player_pace_return"]>0>m["corr_player_pace_ace"]
    print("OK test_atp_minutes_point")
if __name__=="__main__": main()
