"""
OWNER: Anshika
Cost estimation.

Formula (from synopsis Section 7):
    C(request) = (T_input x P_input) / 10^6 + (T_output x P_output) / 10^6

This file ONLY calculates ESTIMATED cost from token counts and a pricing
table. It does NOT know about actual billed cost (that would come from a
real provider invoice, which we are not using per the zero-spend decision)
and does NOT know about internal budget limits (that's the forecasting
module's job). Keep these three concepts separate — see synopsis Section 7,
"Four cost concepts, kept strictly separate."
"""

from __future__ import annotations

from app.schemas import CostBreakdown, ModelName
from app.cost.pricing_config import get_pricing, CURRENT_PRICING_VERSION


def estimate_cost(
    model: ModelName,
    input_tokens: int,
    output_tokens: int,
    pricing_version: str = CURRENT_PRICING_VERSION,
) -> CostBreakdown:
    """
    Calculate estimated API cost for a single request.

    Raises:
        ValueError if the model has no pricing entry in the given version.
    """
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts cannot be negative")

    pricing_table = get_pricing(pricing_version)
    if model not in pricing_table:
        raise ValueError(f"No pricing entry for model {model} in version {pricing_version}")

    model_pricing = pricing_table[model]

    input_cost = (input_tokens * model_pricing.input_price_per_million) / 1_000_000
    output_cost = (output_tokens * model_pricing.output_price_per_million) / 1_000_000
    total_cost = input_cost + output_cost

    return CostBreakdown(
        estimated_cost_usd=round(total_cost, 8),
        pricing_version=pricing_version,
        model_used=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
    )


def estimate_cost_for_multiple(
    requests: list[tuple[ModelName, int, int]],
    pricing_version: str = CURRENT_PRICING_VERSION,
) -> list[CostBreakdown]:
    """Convenience batch helper — used by the experiment harness (Mazhar's module)."""
    return [
        estimate_cost(model, in_tok, out_tok, pricing_version)
        for model, in_tok, out_tok in requests
    ]
