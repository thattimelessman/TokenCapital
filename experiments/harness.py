"""
OWNER: Mazhar
Experiment harness skeleton.

This is the script that will eventually run the full A/B/C strategy
comparison described in the synopsis (Section 8: Experimental Design):
  A - Always strongest model
  B - Static rule-based routing
  C - Proposed adaptive router (Phase 3, not yet implemented)

PHASE 1/2 STATUS: this only wires up strategies A and B against the
synthetic workload generator, since the adaptive router (C) and the
GSM8K-based evaluation pipeline don't exist yet. Treat this as scaffolding
to prove the harness itself works end-to-end — real experimental
conclusions should NOT be drawn from Phase 1/2 runs.

Run with: python -m experiments.harness
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running this script directly without installing the package.
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from dataclasses import dataclass, field

from app.schemas import RoutingStrategy, RequestContext
from app.workload.synthetic_generator import generate_workload_with_fixed_sequence
from app.routing.decide import decide_route
from app.cache.exact_match import ExactMatchCache
from app.cost.estimator import estimate_cost
from app.gateway.litellm_client import LiteLLMClient


@dataclass
class StrategyRunResult:
    strategy: RoutingStrategy
    total_requests: int
    cache_hits: int
    total_estimated_cost_usd: float
    total_avoided_cost_usd: float
    per_request_log: list[dict] = field(default_factory=list)


def run_strategy(strategy: RoutingStrategy, num_requests: int, seed: int) -> StrategyRunResult:
    """
    Run one strategy against a fixed synthetic workload sequence.

    IMPORTANT: cache is created FRESH per strategy run (see cache.clear()
    pattern below) so that cache state from one strategy doesn't leak
    into another strategy's results — each strategy should be evaluated
    as if it were the only thing running against this traffic.
    """
    requests = generate_workload_with_fixed_sequence(seed=seed, num_requests=num_requests, strategy=strategy)

    cache = ExactMatchCache()
    llm_client = LiteLLMClient()  # defaults to simulation mode unless TOKENCAPITAL_LIVE_MODE=1

    cache_hits = 0
    total_cost = 0.0
    total_avoided = 0.0
    log: list[dict] = []

    for ctx in requests:
        cache_result = cache.lookup(ctx.prompt)

        if cache_result.hit:
            cache_hits += 1
            total_avoided += cache_result.avoided_cost_usd or 0.0
            log.append({"request_id": ctx.request_id, "cache_hit": True})
            continue

        decision = decide_route(ctx)
        llm_result = llm_client.call(ctx.prompt, model=decision.chosen_model)
        cost = estimate_cost(decision.chosen_model, llm_result.usage.input_tokens, llm_result.usage.output_tokens)

        cache.store(ctx.prompt, llm_result.text, estimated_cost=cost.estimated_cost_usd)
        total_cost += cost.estimated_cost_usd

        log.append({
            "request_id": ctx.request_id,
            "cache_hit": False,
            "model_used": decision.chosen_model.value,
            "cost_usd": cost.estimated_cost_usd,
        })

    return StrategyRunResult(
        strategy=strategy,
        total_requests=len(requests),
        cache_hits=cache_hits,
        total_estimated_cost_usd=round(total_cost, 6),
        total_avoided_cost_usd=round(total_avoided, 6),
        per_request_log=log,
    )


def run_comparison(num_requests: int = 200, seed: int = 42) -> dict[str, StrategyRunResult]:
    """
    Runs the currently-available strategies (A and B) side by side.
    C (adaptive bandit) will be added here once Phase 3 routing exists —
    just add RoutingStrategy.ADAPTIVE_BANDIT to the list below.
    """
    strategies_to_compare = [
        RoutingStrategy.ALWAYS_STRONGEST,
        RoutingStrategy.STATIC_RULES,
        # RoutingStrategy.ADAPTIVE_BANDIT,  # uncomment once Phase 3 is ready
    ]

    results = {}
    for strategy in strategies_to_compare:
        results[strategy.value] = run_strategy(strategy, num_requests=num_requests, seed=seed)

    return results


def print_summary(results: dict[str, StrategyRunResult]) -> None:
    print("\n=== TokenCapital Experiment Harness — Phase 1/2 Smoke Test ===\n")
    print(f"{'Strategy':<20} {'Requests':<10} {'Cache Hits':<12} {'Est. Cost ($)':<15} {'Avoided Cost ($)':<18}")
    print("-" * 80)
    for name, result in results.items():
        print(
            f"{name:<20} {result.total_requests:<10} {result.cache_hits:<12} "
            f"{result.total_estimated_cost_usd:<15.6f} {result.total_avoided_cost_usd:<18.6f}"
        )
    print()


if __name__ == "__main__":
    results = run_comparison(num_requests=200, seed=42)
    print_summary(results)
