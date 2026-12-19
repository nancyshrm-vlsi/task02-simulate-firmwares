# Task 02: Simulate firmware (Sensor monitor, simulated)

Fictional practice case. Inputs are the supplied practice data and synthetic test files.
Builds on Task 01 (same six-field spec and validation rules).

## Contents
- `scripts/simulator.py`: simulator code. Reads records, checks each row, runs threshold state logic, writes output.
- `scripts/run_validation.py`: runs the three validation cases and writes `validation/validation-results.csv`.
- `data/original/`: unchanged copies of the supplied inputs.
- `data/working/simulator_output.csv`: working output (original fields plus `sensor_state` and `transition`).
- `data/synthetic/`: synthetic test inputs (empty file, constraint violation).

## Logic (per sensor)
- `NORMAL` -> `ALARM` when `value > threshold`.
- `ALARM` -> `NORMAL` when `value <= threshold`.
- First reading of each sensor is marked `INIT`.
- `status` (open / pending / closed) is a workflow field from the data, not the sensor state. It is not used by the logic.
- Rows that fail the Task 01 rules are not simulated. They are reported by line number, never silently filled.

## Workflow (original to output)
1. Keep the original input in `data/original/` (unchanged).
2. Start from the Task 01 rules (baseline rebuilt in `simulator.py`; Task 01 output was not reused directly).
3. `python3 scripts/simulator.py` reads the original and writes `data/working/simulator_output.csv`.
4. `python3 scripts/run_validation.py` runs T01 to T03 and records expected vs observed.

## Reproduce
```
python3 scripts/run_validation.py
python3 scripts/simulator.py    # optional: simulate the original input directly
```
Python 3 standard library only. Expected: T01, T02, T03 all PASS.

## Validation summary
| ID | Case | Expected | Result |
|---|---|---|---|
| T01 | Normal read and state logic (24 rows) | 24 simulated, 13 ALARM states, 13 transitions, 0 rejected | PASS |
| T02 | Empty input (header only) | Rejected, "no data rows" | PASS |
| T03 | Synthetic constraint violation | Lines 2 and 3 rejected, 0 simulated | PASS |

T01 expected values are computed separately from the raw CSV in `run_validation.py`, not from the simulator output.

## Limitations
- "Simulated read" means reading rows from a file in order. No real sensor, timing or hardware is involved.
- Threshold logic is a simple two-state comparison. No hysteresis, debounce or time windows.
- Units of `value` and `threshold` are unknown (as in Task 01) and not converted.
- The simulator does not reuse Task 01 output files; it rebuilds the same rules.
- Three test cases only, on a 24-row practice dataset.
