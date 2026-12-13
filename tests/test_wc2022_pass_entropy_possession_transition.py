#!/usr/bin/env python3
"""Tests pieza 296: entropía por transición inicio→fin (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_transition.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457 and D["meta"]["transitions_populated"]==9
    z={(x["sthird"],x["ethird"]):x for x in D["by_transition"]}
    assert sum(x["passes"] for x in z.values())==68515
    assert z[("Defensivo","Ataque")]["joint_entropy_bits"]==5.328
    assert z[("Ataque","Ataque")]["joint_entropy_bits"]==4.618
    assert z[("Ataque","Defensivo")]["possessions"]==28
    c=D["contrasts"][0]
    assert c["fin_ataque_menos_defensivo_nace_defensivo"]==0.736
    assert c["fin_ataque_menos_defensivo_nace_ataque"]==-0.594
    assert c["avanza2_menos_mismo"]==0.172
    assert len(D["by_channel_transition"])==9 and len(D["first_pass_only"])==9
    print("OK test_wc2022_pass_entropy_possession_transition")
if __name__=="__main__": main()
