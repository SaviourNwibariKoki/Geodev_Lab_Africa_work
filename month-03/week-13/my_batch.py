"""Independent batch run on this project's own Month 2/3 CSV data."""
from pathlib import Path
import shutil
import tempfile

from batch_convert import run_batch

ROOT = Path(__file__).resolve().parents[2]
WEEK = Path(__file__).resolve().parent
SOURCE = ROOT / "data"
SUMMARY = WEEK / "my_batch_summary.csv"
LOG = WEEK / "my_batch_run.log"

with tempfile.TemporaryDirectory(prefix="week13_inputs_") as temporary:
    input_dir = Path(temporary)
    shutil.copy2(SOURCE / "week10_settlement_points.csv", input_dir / "port_harcourt_settlements.csv")
    shutil.copy2(SOURCE / "facilities.csv", input_dir / "port_harcourt_facilities.csv")
    # Deliberate failure: the converter should log this and continue.
    (input_dir / "deliberate_failure.csv").write_text("name,value\nmissing_coordinates,1\n", encoding="utf-8")
    failures = run_batch(input_dir, WEEK / "outputs_my_batch", SUMMARY, LOG)

print(f"Independent batch complete with {failures} deliberate/recorded failure(s).")
print(f"Summary written to {SUMMARY}")
print(f"Log written to {LOG}")
