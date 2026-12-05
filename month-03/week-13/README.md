# Week 13: Batch processing and automation

This week turns the coordinate-CSV conversion from Week 10 into a repeatable batch job. The scripts use `pathlib` for portable paths, process every CSV in an input folder, continue after an error, and write both a compact summary and a timestamped run log.

## Files

- `paths_demo.py` demonstrates repository-relative paths.
- `batch_convert.py` is the reusable batch converter.
- `inputs/` contains two small copies of my real Port Harcourt CSV inputs for a reproducible demonstration.
- `batch_summary.csv` and `batch_run.log` record the successful demonstration run.
- `my_batch.py` is my independent run using my Month 2/3 data plus one deliberately malformed file.
- `my_batch_summary.csv` and `my_batch_run.log` prove that the malformed file was logged as a failure while the valid files continued processing.

## The Egbeda fix

The converter now derives the area name from the complete filename stem, normalises separators and case, and explicitly preserves the correct spelling `Egbeda`. This fixes the earlier filename/name handling problem where the area label could be shortened or misspelled. The output layer name is also written into the log.

## Run it

From the repository root:

```bash
python month-03/week-13/paths_demo.py
python month-03/week-13/batch_convert.py \
  month-03/week-13/inputs \
  month-03/week-13/outputs \
  month-03/week-13/batch_summary.csv \
  month-03/week-13/batch_run.log
python month-03/week-13/my_batch.py
```

The independent run intentionally creates `deliberate_failure.csv` without longitude/latitude columns. The log records `missing coordinate columns`, while the two valid Port Harcourt files still finish successfully. Converted GeoPackages are kept in ignored output folders and are not committed.
