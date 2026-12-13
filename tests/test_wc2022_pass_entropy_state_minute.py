#!/usr/bin/env python3
"""Tests pieza 236: entropía diferencial x minuto (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_state_minute.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515
    assert sum(x["passes"] for x in D["cells"])==68515
    c={x["group"]:x for x in D["contrasts"]}
    assert c["Entropía conjunta (bits)"]["interaction_perdiendo_menos_ganando"]==0.096
    assert c["Entropía conjunta (bits)"]["delta_perdiendo"]==0.085
    assert c["Entropía conjunta (bits)"]["delta_ganando"]==-0.011
    e={x["group"]:x for x in D["extremes"]}
    assert e["≥+2 · Tarde 75+ reg."]["joint_entropy_bits"]==5.158
    assert e["≤−2 · Tarde 75+ reg."]["joint_entropy_bits"]==5.269
    print("OK test_wc2022_pass_entropy_state_minute")
if __name__=="__main__": main()
