"""
OWNER: Anshika
Unit tests for the cost estimation module.

Run with: pytest backend/tests/test_cost_estimator.py -v

These tests exist to protect the correctness of our core cost formula —
if this breaks silently, every experiment result downstream is wrong.
Treat any failing test here as a stop-everything bug, not a minor issue.
"""

import pytest

from app.cost.estimator import estimate_cost, estimate_cost_for_multiple
from app.cost.pricing_config import get_pricing, PRICING_VERSIONS, CURRENT_PRICING_VERSION
from app.schemas import ModelName


class TestBasicCostCalculation:
    def test_zero_tokens_costs_zero(self):
        result = estimate_cost(ModelName.GPT_4O_MINI, input_tokens=0, output_tokens=0)
        assert result.estimated_cost_usd == 0.0

    def test_known_value_gpt4o_mini(self):
        # 1,000,000 input tokens at $0.15/M should cost exactly $0.15
        result = estimate_cost(ModelName.GPT_4O_MINI, input_tokens=1_000_000, output_tokens=0)
        assert result.estimated_cost_usd == pytest.approx(0.15, abs=1e-6)

    def test_known_value_output_tokens(self):
        # 1,000,000 output tokens at $0.60/M should cost exactly $0.60
        result = estimate_cost(ModelName.GPT_4O_MINI, input_tokens=0, output_tokens=1_000_000)
        assert result.estimated_cost_usd == pytest.approx(0.60, abs=1e-6)

    def test_combined_input_and_output(self):
        result = estimate_cost(ModelName.GPT_4O_MINI, input_tokens=500_000, output_tokens=500_000)
        expected = (500_000 * 0.15 / 1_000_000) + (500_000 * 0.60 / 1_000_000)
        assert result.estimated_cost_usd == pytest.approx(expected, abs=1e-6)

    def test_more_expensive_model_costs_more_for_same_tokens(self):
        cheap = estimate_cost(ModelName.GPT_4O_MINI, input_tokens=1000, output_tokens=1000)
        expensive = estimate_cost(ModelName.GPT_4O, input_tokens=1000, output_tokens=1000)
        assert expensive.estimated_cost_usd > cheap.estimated_cost_usd


class TestInputValidation:
    def test_negative_input_tokens_raises(self):
        with pytest.raises(ValueError):
            estimate_cost(ModelName.GPT_4O_MINI, input_tokens=-1, output_tokens=0)

    def test_negative_output_tokens_raises(self):
        with pytest.raises(ValueError):
            estimate_cost(ModelName.GPT_4O_MINI, input_tokens=0, output_tokens=-1)

    def test_unknown_pricing_version_raises(self):
        with pytest.raises(ValueError):
            estimate_cost(ModelName.GPT_4O_MINI, input_tokens=100, output_tokens=100, pricing_version="nonexistent_version")


class TestPricingVersioning:
    def test_every_model_has_pricing_in_current_version(self):
        """
        If someone adds a new ModelName to schemas.py but forgets to add
        pricing for it, this test should fail loudly rather than letting
        cost estimation silently break later.
        """
        pricing_table = get_pricing(CURRENT_PRICING_VERSION)
        for model in ModelName:
            assert model in pricing_table, f"{model} is missing from pricing version {CURRENT_PRICING_VERSION}"

    def test_pricing_version_is_recorded_on_result(self):
        result = estimate_cost(ModelName.GPT_4O_MINI, input_tokens=100, output_tokens=100)
        assert result.pricing_version == CURRENT_PRICING_VERSION

    def test_at_least_one_pricing_version_exists(self):
        assert len(PRICING_VERSIONS) >= 1


class TestBatchEstimation:
    def test_batch_matches_individual_calls(self):
        requests = [
            (ModelName.GPT_4O_MINI, 1000, 500),
            (ModelName.GEMINI_FLASH, 2000, 300),
        ]
        batch_results = estimate_cost_for_multiple(requests)
        individual_results = [estimate_cost(m, i, o) for m, i, o in requests]

        assert len(batch_results) == len(individual_results)
        for batch_r, individual_r in zip(batch_results, individual_results):
            assert batch_r.estimated_cost_usd == individual_r.estimated_cost_usd

    def test_empty_batch_returns_empty_list(self):
        assert estimate_cost_for_multiple([]) == []
