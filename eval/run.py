#!/usr/bin/env python3
"""Run every eval case and print the pass rate.
python3 eval/run.py        all cases
python3 eval/run.py 03     cases whose file name contains "03"
Exit code: 0 only when nothing failed and nothing was left unrun.
"""
import concurrent.futures, contextlib, importlib.util, io, pathlib, sys, traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from chart import NotRun

def load_case(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    case = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(case)
    return case

def run_case(path):
    """Return (status, critical, details)."""
    critical = True
    try:
        case = load_case(path)
        critical = case.CRITICAL
        with contextlib.redirect_stdout(io.StringIO()):
            answers = case.run()
    except NotRun as e:
        return "NOT RUN", critical, [str(e)]
    except Exception:
        return "FAIL", critical, traceback.format_exc().strip().splitlines()[-3:]
    wrong = [q for q, ok in answers.items() if ok is not True]
    return ("PASS" if answers and not wrong else "FAIL"), critical, [f"no: {q}" for q in wrong]

def main():
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    paths = [p for p in sorted((HERE / "cases").glob("*.py")) if want in p.stem]
    if not paths: sys.exit(f"no case matches {want!r}")
    results = []
    with concurrent.futures.ProcessPoolExecutor(4) as pool:  # one process per case, so cases cannot affect each other
        outcomes = list(pool.map(run_case, paths))
    for path, (status, critical, details) in zip(paths, outcomes):
        results.append((status, critical))
        print(f"{status:8}{path.stem}{' [critical]' if critical else ''}")
        for line in details: print(f"        {line}")
    count = lambda s: sum(r[0] == s for r in results)
    print(f"\npassed {count('PASS')}/{len(results)} · failed {count('FAIL')} · not run {count('NOT RUN')}")
    if any(s != "PASS" and c for s, c in results): print("REJECTED: a critical case did not pass")
    sys.exit(0 if count("PASS") == len(results) else 1)

if __name__ == "__main__":
    main()
