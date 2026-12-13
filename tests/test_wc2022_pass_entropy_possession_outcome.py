#!/usr/bin/env python3
"""Tests pieza 248: entropía por desenlace de la posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_outcome.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert D["meta"]["possession_outcome_field_present"] is False
    o={x["outcome"]:x for x in D["by_outcome"]}
    assert o["tiro"]["passes"]==10002 and o["sin_tiro"]["passes"]==58513
    assert o["tiro"]["joint_entropy_bits"]==5.162 and o["sin_tiro"]["joint_entropy_bits"]==5.245
    c=D["contrasts"][0]
    assert c["tiro_menos_sin_tiro"]==-0.083 and c["primer_pase_tiro_menos_sin_tiro"]==-0.149
    assert c["nace_ataque"]==-0.188 and c["nace_defensivo"]==0.07
    assert D["contrasts"][2]["tiro_menos_sin_tiro"]==7.87
    print("OK test_wc2022_pass_entropy_possession_outcome")
if __name__=="__main__": main()
