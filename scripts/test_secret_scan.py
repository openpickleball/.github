# SPDX-License-Identifier: Apache-2.0
"""Tests for the scan step of actions/secret-scan/action.yml.

scripts/check_scan_secrets.sh checks the scan itself. These tests check that
the step keeps the runner from obeying workflow commands in the scan's
output. They run with the standard library alone, as the `scripts` workflow
runs them:

    python3 -I scripts/test_secret_scan.py
"""

import os
import subprocess
import sys
import tempfile
import textwrap
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ACTION = ROOT / "actions" / "secret-scan" / "action.yml"

STOP = "::stop-commands::"

# Prints its arguments and a workflow command on stdout, then a line with no
# newline at the end on stderr.
STUB = """\
echo "arguments: $*"
echo "a##[add-mask]zzz.txt"
printf 'last line, on stderr' >&2
exit {status}
"""


def _scan_step() -> str:
    """The `run:` block of the "Scan the history" step."""
    _, found, step = ACTION.read_text(encoding="utf-8").partition(
        "- name: Scan the history\n"
    )
    assert found, "no step named Scan the history"
    before, found, rest = step.partition("run: |\n")
    assert found, "the step has no run: block"
    indent = len(before) - len(before.rstrip(" "))
    block: list[str] = []
    for line in rest.splitlines():
        if line.strip() and len(line) - len(line.lstrip(" ")) <= indent:
            break
        block.append(line)
    return textwrap.dedent("\n".join(block)) + "\n"


def _run_step(status: int) -> tuple[int, list[str], Path]:
    """Run the step with a stub scan that exits with this status.

    Returns the step's exit status, its output lines, and its RUNNER_TEMP.
    """
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        action_path = root / "actions" / "secret-scan"
        action_path.mkdir(parents=True)
        (root / "scripts").mkdir()
        (root / "scripts" / "scan_secrets.sh").write_text(
            STUB.format(status=status), encoding="utf-8"
        )
        step = root / "step.sh"
        step.write_text(_scan_step(), encoding="utf-8")
        env = {
            "PATH": os.environ["PATH"],
            "GITHUB_ACTION_PATH": str(action_path),
            "RUNNER_TEMP": str(root),
        }
        # The options GitHub uses for `shell: bash`.
        done = subprocess.run(  # noqa: S603 - a list of arguments, no shell
            ["bash", "--noprofile", "--norc", "-eo", "pipefail", str(step)],  # noqa: S607 - the runner's own bash
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            check=False,
        )
    return done.returncode, done.stdout.splitlines(), root


def _token(lines: list[str]) -> str:
    assert lines[0].startswith(STOP), lines[0]
    return lines[0].removeprefix(STOP)


def test_the_scan_output_is_between_the_stop_and_resume_commands() -> None:
    _, lines, root = _run_step(0)
    token = _token(lines)
    assert lines[-1] == f"::{token}::", lines
    between = lines[1:-1]
    assert f"arguments: {root}/gitleaks HEAD" in between, lines
    assert "a##[add-mask]zzz.txt" in between, lines
    assert "last line, on stderr" in between, lines


def test_the_token_is_long_and_differs_between_runs() -> None:
    first = _token(_run_step(0)[1])
    second = _token(_run_step(0)[1])
    assert len(first) >= 32, first
    assert first != second


def test_commands_resume_and_the_status_is_kept_when_the_scan_fails() -> None:
    for status in (0, 1, 3):
        returncode, lines, _ = _run_step(status)
        assert returncode == status, (returncode, status)
        assert lines[-1] == f"::{_token(lines)}::", lines


def test_the_workflow_runs_these_tests() -> None:
    workflow = (ROOT / ".github" / "workflows" / "scripts.yml").read_text(
        encoding="utf-8"
    )
    assert "python3 -I scripts/test_secret_scan.py" in workflow


def main() -> int:
    tests: list[tuple[str, Callable[[], None]]] = [
        (name, value)
        for name, value in globals().items()
        if name.startswith("test_") and callable(value)
    ]
    failed = 0
    for name, test in tests:
        try:
            test()
        except AssertionError as error:
            failed += 1
            print(f"FAIL {name}: {error!r}")
        else:
            print(f"ok   {name}")
    print(f"{len(tests) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
