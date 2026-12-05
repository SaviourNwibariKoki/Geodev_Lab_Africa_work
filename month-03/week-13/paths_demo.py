"""Week 13: demonstrate safe, portable pathlib paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
OUTPUTS = Path(__file__).resolve().parent / "outputs"

print("Repository:", ROOT)
print("Input data:", DATA)
print("Output folder:", OUTPUTS)
print("Input folder exists:", DATA.is_dir())
print("CSV inputs:", len(list(DATA.glob("*.csv"))))
