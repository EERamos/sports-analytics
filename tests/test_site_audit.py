#!/usr/bin/env python3
"""Test: auditoría estática del sitio (enlaces + a11y) en modo strict."""
import subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

def main():
    r = subprocess.run([sys.executable, str(REPO / "scripts/audit_site.py"), "--strict"],
                       capture_output=True, text=True)
    print(r.stdout.strip())
    assert r.returncode == 0, r.stdout + r.stderr
    assert "0 errores, 0 avisos" in r.stdout
    print("OK test_site_audit")

if __name__ == "__main__":
    main()
