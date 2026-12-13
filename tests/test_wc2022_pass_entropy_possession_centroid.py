#!/usr/bin/env python3
"""Tests pieza 288: entropía por zona del centroide (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_centroid.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457 and D["meta"]["zones_populated"]==9
    z={(x["cthird"],x["cchannel"]):x for x in D["by_zone"]}
    assert sum(x["passes"] for x in z.values())==68515
    assert z[("Medio","Central")]["joint_entropy_bits"]==5.23
    assert z[("Ataque","Canal A")]["joint_entropy_bits"]==2.764
    c=D["contrasts"][0]
    assert c["ataque_menos_defensivo"]==-0.355 and c["central_menos_lateral"]==0.384
    assert len(D["cells_origin"])==9 and len(D["first_pass_only"])==9
    print("OK test_wc2022_pass_entropy_possession_centroid")
if __name__=="__main__": main()
