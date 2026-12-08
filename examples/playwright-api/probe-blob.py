"""Check real Playwright blob-to-JUnit merge with synthetic failures."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CLI = HERE / "node_modules" / "@playwright" / "test" / "cli.js"
TITLE = "preserves a diagnostic per project"


def run(argv, cwd, env, expected):
    proc = subprocess.run(argv, cwd=cwd, env=env, capture_output=True,
                          text=True, timeout=60, check=False)
    if proc.returncode != expected:
        raise RuntimeError(f"Expected exit {expected}, got {proc.returncode}\n"
                           f"{proc.stdout}\n{proc.stderr}")
    return proc.stdout


def main():
    if not CLI.is_file():
        raise SystemExit("Run npm ci --ignore-scripts in this example first.")
    env = {key: os.environ[key] for key in ("PATH", "TEMP", "TMP", "TMPDIR")
           if key in os.environ}
    env.update({"PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD": "1", "LANG": "C.UTF-8",
                "PYTHONNOUSERSITE": "1", "CASE": "blob"})
    with tempfile.TemporaryDirectory(prefix="playwright-junit-blob-") as temp:
        work = Path(temp)
        blobs = work / "blobs"
        run(["node", str(CLI), "test", "--config", str(HERE / "playwright.config.mjs"),
             "--reporter=blob", "--output", str(work / "test-results")],
            work, dict(env, PLAYWRIGHT_BLOB_OUTPUT_DIR=str(blobs)), 1)
        for label, include_project in (("default", False), ("project-prefix", True)):
            xml = work / f"{label}.xml"
            merge_env = dict(env, PLAYWRIGHT_JUNIT_OUTPUT_FILE=str(xml))
            if include_project:
                merge_env["PLAYWRIGHT_JUNIT_INCLUDE_PROJECT_IN_TEST_NAME"] = "1"
            run(["node", str(CLI), "merge-reports", "--reporter=junit", str(blobs)],
                work, merge_env, 0)
            rows = tuple(ET.parse(xml).iter("testcase"))
            wanted = ({TITLE} if not include_project else
                      {f"[{project}] {TITLE}" for project in ("api-one", "api-two")})
            if (len(rows) != 2 or {row.get("classname") for row in rows} != {"catalog.spec.mjs"}
                    or {row.get("name") for row in rows} != wanted
                    or any(row.find("failure") is None for row in rows)):
                raise RuntimeError(f"Unexpected XML cases for {label}")
            before = xml.read_bytes()
            cmd = [sys.executable, "-B", "-m", "junit_collision_check", str(xml)]
            output = run(cmd, ROOT, env, 0 if include_project else 1)
            blocked = run(cmd + ["--identity", "gitlab"], ROOT, env, 2)
            if "UNSUPPORTED_GITLAB_PROFILE" not in blocked or before != xml.read_bytes():
                raise RuntimeError("Unexpected GitLab profile diagnostic or XML mutation")
            print(f"{label}: {output.splitlines()[0]}; 2 reported failures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
