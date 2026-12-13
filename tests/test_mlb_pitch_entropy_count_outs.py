#!/usr/bin/env python3
"""Tests pieza 243: entropía conteo x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_count_outs.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and len(D["cells"])==36
    assert sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][0]
    assert c["outs_0"]==0.843 and c["outs_2"]==0.560
    assert c["interaction_2outs_menos_0outs"]==-0.283
    cell={x["group"]:x for x in D["cells"]}
    assert cell["3-0 · 0 outs"]["entropy_bits"]==1.007
    print("OK test_mlb_pitch_entropy_count_outs")
if __name__=="__main__": main()
