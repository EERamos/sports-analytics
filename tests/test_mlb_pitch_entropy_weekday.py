#!/usr/bin/env python3
"""Tests pieza 235: entropía por día de semana BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["day_night_fields"]==[] and m["columns"]==119
    assert sum(x["bip"] for x in D["by_weekday"])==123869
    d={x["weekday"]:x for x in D["by_weekday"]}
    assert d["Lunes"]["entropy_bits"]==2.864 and d["Jueves"]["entropy_bits"]==2.839
    w={x["group"]:x for x in D["weekend"]}
    assert w["Fin de semana (sáb–dom)"]["entropy_bits"]==2.857
    assert w["Entre semana (lun–vie)"]["entropy_bits"]==2.854
    print("OK test_mlb_pitch_entropy_weekday")
if __name__=="__main__": main()
