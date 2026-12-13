#!/usr/bin/env python3
"""Tests pieza 138: techo/superficie/clima EPA NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_roof_weather_epa.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["games_reg"]==1553 and m["outdoor_with_temp"]==820
    assert m["roof_counts"]=={"outdoors":1021,"dome":290,"closed":200,"open":42}
    i={x["group"]:x for x in D["by_indoor"]}
    assert abs(i["Bajo techo (dome/cerrado)"]["epa_per_play"]-0.0134)<0.001
    assert abs(i["Exterior (outdoors/open)"]["epa_per_play"]-0.005)<0.001
    w={x["group"]:x for x in D["by_wind"]}
    assert w["16+ mph"]["n"]==64 and w["16+ mph"]["epa_per_play"]<0
    c={x["group"]:x for x in D["cross"]}
    assert abs(c["Frío ≤45°F y viento 11+"]["epa_per_play"]+0.0365)<0.001
    assert D["teams"][0]["team"]=="SEA"
    print("OK test_nfl_roof_weather_epa")
if __name__=="__main__": main()
