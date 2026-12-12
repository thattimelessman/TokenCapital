"""
OWNER: Mazhar
GSM8K dataset loader.

GSM8K is distributed as JSONL with fields {"question": ..., "answer": ...}
where the answer field contains step-by-step reasoning ending in
"#### <final_numeric_answer>". We only need the question and the final
numeric answer for our exact-match evaluation (see evaluation pipeline,
Phase 3).

Download the dataset once (see download_gsm8k.py helper below, or the
official repo: https://github.com/openai/grade-school-math) and point
GSM8K_PATH at the local file. We do NOT fetch it over the network at
runtime — that would make every experiment run network-dependent.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

GSM8K_PATH = Path("data/gsm8k/test.jsonl")

_FINAL_ANSWER_PATTERN = re.compile(r"####\s*(-?[\d,]+(?:\.\d+)?)")


@dataclass
class GSM8KProblem:
    question: str
    final_answer: str   # kept as string for exact-match comparison; strip commas for numeric compare
    raw_solution: str    # full step-by-step reasoning, kept for reference/debugging


def _parse_final_answer(answer_field: str) -> str:
    match = _FINAL_ANSWER_PATTERN.search(answer_field)
    if not match:
        raise ValueError(f"Could not find '#### <answer>' pattern in: {answer_field[:100]}...")
    return match.group(1).replace(",", "")


def load_gsm8k(path: Path = GSM8K_PATH, limit: int | None = None) -> list[GSM8KProblem]:
    """
    Load GSM8K problems from a local JSONL file.

    Args:
        limit: if set, only load the first N problems. Useful for quick
               pipeline testing before running a full experiment.

    Raises:
        FileNotFoundError with a helpful message if the dataset hasn't
        been downloaded yet.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"GSM8K dataset not found at {path}. Download it first — see "
            f"https://github.com/openai/grade-school-math/tree/master/grade_school_math/data "
            f"and place test.jsonl at this path."
        )

    problems = []
    with open(path) as f:
        for i, line in enumerate(f):
            if limit is not None and i >= limit:
                break
            row = json.loads(line)
            problems.append(GSM8KProblem(
                question=row["question"],
                final_answer=_parse_final_answer(row["answer"]),
                raw_solution=row["answer"],
            ))
    return problems


def check_answer_correct(predicted_text: str, problem: GSM8KProblem) -> bool:
    """
    Very simple exact-match checker: looks for the expected final answer
    number anywhere in the predicted text. This is intentionally lenient
    for Phase 1/2 pipeline testing — the real evaluation pipeline (Phase 3,
    see app/evaluation/) should tighten this up (e.g. requiring the answer
    appear in a clearly-labeled final position, handling formatting edge
    cases like "$42" vs "42").
    """
    expected = problem.final_answer.strip()
    # crude but workable: strip commas/currency symbols from predicted text too
    cleaned_prediction = predicted_text.replace(",", "").replace("$", "")
    return expected in cleaned_prediction
