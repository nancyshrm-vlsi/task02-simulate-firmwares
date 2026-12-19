"""Run the three validation cases and write validation/validation-results.csv.

Expected values are computed independently of simulator.py (plain comparisons
on the raw CSV), so the observed values come from the simulator.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulator as sim  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "data/original/practice-data.csv")
EMPTY = os.path.join(ROOT, "data/synthetic/empty_input.csv")
BAD = os.path.join(ROOT, "data/synthetic/constraint_violation.csv")
WORK = os.path.join(ROOT, "data/working/simulator_output.csv")


def independent_expectation():
    """Count ALARM rows and transitions straight from the raw CSV."""
    with open(ORIG, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    alarms = sum(1 for r in rows if int(r["value"]) > int(r["threshold"]))
    last, transitions = {}, 0
    for r in rows:
        s = "ALARM" if int(r["value"]) > int(r["threshold"]) else "NORMAL"
        if r["sensor"] in last and last[r["sensor"]] != s:
            transitions += 1
        last[r["sensor"]] = s
    return len(rows), alarms, transitions


def main():
    results = []

    # T01: normal input
    good, rej = sim.read_records(ORIG)
    out = sim.run_simulation(good)
    sim.write_output(WORK, out)
    n, alarms, trans = independent_expectation()
    obs_alarms = sum(1 for r in out if r["sensor_state"] == "ALARM")
    obs_trans = sum(1 for r in out if r["transition"] and r["transition"] != "INIT")
    ok = len(out) == n and not rej and obs_alarms == alarms and obs_trans == trans
    results.append(("T01", "Normal read and state logic (practice-data.csv)",
                    f"{n} rows simulated, {alarms} ALARM states, {trans} transitions, 0 rejected",
                    f"{len(out)} rows simulated, {obs_alarms} ALARM states, {obs_trans} transitions, {len(rej)} rejected",
                    ok, "data/working/simulator_output.csv"))

    # T02: empty input
    try:
        sim.read_records(EMPTY)
        ok2, obs2 = False, "accepted (no rejection)"
    except sim.InputRejected as e:
        obs2 = f"rejected: {e}"
        ok2 = str(e) == "no data rows"
    results.append(("T02", "Empty input (header only, synthetic)",
                    "Rejected with 'no data rows'; nothing simulated", obs2, ok2,
                    "data/synthetic/empty_input.csv"))

    # T03: constraint violation
    good3, rej3 = sim.read_records(BAD)
    lines = [ln for ln, _ in rej3]
    ok3 = lines == [2, 3] and len(good3) == 0
    obs3 = f"{len(rej3)} row(s) rejected at lines {lines}; {len(good3)} simulated"
    results.append(("T03", "Constraint violation (synthetic: bad status, bad sensor, negative value)",
                    "Lines 2 and 3 rejected; 0 rows simulated", obs3, ok3,
                    "data/synthetic/constraint_violation.csv"))

    path = os.path.join(ROOT, "validation/validation-results.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        for tid, case, exp, obs, ok, ev in results:
            w.writerow([tid, case, exp, obs, "PASS" if ok else "FAIL", ev])
            print(f"{tid} {'PASS' if ok else 'FAIL'} | {obs}")


if __name__ == "__main__":
    main()
