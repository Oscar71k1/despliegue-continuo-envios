"""Prepara directorios y conecta el evento post-commit al pipeline."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".runtime"

def preparar():
    for name in ("liberacion", "produccion", "evidencia"):
        (STATE / name).mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    preparar()
    (ROOT / "hooks/post-commit").chmod(0o755)
    for key, value in (("core.hooksPath", "hooks"), ("release.python", sys.executable)):
        subprocess.run(["git", "config", "--local", key, value], cwd=ROOT, check=True)
    print("Entorno preparado y hook vinculado.")
