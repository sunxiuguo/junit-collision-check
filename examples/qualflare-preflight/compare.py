"""Compare two local preflight contracts using disposable, synthetic reports."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree.ElementTree import Element, SubElement, tostring

REPO = Path(__file__).resolve().parents[2]
CASES = {
    "distinct-pass": ([("Cart", "card", "pass"), ("Cart", "cash", "pass")], (0, 0)),
    "distinct-failure": ([("Cart", "card", "failure"), ("Cart", "cash", "pass")], (0, 0)),
    "conflicting-repeat": ([("Cart", "card", "pass"), ("Cart", "card", "failure")], (0, 1)),
    "consistent-repeat": ([("Cart", "card", "pass"), ("Cart", "card", "pass")], (0, 1)),
    "same-name-different-class": (
        [("Mobile", "card", "pass"), ("Web", "card", "failure")], (0, 0)
    ),
    "truncated-xml": (None, (1, 2)),
}


def make_xml(rows):
    if rows is None:
        return b"<testsuite><testcase"
    suite = Element(
        "testsuite", name="Synthetic", tests=str(len(rows)),
        failures=str(sum(status == "failure" for _, _, status in rows)),
    )
    for classname, name, status in rows:
        testcase = SubElement(suite, "testcase", classname=classname, name=name, time="0.01")
        if status == "failure":
            SubElement(testcase, "failure", message="synthetic assertion")
    return tostring(suite, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qf", default="qf", help="Path to an installed Qualflare qf 0.4.0 executable")
    args = parser.parse_args()
    executable = shutil.which(args.qf)
    if executable is None:
        parser.error("qf executable not found")
    qf = str(Path(executable).resolve())
    with tempfile.TemporaryDirectory(prefix="jcc-qf-") as temporary:
        base = Path(temporary)
        (base / "home").mkdir()
        (base / "config").mkdir()
        environment = {
            "PATH": os.environ.get("PATH", os.defpath),
            "HOME": str(base / "home"),
            "XDG_CONFIG_HOME": str(base / "config"),
            "PYTHONPATH": str(REPO),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        version = subprocess.run([qf, "version"], cwd=base, env=environment,
                                 capture_output=True, text=True, timeout=15)
        print(version.stdout.strip() or version.stderr.strip())
        if version.returncode != 0 or not version.stdout.startswith("qf 0.4.0 "):
            print("This demonstration was verified on qf 0.4.0; use that version.", file=sys.stderr)
            return 2
        failures = 0
        for name, (rows, expected) in CASES.items():
            fixture = base / f"{name}.xml"
            fixture.write_bytes(make_xml(rows))
            commands = (
                [qf, "validate", str(fixture), "--format", "junit"],
                [sys.executable, "-m", "junit_collision_check", str(fixture)],
            )
            actual = []
            for command in commands:
                result = subprocess.run(command, cwd=base, env=environment,
                                        capture_output=True, text=True, timeout=25)
                actual.append(result.returncode)
                if tuple(actual) == expected[:len(actual)]:
                    continue
                print(result.stdout, result.stderr, file=sys.stderr)
            matched = tuple(actual) == expected
            failures += not matched
            print(f"{name}: qf={actual[0]} jcc={actual[1]} "
                  f"{'PASS' if matched else 'DIFFERENT'} fixture={hashlib.sha256(fixture.read_bytes()).hexdigest()[:12]}")
        return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
