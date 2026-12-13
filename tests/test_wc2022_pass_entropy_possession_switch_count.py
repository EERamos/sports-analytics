#!/usr/bin/env python3
"""Tests pieza 304: entropía por número de switches (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_switch_count.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert D["meta"]["strict_switch_passes"]==1940
    assert D["meta"]["switch_count_distribution"]=={"0":8803,"1":1411,"2":208,"3":28,"4":6,"5":1}
    g={x["switch_group"]:x for x in D["by_switch_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["0"]["joint_entropy_bits"]==5.141 and g["1"]["joint_entropy_bits"]==5.339
    assert g["2+"]["joint_entropy_bits"]==5.295 and g["2+"]["possessions"]==243
    c=D["contrasts"][0]
    assert c["uno_menos_cero"]==0.198 and c["dos_mas_menos_uno"]==-0.044
    assert len(D["exact_counts"])==4 and len(D["dy30_groups"])==3 and len(D["first_pass_only"])==3
    print("OK test_wc2022_pass_entropy_possession_switch_count")
if __name__=="__main__": main()
