#!/usr/bin/env python3
"""Tests pieza 148: entradas al área WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_box_entries.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["entries"]==4233 and m["total_passes"]==68515
    t={x["group"]:x for x in D["by_type"]}
    assert sum(x["n"] for x in D["by_type"])==4233
    assert t["Filtrado"]["xg_per_entry"]>t["Cutback"]["xg_per_entry"]>t["Otro pase"]["xg_per_entry"]
    assert t["Cutback"]["shot_pct"]>0.38
    h={x["group"]:x for x in D["by_height"]}
    assert h["Ground Pass"]["xg_per_entry"]>h["High Pass"]["xg_per_entry"]
    assert D["teams"][0]["name"]=="Germany"
    print("OK test_wc2022_box_entries")
if __name__=="__main__": main()
