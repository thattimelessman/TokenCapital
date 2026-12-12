"""
OWNER: Agraj
Gateway core — FastAPI entrypoint, request lifecycle orchestration.

Flow (matches the architecture diagram):
  request -> cache check -> [HIT: return cached] / [MISS: forecasting -> routing -> LLM call]
  -> evaluation -> persist -> response

This file wires together modules owned by other teammates (cost, routing,
cache) via their public interfaces. Don't reach into their internals —
import only what's exposed in their __init__.py or top-level functions.
"""

from __future__ import annotations

import logging
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.schemas import RequestContext, RoutingStrategy
from app.cache.exact_match import ExactMatchCache
from app.gateway.litellm_client import LiteLLMClient
from app.gateway.logger import RequestLogger

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("tokencapital.gateway")

app = FastAPI(title="TokenCapital Gateway", version="0.1.0")

# Singletons for this process. In production you'd manage lifecycle via
# FastAPI's dependency injection / lifespan events — kept simple for Phase 1.
cache = ExactMatchCache()
llm_client = LiteLLMClient()
request_logger = RequestLogger()


class ChatRequest(BaseModel):
    prompt: str
    task_category: str | None = None
    strategy: RoutingStrategy = RoutingStrategy.STATIC_RULES


class ChatResponse(BaseModel):
    request_id: str
    response_text: str
    cache_hit: bool
    model_used: str | None = None
    estimated_cost_usd: float | None = None
    avoided_cost_usd: float | None = None
    latency_ms: float | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/v1/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """
    Main entrypoint. This is intentionally synchronous/simple for Phase 1 —
    async + batching can come later once the sequential logic is proven correct.
    """
    request_id = str(uuid.uuid4())
    ctx = RequestContext(
        request_id=request_id,
        prompt=req.prompt,
        task_category=req.task_category,
        strategy=req.strategy,
    )

    # 1. CACHE CHECK — always first. A hit skips routing and the LLM call entirely.
    cache_result = cache.lookup(ctx.prompt)
    if cache_result.hit:
        logger.info(f"[{request_id}] cache HIT — avoided ${cache_result.avoided_cost_usd:.5f}")
        request_logger.log_cache_hit(ctx, cache_result)
        return ChatResponse(
            request_id=request_id,
            response_text=cache_result.cached_response,
            cache_hit=True,
            avoided_cost_usd=cache_result.avoided_cost_usd,
        )

    # 2. CACHE MISS — this is where Ananya's routing module decides the model.
    #    NOTE: routing.decide_route() is imported lazily here to avoid a hard
    #    circular dependency while that module is still being built. Once
    #    Ananya's routing/decide.py exists, uncomment the real import below.
    try:
        from app.routing.decide import decide_route
        decision = decide_route(ctx)
    except ImportError:
        # Stub fallback so Agraj can keep developing before routing is ready.
        from app.schemas import RoutingDecision, ModelName
        decision = RoutingDecision(
            chosen_model=ModelName.GPT_4O_MINI,
            strategy_used=ctx.strategy,
            reasoning="STUB: routing module not yet wired in",
        )
        logger.warning(f"[{request_id}] routing module not found, using stub decision")

    # 3. CALL THE MODEL via LiteLLM
    llm_result = llm_client.call(ctx.prompt, model=decision.chosen_model)

    # 4. COST ESTIMATION — Anshika's module. Same lazy-import pattern.
    try:
        from app.cost.estimator import estimate_cost
        cost_breakdown = estimate_cost(
            model=decision.chosen_model,
            input_tokens=llm_result.usage.input_tokens,
            output_tokens=llm_result.usage.output_tokens,
        )
    except ImportError:
        cost_breakdown = None
        logger.warning(f"[{request_id}] cost estimator not found, skipping cost calc")

    # 5. Populate cache for future hits
    cache.store(ctx.prompt, llm_result.text, estimated_cost=cost_breakdown.estimated_cost_usd if cost_breakdown else 0.0)

    # 6. Log full record (evaluation pipeline hooks in later, Phase 2-3)
    request_logger.log_full_request(ctx, decision, llm_result, cost_breakdown)

    return ChatResponse(
        request_id=request_id,
        response_text=llm_result.text,
        cache_hit=False,
        model_used=decision.chosen_model.value,
        estimated_cost_usd=cost_breakdown.estimated_cost_usd if cost_breakdown else None,
        latency_ms=llm_result.usage.latency_ms,
    )
