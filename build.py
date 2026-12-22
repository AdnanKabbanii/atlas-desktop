"""Run on the target OS from an environment with PyInstaller installed."""

from pathlib import Path
import sys, subprocess

root = Path(__file__).resolve().parent
assets = ["atlas.png", "OFL.txt", "LICENSE", "README.md"] + [
    p.name for p in root.glob("Inter*.ttf")
]
args = [
    sys.executable,
    "-m",
    "PyInstaller",
    "--noconfirm",
    "--clean",
    "--windowed",
    "--onedir",
    "--name",
    "AtlasBeta",
]
for asset in assets:
    args += ["--add-data", asset + ":."]
subprocess.run(args + ["main.py"], cwd=root, check=True)
