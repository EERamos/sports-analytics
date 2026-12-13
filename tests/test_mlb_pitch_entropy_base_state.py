#!/usr/bin/env python3
"""Tests pieza 211: entropía por bases BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_base_state.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["columns"]==119
    assert set(m["base_fields"])=={"on_1b","on_2b","on_3b"}
    assert sum(x["bip"] for x in D["by_state"])==123869
    assert sum(x["bip"] for x in D["league"])==123869
    lg={x["bucket"]:x for x in D["league"]}
    assert lg["empty"]["entropy_bits"]==2.822 and lg["risp"]["entropy_bits"]==2.922
    assert m["pitchers_qualified"]==135 and m["pitchers_delta"]==135
    assert sum(x["pitchers"] for x in D["by_delta"])==135
    assert D["pitchers"][0]["name"]=="Bubba Chandler"
    print("OK test_mlb_pitch_entropy_base_state")
if __name__=="__main__": main()
