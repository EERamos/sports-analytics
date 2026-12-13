#!/usr/bin/env python3
"""Tests pieza 63: auditoría barrel MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_barrel_audit.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and m["barrels"]==8801
    assert "Condicional a contacto" in m["limit_label"] and "reconstruida" in m["limit_label"]
    c=D["categories"]
    assert c[0]["xwoba"]>1.2 and c[0]["hr_pct"]>0.5
    assert c[0]["xwoba"]>1.8*c[1]["xwoba"]>c[3]["xwoba"]
    p=D["persistence"]
    assert p["hard_hit_rate"]["r"]>p["barrel_rate"]["r"]>p["xwoba"]["r"]
    top=D["batters"][0]; assert top["player"]=="Judge, Aaron" and top["barrel_rate"]>0.2
    surf=[s for s in D["surface"] if s["la_bin"]=="20–30°" and s["ev_bin"]=="105+"]
    assert surf and surf[0]["xwoba"]>1.6
    print("OK test_mlb_barrel_audit")
if __name__=="__main__": main()
