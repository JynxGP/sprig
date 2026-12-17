# --- start AI code ---
"""Runs every test and compares the output with the saved .expected file.

    python test/run_tests.py            run all tests
    python test/run_tests.py --update   rewrite the .expected files

Test kinds:
    *.sprig  run as a source file. An optional first line "// args: ..." gives
             extra command-line flags (e.g. --tokens or --ast).
    *.repl   each line is typed into the interactive prompt (tests recovery).
             An "// args:" first line works here too (e.g. -i examples/prime.sprig).
    *.py     a Python test script (Lab 2 hard-coded ASTs).
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPRIG = ROOT / "src" / "sprig.py"


def command_for(test):
    if test.suffix == ".py":
        return [sys.executable, "-u", str(test)], None
    text = test.read_text()
    args = []
    first = text.splitlines()[0] if text else ""
    if first.startswith("// args:"):
        args = first[len("// args:"):].split()
    if test.suffix == ".repl":
        # The "// args:" line is a comment, so typing it into the REPL is harmless.
        return [sys.executable, "-u", str(SPRIG), *args], text
    return [sys.executable, "-u", str(SPRIG), *args, str(test.relative_to(ROOT))], None


def main():
    update = "--update" in sys.argv
    tests = sorted(p for p in (ROOT / "test").rglob("*")
                   if p.suffix in (".sprig", ".repl", ".py") and p.name != "run_tests.py")
    passed = 0
    for test in tests:
        cmd, stdin = command_for(test)
        result = subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, cwd=ROOT)
        output = result.stdout
        expected_file = test.with_suffix(test.suffix + ".expected")
        name = test.relative_to(ROOT)
        if update:
            expected_file.write_text(output)
            print(f"updated {name}")
            continue
        if expected_file.exists() and expected_file.read_text() == output:
            passed += 1
            print(f"PASS {name}")
        else:
            print(f"FAIL {name}\n--- got ---\n{output}")
    if not update:
        print(f"\n{passed}/{len(tests)} tests passed")
        sys.exit(0 if passed == len(tests) else 1)


if __name__ == "__main__":
    main()
# --- end AI code ---
