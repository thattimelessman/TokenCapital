"""
Shared data contracts for TokenCapital.

Every module (gateway, cache, cost, routing, evaluation) imports from here.
Agree on these shapes FIRST before building individual modules — changing
a field here after everyone has built against it causes cascading breakage.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ModelName(str, Enum):
    """Supported models. Add new ones here as the team integrates providers."""
    GPT_4O_MINI = "gpt-4o-mini"
    GPT_4O = "gpt-4o"
    GEMINI_FLASH = "gemini-1.5-flash"
    GEMINI_PRO = "gemini-1.5-pro"
    CLAUDE_HAIKU = "claude-3-5-haiku"
    CLAUDE_SONNET = "claude-3-5-sonnet"


class RoutingStrategy(str, Enum):
    ALWAYS_STRONGEST = "always_strongest"
    STATIC_RULES = "static_rules"
    ADAPTIVE_BANDIT = "adaptive_bandit"


class RequestContext(BaseModel):
    """
    What comes in from a client / workload generator.
    This is the ONE object that flows through gateway -> cache -> routing -> LLM.
    """
    request_id: str
    prompt: str
    task_category: Optional[str] = None       # e.g. "arithmetic", "multi_step_reasoning"
    difficulty_estimate: Optional[float] = None  # 0.0 (easy) to 1.0 (hard); set by routing module
    strategy: RoutingStrategy = RoutingStrategy.STATIC_RULES
    budget_remaining_usd: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UsageStats(BaseModel):
    input_tokens: int
    output_tokens: int
    latency_ms: float


class CostBreakdown(BaseModel):
    """Output of the cost estimator. See Anshika's cost module."""
    estimated_cost_usd: float
    pricing_version: str
    model_used: ModelName
    input_tokens: int
    output_tokens: int


class CacheResult(BaseModel):
    hit: bool
    cached_response: Optional[str] = None
    avoided_cost_usd: Optional[float] = None
    cache_key: Optional[str] = None


class RoutingDecision(BaseModel):
    """Output of the routing module. See Ananya's routing module."""
    chosen_model: ModelName
    strategy_used: RoutingStrategy
    reasoning: str          # human-readable justification, logged for analysis
    difficulty_score: Optional[float] = None


class EvaluationResult(BaseModel):
    """Output of the evaluation pipeline — was the response actually correct?"""
    request_id: str
    is_correct: bool
    expected_answer: Optional[str] = None
    actual_answer: Optional[str] = None
    quality_score: Optional[float] = None   # 0.0 - 1.0, for non-exact-match tasks later


class RequestRecord(BaseModel):
    """
    The full row that gets persisted to PostgreSQL for every request.
    This is what the experiment harness and dashboard both read from.
    """
    request_id: str
    prompt: str
    task_category: Optional[str]
    strategy_used: RoutingStrategy
    cache_hit: bool
    model_used: Optional[ModelName]
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    estimated_cost_usd: Optional[float]
    avoided_cost_usd: Optional[float]
    latency_ms: Optional[float]
    is_correct: Optional[bool]
    created_at: datetime
