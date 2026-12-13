#!/usr/bin/env python3
"""Tests pieza 307: entropía día x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday_score.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==0
    assert len(D["cells"])==35 and len(D["state_cells"])==49
    assert sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][1]
    assert c["ganando5_entre_semana"]==0.221 and c["ganando5_fin_semana"]==0.204
    assert D["contrasts"][0]["interaction_ganando5_menos_cerrado"]==-0.017
    top=max(D["cells"],key=lambda x:x["entropy_bits"])
    assert top["group"]=="Lunes · Ganando por 5+" and top["entropy_bits"]==3.093
    print("OK test_mlb_pitch_entropy_weekday_score_bip")
if __name__=="__main__": main()
