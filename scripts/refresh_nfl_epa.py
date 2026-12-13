#!/usr/bin/env python3
"""Refresca NFL EPA desde nflverse (release pbp) y estampa corte.
Uso: .venv/bin/python scripts/refresh_nfl_epa.py [--season 2026]"""
import argparse, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser(); ap.add_argument("--season",type=int); a=ap.parse_args()
cmd=[sys.executable,str(ROOT/"nfl/src/nfl_qb_epa.py"),"--refresh"]
if a.season: cmd+=["--season",str(a.season)]
subprocess.run(cmd,check=True)
out=ROOT/"docs/data/nfl_qb_epa.json"
if out.exists():
    d=json.loads(out.read_text()); d["refrescado_utc"]=datetime.now(timezone.utc).isoformat(timespec="seconds")
    d["fuente"]="nflverse open data (play-by-play nflfastR), release pbp"
    out.write_text(json.dumps(d,ensure_ascii=False,indent=2))
    print("Corte en datos:",(d.get("meta") or {}).get("corte") or d.get("corte"),"· refrescado",d["refrescado_utc"])
