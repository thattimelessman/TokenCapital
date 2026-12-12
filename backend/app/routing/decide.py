"""
OWNER: Ananya
Single entrypoint the gateway calls: decide_route(ctx).

This dispatches to the correct strategy based on ctx.strategy. The
adaptive bandit branch is a Phase 3 stub for now — Ananya or whoever
picks up Phase 3 routing fills this in later. Keeping the dispatcher
here means Agraj's gateway code never needs to change when Phase 3
routing is added.
"""

from __future__ import annotations

from app.schemas import RequestContext, RoutingDecision, RoutingStrategy
from app.routing.static_rules import route_static, route_always_strongest


def decide_route(ctx: RequestContext) -> RoutingDecision:
    if ctx.strategy == RoutingStrategy.STATIC_RULES:
        return route_static(ctx)
    elif ctx.strategy == RoutingStrategy.ALWAYS_STRONGEST:
        return route_always_strongest(ctx)
    elif ctx.strategy == RoutingStrategy.ADAPTIVE_BANDIT:
        # PHASE 3 STUB — contextual bandit not yet implemented.
        # Falling back to static rules so the pipeline doesn't break,
        # but logs a warning so nobody mistakes this for a real experiment run.
        import logging
        logging.getLogger("tokencapital.routing").warning(
            "ADAPTIVE_BANDIT strategy requested but not yet implemented (Phase 3) — "
            "falling back to static rules. Do not use this for real experiments yet."
        )
        return route_static(ctx)
    else:
        raise ValueError(f"Unknown routing strategy: {ctx.strategy}")
