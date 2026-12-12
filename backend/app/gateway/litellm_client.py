"""
OWNER: Agraj
Thin wrapper around LiteLLM so the rest of the codebase never imports
litellm directly. This gives us one place to:
  - switch to simulation mode (no real API calls, zero cost)
  - add retry/fallback logic later
  - swap providers without touching gateway/main.py

SIMULATION MODE IS THE DEFAULT. Real API calls require explicitly setting
TOKENCAPITAL_LIVE_MODE=1 as an environment variable — this is a deliberate
safety rail so nobody accidentally burns API credits while testing.
"""

from __future__ import annotations

import os
import random
import time
from dataclasses import dataclass

from app.schemas import ModelName, UsageStats


@dataclass
class LLMResult:
    text: str
    usage: UsageStats


class LiteLLMClient:
    def __init__(self):
        self.live_mode = os.environ.get("TOKENCAPITAL_LIVE_MODE") == "1"
        if self.live_mode:
            import litellm  # only imported when actually needed
            self._litellm = litellm
        else:
            self._litellm = None

    def call(self, prompt: str, model: ModelName) -> LLMResult:
        if self.live_mode:
            return self._call_live(prompt, model)
        return self._call_simulated(prompt, model)

    # ------------------------------------------------------------------
    # LIVE MODE — real provider call via LiteLLM. Only runs if explicitly
    # enabled. Keep this function small; all retry/error handling can be
    # layered in later without touching the simulated path.
    # ------------------------------------------------------------------
    def _call_live(self, prompt: str, model: ModelName) -> LLMResult:
        start = time.time()
        response = self._litellm.completion(
            model=model.value,
            messages=[{"role": "user", "content": prompt}],
        )
        latency_ms = (time.time() - start) * 1000

        text = response.choices[0].message.content
        usage = UsageStats(
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens,
            latency_ms=latency_ms,
        )
        return LLMResult(text=text, usage=usage)

    # ------------------------------------------------------------------
    # SIMULATION MODE — default. Generates a plausible fake response and
    # token counts so the rest of the pipeline (cost, cache, evaluation)
    # can be developed and tested end-to-end with zero API spend.
    #
    # Token counts are approximated from prompt length — good enough for
    # pipeline testing, NOT meant to be realistic for actual benchmarking.
    # Swap this out once GSM8K loader (Mazhar) + evaluation pipeline exist,
    # since those can run grading against simulated "model" outputs too.
    # ------------------------------------------------------------------
    def _call_simulated(self, prompt: str, model: ModelName) -> LLMResult:
        time.sleep(0.01)  # tiny fake latency so latency_ms isn't exactly 0

        input_tokens = max(1, len(prompt.split()) * 1.3)  # rough approximation
        output_tokens = random.randint(20, 120)

        fake_text = f"[SIMULATED RESPONSE from {model.value}] Answer placeholder."

        usage = UsageStats(
            input_tokens=int(input_tokens),
            output_tokens=output_tokens,
            latency_ms=random.uniform(150, 900),
        )
        return LLMResult(text=fake_text, usage=usage)
