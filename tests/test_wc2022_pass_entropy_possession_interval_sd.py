#!/usr/bin/env python3
"""Tests pieza 412: entropía por DE del intervalo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_interval_sd.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_interval_sd_possessions"]==3060
    assert m["median_of_interval_sds"]==0.95 and m["interval_sd_p75"]==1.622
    assert m["interval_sd_band_possessions"]=={"baja":4578,"media":2776,"alta":2376,"muyalta":727}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.189,5.215,5.235,5.337]
    assert g["muyalta"]["complete_pct"]==0.8035 and g["muyalta"]["shot_possession_pct"]==0.1871
    assert g["baja"]["complete_pct"]==0.6822
    assert D["no_single_groups"][0]["joint_entropy_bits"]==5.141
    assert D["longposs_only"][3]["joint_entropy_bits"]==5.329
    assert D["correlations"][0]["r"]==0.969
    print("OK test_wc2022_pass_entropy_possession_interval_sd")
if __name__=="__main__": main()
