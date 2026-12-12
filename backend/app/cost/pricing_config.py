"""
OWNER: Anshika
Versioned pricing configuration.

CRITICAL RULE: never edit prices in place. Provider prices change over time,
and every cost estimate in our experiments must be traceable to which
pricing version was active when it was calculated (see synopsis Section 5:
"store the pricing version and date alongside every estimate").

To update pricing: add a NEW version block, don't mutate PRICING_V1.
Bump CURRENT_PRICING_VERSION to point at the new one.

Prices are illustrative placeholders based on public pricing pages at
time of writing — verify against actual provider pricing pages before
citing these numbers in the final report.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.schemas import ModelName


@dataclass(frozen=True)
class ModelPricing:
    input_price_per_million: float   # USD per 1,000,000 input tokens
    output_price_per_million: float  # USD per 1,000,000 output tokens


# ---------------------------------------------------------------------
# PRICING VERSION 1 — effective from project start.
# Source: placeholder values, replace with verified provider pricing
# before running final experiments. Document the source + date here
# once confirmed.
# ---------------------------------------------------------------------
PRICING_V1: dict[ModelName, ModelPricing] = {
    ModelName.GPT_4O_MINI:    ModelPricing(input_price_per_million=0.15,  output_price_per_million=0.60),
    ModelName.GPT_4O:         ModelPricing(input_price_per_million=2.50,  output_price_per_million=10.00),
    ModelName.GEMINI_FLASH:   ModelPricing(input_price_per_million=0.075, output_price_per_million=0.30),
    ModelName.GEMINI_PRO:     ModelPricing(input_price_per_million=1.25,  output_price_per_million=5.00),
    ModelName.CLAUDE_HAIKU:   ModelPricing(input_price_per_million=0.80,  output_price_per_million=4.00),
    ModelName.CLAUDE_SONNET:  ModelPricing(input_price_per_million=3.00,  output_price_per_million=15.00),
}

PRICING_VERSIONS: dict[str, dict[ModelName, ModelPricing]] = {
    "v1_2026-12": PRICING_V1,
}

CURRENT_PRICING_VERSION = "v1_2026-12"


def get_pricing(version: str = CURRENT_PRICING_VERSION) -> dict[ModelName, ModelPricing]:
    if version not in PRICING_VERSIONS:
        raise ValueError(f"Unknown pricing version: {version}. Known versions: {list(PRICING_VERSIONS)}")
    return PRICING_VERSIONS[version]
