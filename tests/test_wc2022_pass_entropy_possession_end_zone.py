#!/usr/bin/env python3
"""Tests pieza 292: entropía por zona final (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_end_zone.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457 and D["meta"]["zones_populated"]==9
    z={(x["ethird"],x["echannel"]):x for x in D["by_zone"]}
    assert sum(x["passes"] for x in z.values())==68515
    assert z[("Ataque","Central")]["joint_entropy_bits"]==5.205
    assert z[("Defensivo","Canal B")]["joint_entropy_bits"]==4.448
    c=D["contrasts"][0]
    assert c["ataque_menos_defensivo"]==0.283 and c["central_menos_lateral"]==0.067
    assert len(D["cells_origin"])==9 and len(D["first_pass_only"])==9
    print("OK test_wc2022_pass_entropy_possession_end_zone")
if __name__=="__main__": main()
