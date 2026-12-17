"""Tests for headless_batch_report.py."""

from argparse import Namespace

import headless_batch_report as batch
import pytest
import script_test_report
from shared.suite import write_tree

TOOLS = (
    "script_test_report.py",
    "focus_pacing.py",
    "report_mechanic_usage.py",
    "benchmark_report.py",
)
RUN_FILES = {
    "game.log": "",
    "error.log": "",
    "tests/tests_2026_12_11_18_20_47.log": "",
    "saves/final.hoi4": "",
    "saves/TEST_FAIL_USA_annexed.hoi4": "",
}


@pytest.fixture
def run_batch(tmp_path, monkeypatch):
    """Run the batch over two run folders; `codes` sets each tool's exit code."""

    def run(codes=None, drop=()):
        stubs = {
            f"stubs/{tool}": (
                "import sys\nprint(*sys.argv[1:])\n"
                f"sys.exit({(codes or {}).get(tool, 0)})\n"
            )
            for tool in TOOLS
        }
        files = {
            f"{name}/{path}": text
            for name in ("run1", "run2")
            for path, text in RUN_FILES.items()
            if path not in drop
        }
        write_tree(tmp_path, {**stubs, **files, "old/error.log": ""})
        monkeypatch.setattr(batch, "ANALYSIS", tmp_path / "stubs")
        runs = [str(tmp_path / name) for name in ("run1", "run2")]
        out = tmp_path / "out"
        limits = ["--baseline", str(tmp_path / "old/error.log"), "--max-gaps", "5"]
        return batch.main([*runs, *limits, "--out", str(out)]), out

    return run


# case: (tool exit codes, batch exit code)
_VERDICTS = {
    "all pass": ({}, 0),
    "one check fails": ({"benchmark_report.py": 1}, 1),
    "one check is inconclusive": ({"script_test_report.py": 2}, 2),
    "a failure outranks an inconclusive check": (
        {"script_test_report.py": 2, "focus_pacing.py": 1},
        1,
    ),
}


@pytest.mark.parametrize(
    ("codes", "expected"), _VERDICTS.values(), ids=_VERDICTS.keys()
)
def test_verdict(run_batch, codes, expected):
    assert run_batch(codes)[0] == expected


def test_each_report_is_saved_with_its_inputs(run_batch):
    _, out = run_batch()
    assert sorted(path.name for path in out.iterdir()) == [
        "focus-pacing-run1.txt",
        "focus-pacing-run2.txt",
        "mechanic-usage-run1.txt",
        "mechanic-usage-run2.txt",
        "new-errors-run1.txt",
        "new-errors-run2.txt",
        "script-tests-run1.txt",
        "script-tests-run2.txt",
    ]
    for run in ("run1", "run2"):
        tests = (out / f"script-tests-{run}.txt").read_text(encoding="utf-8")
        assert tests.strip() == str(
            out.parent / run / "tests/tests_2026_12_11_18_20_47.log"
        )
    usage = (out / "mechanic-usage-run1.txt").read_text(encoding="utf-8")
    assert "final.hoi4" in usage
    assert "TEST_FAIL" not in usage


def test_extra_resolutions_cannot_cover_another_run(tmp_path):
    passed = "OK - sample ( 2000.1.1 )\n"
    write_tree(
        tmp_path,
        {
            "run1/tests/tests_first.log": passed,
            "run1/tests/tests_extra.log": passed,
            "run2/tests/tests_second.log": 'CONFIG - sample {"acceptable_fail_rate": 0.0}\n',
        },
    )
    args = Namespace(
        runs=[tmp_path / "run1", tmp_path / "run2"],
        gap_days=180,
        max_gaps=5,
        baseline=tmp_path / "old.log",
    )
    verdicts = [
        script_test_report.main(command[1:])
        for _, command in batch.build_checks(args)
        if command[0] == "script_test_report.py"
    ]
    assert verdicts == [0, 2]


@pytest.mark.parametrize("missing", ["game.log", "saves/final.hoi4"])
def test_incomplete_run_folder_is_refused(run_batch, missing):
    with pytest.raises(SystemExit) as stopped:
        run_batch(drop=(missing,))
    assert stopped.value.code == 2
