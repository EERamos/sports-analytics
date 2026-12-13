#!/usr/bin/env python3
"""Tests pieza 222: caída del despeje por techo/clima (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_weather_roof.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts_analyzed"]==11944 and m["hang_time_columns"]==[]
    assert sum(m["roof_values"].values())==11944
    assert m["outdoor_wind_known"]==6474 and m["outdoor_n"]==8378
    roof={x["roof"]:x for x in D["by_roof"]}
    assert roof["outdoors"]["n"]==8091 and roof["closed"]["final_resid"]==-1.47
    temp={x["bucket"]:x for x in D["by_temp"]}
    assert temp["<40 °F"]["landing_resid"]==1.91 and temp["80+ °F"]["landing_resid"]==-0.77
    wind={x["bucket"]:x for x in D["by_wind"]}
    assert wind["16+ mph"]["touchback_resid_pp"]==2.75
    print("OK test_nfl_punt_landing_weather_roof")
if __name__=="__main__": main()
