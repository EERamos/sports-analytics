#!/usr/bin/env python3
"""Tests pieza 55: tipo/conteo MLB al contacto (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_type_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and "Condicional a contacto" in m["limit_label"]
    t={r["pitch_type"]:r for r in D["by_type"]}
    assert t["FF"]["xwoba"]>0.37 and t["CH"]["xwoba"]<0.35
    assert t["FF"]["residual_vs_count"]>0.015 and t["CH"]["residual_vs_count"]<-0.015
    assert t["SI"]["hr_rate"]<t["FF"]["hr_rate"] and t["SI"]["ev"]>88
    c={r["group"]:r for r in D["by_count"]}
    assert sum(r["n"] for r in c.values())==123869
    assert c["3-0"]["xwoba"]>0.44 and c["0-2"]["xwoba"]<0.34
    g={r["group"]:r for r in D["by_group"]}
    assert g["Adelante el bateador"]["xwoba"]>g["Dos strikes"]["xwoba"]+0.03
    print("OK test_mlb_pitch_type_count")
if __name__=="__main__": main()
