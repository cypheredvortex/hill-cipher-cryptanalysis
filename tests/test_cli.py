from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_cli_keygen_and_attack():
    out = subprocess.check_output(
        [sys.executable, str(ROOT / "main.py"), "keygen", "-n", "3", "--seed", "7"],
        cwd=ROOT,
        text=True,
    )
    assert "Clé valide générée (n=3)" in out
