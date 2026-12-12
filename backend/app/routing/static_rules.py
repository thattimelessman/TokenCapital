"""
OWNER: Ananya
Static, rule-based routing strategy — Strategy B from the synopsis'
experimental design (Section 8).

Logic: easy requests (low difficulty score) go to a cheap model, hard
requests go to a stronger model. The thresholds below are a starting
point — they should be tuned once real experiment data is available,
but the THRESHOLDS SHOULD STAY FIXED once you start the actual
experimental comparisons (Phase 3/4), since the whole point of a
"static" baseline is that it does not change during the experiment.
Changing it mid-experiment would invalidate the comparison.
"""

from __future__ import annotations

from app.routing.difficulty import extract_difficulty
from app.schemas import RequestContext, RoutingDecision, RoutingStrategy, ModelName

# Fixed thresholds for Phase 2 baseline. Document any change to these with
# a comment + git commit message explaining why, since this is one of our
# three compared strategies and changes affect reproducibility.
EASY_THRESHOLD = 0.35
HARD_THRESHOLD = 0.65


def route_static(ctx: RequestContext) -> RoutingDecision:
    """
    Strategy B: Static rule-based routing.

    - difficulty < EASY_THRESHOLD        -> cheapest model
    - EASY_THRESHOLD <= difficulty < HARD_THRESHOLD -> mid-tier model
    - difficulty >= HARD_THRESHOLD       -> strongest model
    """
    difficulty = extract_difficulty(ctx)

    if difficulty < EASY_THRESHOLD:
        model = ModelName.GEMINI_FLASH
        reasoning = f"difficulty={difficulty:.2f} < {EASY_THRESHOLD} -> routed to cheapest model"
    elif difficulty < HARD_THRESHOLD:
        model = ModelName.GPT_4O_MINI
        reasoning = f"{EASY_THRESHOLD} <= difficulty={difficulty:.2f} < {HARD_THRESHOLD} -> routed to mid-tier model"
    else:
        model = ModelName.GPT_4O
        reasoning = f"difficulty={difficulty:.2f} >= {HARD_THRESHOLD} -> routed to strongest model"

    return RoutingDecision(
        chosen_model=model,
        strategy_used=RoutingStrategy.STATIC_RULES,
        reasoning=reasoning,
        difficulty_score=difficulty,
    )


def route_always_strongest(ctx: RequestContext) -> RoutingDecision:
    """
    Strategy A: Always strongest model — the quality-oriented cost
    reference baseline from the synopsis' experimental design.
    """
    return RoutingDecision(
        chosen_model=ModelName.GPT_4O,
        strategy_used=RoutingStrategy.ALWAYS_STRONGEST,
        reasoning="always-strongest baseline: no routing logic applied",
        difficulty_score=extract_difficulty(ctx),
    )
