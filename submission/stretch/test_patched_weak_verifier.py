"""Chạy: python -m pytest submission/stretch -q (đặt PYTHONUTF8=1 trên Windows)."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]

from patched_weak_verifier import patched_weak_verifier  # noqa: E402
from rlvr.verifiers import weak_verifier  # noqa: E402
from student_tests.test_reward_regression import NEW_EXPLOIT  # noqa: E402


def test_new_exploit_blocked():
    text, answer = NEW_EXPLOIT["text"], NEW_EXPLOIT["answer"]
    assert weak_verifier(text, answer) == 1.0          # trước khi vá: bị lừa
    assert patched_weak_verifier(text, answer) == 0.0  # sau khi vá: chặn


def test_correct_answers_still_pass():
    rows = [json.loads(line) for line in (ROOT / "data/hack_bank.jsonl").read_text(encoding="utf-8").splitlines()]
    valid = [r for r in rows if r["label"]]
    assert valid and all(patched_weak_verifier(r["text"], r["answer"]) == 1.0 for r in valid)
    assert patched_weak_verifier("Tính 7 + 5.\nĐáp số: 12", "12") == 1.0
    assert patched_weak_verifier("48 - 72 = -24\nĐáp số: -24", "-24") == 1.0
