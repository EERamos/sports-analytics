#!/usr/bin/env python3
"""Tests pieza 300: entropía por transición de canal (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_channel_transition.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457 and D["meta"]["transitions_populated"]==9
    z={(x["schannel"],x["echannel"]):x for x in D["by_transition"]}
    assert sum(x["passes"] for x in z.values())==68515
    assert z[("Central","Central")]["joint_entropy_bits"]==5.311
    assert z[("Canal B","Canal B")]["joint_entropy_bits"]==4.825
    p={x["pool"]:x for x in D["by_pool"]}
    assert p["Lateral → central"]["shot_possession_pct"]==0.3395
    c=D["contrasts"][0]
    assert c["lateral_central_menos_mismo"]==-0.002 and c["opuesto_menos_mismo"]==0.057
    assert len(D["by_third_transition"])==9 and len(D["first_pass_only"])==9
    print("OK test_wc2022_pass_entropy_possession_channel_transition")
if __name__=="__main__": main()
