"""
OWNER: Agraj
Basic request logging.

Phase 1: logs to a local JSONL file (append-only, zero setup).
Phase 2: swap append_to_jsonl() for a real PostgreSQL insert once the DB
schema (see app/db/) is finalized by the team. Public methods
(log_cache_hit, log_full_request) should NOT need to change when that
swap happens — only their internals.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from app.schemas import RequestContext, CacheResult, RoutingDecision, CostBreakdown

LOG_PATH = Path(os.environ.get("TOKENCAPITAL_LOG_PATH", "data/requests.jsonl"))


class RequestLogger:
    def __init__(self, log_path: Path = LOG_PATH):
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def _append(self, record: dict) -> None:
        record["logged_at"] = datetime.utcnow().isoformat()
        with open(self.log_path, "a") as f:
            f.write(json.dumps(record) + "\n")

    def log_cache_hit(self, ctx: RequestContext, cache_result: CacheResult) -> None:
        self._append({
            "request_id": ctx.request_id,
            "event": "cache_hit",
            "prompt": ctx.prompt,
            "avoided_cost_usd": cache_result.avoided_cost_usd,
        })

    def log_full_request(
        self,
        ctx: RequestContext,
        decision: "RoutingDecision",
        llm_result,
        cost_breakdown: "CostBreakdown | None",
    ) -> None:
        self._append({
            "request_id": ctx.request_id,
            "event": "full_request",
            "prompt": ctx.prompt,
            "task_category": ctx.task_category,
            "strategy_used": decision.strategy_used.value,
            "model_used": decision.chosen_model.value,
            "routing_reasoning": decision.reasoning,
            "input_tokens": llm_result.usage.input_tokens,
            "output_tokens": llm_result.usage.output_tokens,
            "latency_ms": llm_result.usage.latency_ms,
            "estimated_cost_usd": cost_breakdown.estimated_cost_usd if cost_breakdown else None,
            "pricing_version": cost_breakdown.pricing_version if cost_breakdown else None,
        })
