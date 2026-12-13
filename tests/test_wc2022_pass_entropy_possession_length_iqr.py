#!/usr/bin/env python3
"""Tests pieza 360: entropía por IQR de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_iqr.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_iqrs"]==9.21
    assert m["iqr_band_possessions"]=={"baja":2711,"media":2396,"alta":2580,"muyalta":2770}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.004,5.054,5.209,5.453]
    assert g["alta"]["complete_pct"]==0.8587 and g["muyalta"]["complete_pct"]==0.7795
    assert g["baja"]["single_pass_share"]==0.6363
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.449
    assert D["fine_bands"][4]["joint_entropy_bits"]==5.556
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.728
    assert D["correlations"][0]["r"]==0.953
    print("OK test_wc2022_pass_entropy_possession_length_iqr")
if __name__=="__main__": main()
