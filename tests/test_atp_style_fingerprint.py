#!/usr/bin/env python3
"""Tests pieza 177: huella de estilo, revés no observable (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_fingerprint.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["columns"]==49 and m["backhand_like_columns"]==[]
    assert m["matches"]==27038
    p={(x["pair"],x["key"]):x for x in D["persistence"]}
    assert p[("Dura–Arcilla","ace_pct")]["r"]==0.942
    assert p[("Dura–Arcilla","ace_pct")]["players"]==202
    assert p[("Dura–Arcilla","bp_saved_pct")]["r"]<p[("Dura–Arcilla","ace_pct")]["r"]
    s={x["group"]:x for x in D["by_surface"]}
    assert s["Hierba"]["hold_pct"]>s["Dura"]["hold_pct"]>s["Arcilla"]["hold_pct"]
    assert D["players"][0]["name"]=="Jo-Wilfried Tsonga"
    print("OK test_atp_style_fingerprint")
if __name__=="__main__": main()
