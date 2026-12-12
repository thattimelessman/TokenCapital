"""
OWNER: Ananya
Workload / task-difficulty feature extraction.

This module estimates how "hard" a request is, so routing (static rules
first, adaptive bandit later in Phase 3) can make informed decisions.

For GSM8K specifically (grade-school math), difficulty roughly correlates
with: prompt length, number of distinct numbers in the problem, and
presence of multi-step reasoning indicator words ("then", "after", "total").
This is a heuristic, not a trained classifier — good enough for Phase 1/2
static rules. A learned difficulty estimator could replace this in Phase 3
without changing the function signature below.
"""

from __future__ import annotations

import re

from app.schemas import RequestContext

# Words that tend to indicate multi-step reasoning in GSM8K-style problems.
_MULTISTEP_INDICATORS = {
    "then", "after", "remaining", "total", "altogether", "left",
    "each", "difference", "combined", "average",
}

_NUMBER_PATTERN = re.compile(r"\b\d+(\.\d+)?\b")


def extract_difficulty(ctx: RequestContext) -> float:
    """
    Returns a difficulty score in [0.0, 1.0]. Higher = harder.

    This is intentionally simple for Phase 1/2 — it should be easy for
    the team to reason about and debug. Do not add ML here yet; that's
    explicitly Phase 3 (adaptive bandit) territory.
    """
    prompt = ctx.prompt

    word_count = len(prompt.split())
    number_count = len(_NUMBER_PATTERN.findall(prompt))
    lower_prompt = prompt.lower()
    multistep_hits = sum(1 for word in _MULTISTEP_INDICATORS if word in lower_prompt)

    # Normalize each signal roughly into [0, 1] using simple caps, then average.
    # These caps are heuristic starting points — tune once you have real
    # GSM8K examples loaded (see Mazhar's workload module) and can observe
    # the actual distribution of these stats.
    length_signal = min(word_count / 80, 1.0)
    number_signal = min(number_count / 6, 1.0)
    multistep_signal = min(multistep_hits / 3, 1.0)

    difficulty = (length_signal + number_signal + multistep_signal) / 3
    return round(difficulty, 4)


def classify_task_category(ctx: RequestContext) -> str:
    """
    Simple bucket label for logging/analysis — not used for routing math
    directly, but useful for the dashboard to show "easy vs hard" splits.
    """
    difficulty = extract_difficulty(ctx)
    if difficulty < 0.35:
        return "simple_arithmetic"
    elif difficulty < 0.65:
        return "moderate_reasoning"
    else:
        return "multi_step_reasoning"
