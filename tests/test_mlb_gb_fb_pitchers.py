#!/usr/bin/env python3
"""Tests pieza 67: perfil rodado/elevado (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_gb_fb_pitchers.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123929 and m["pitchers_300"]==135
    assert "Condicional a contacto" in m["limit_label"]
    q=D["quintiles_gb"]; assert len(q)==5
    assert q[-1]["gb_rate"]>0.49>q[0]["gb_rate"]
    assert q[-1]["hr_pct"]<q[0]["hr_pct"]-0.015
    assert abs(q[-1]["hr_per_fb"]-q[0]["hr_per_fb"])<0.01
    assert abs(q[-1]["xwoba"]-q[0]["xwoba"])<0.02
    c=D["correlations"]; assert c["gb_vs_hr_pct"]<-0.5 and abs(c["gb_vs_hr_per_fb"])<0.1
    p=D["persistence"]; assert p["gb_rate"]["r"]>0.6>p["xwoba"]["r"]>p["hr_pct"]["r"]
    assert D["pitchers"][0]["pitcher"]=="Cristopher Sánchez"
    print("OK test_mlb_gb_fb_pitchers")
if __name__=="__main__": main()
