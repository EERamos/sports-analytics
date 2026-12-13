#!/usr/bin/env python3
"""Tests pieza 240: entropía por posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert sum(x["passes"] for x in D["by_position"])==68515
    assert sum(x["passes"] for x in D["by_length"])==68515
    p={x["group"]:x for x in D["by_position"]}
    assert p["4º–5º"]["joint_entropy_bits"]==5.268 and p["10º+"]["joint_entropy_bits"]==5.130
    c={x["group"]:x for x in D["contrasts"]}
    assert c["Entropía conjunta (bits)"]["larga_tarde_menos_temprano"]==0.044
    assert c["Acierto (pp)"]["larga_tarde_menos_temprano"]==-7.06
    print("OK test_wc2022_pass_entropy_possession")
if __name__=="__main__": main()
