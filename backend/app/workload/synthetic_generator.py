"""
OWNER: Mazhar
Synthetic workload generator.

This is what lets the WHOLE TEAM develop and test the pipeline end-to-end
before GSM8K is wired in, and before any real routing/caching logic exists.
It's also what Phase 1's "simulation environment running end-to-end" item
refers to in the synopsis methodology.

Generates fake-but-plausible requests with controllable:
  - difficulty distribution (easy vs hard mix)
  - repetition rate (how often the SAME prompt repeats — this is what
    gives the caching layer something to actually do; a 0% repeat rate
    means cache hit rate will always be 0, which is a legitimate test
    case but not representative of a realistic workload)
  - volume (how many requests to generate)
"""

from __future__ import annotations

import random
import uuid
from dataclasses import dataclass

from app.schemas import RequestContext, RoutingStrategy

# A small pool of template prompts at varying difficulty, used to generate
# synthetic traffic before GSM8K is wired in. These are NOT meant to be
# realistic math problems — just enough structure to exercise difficulty
# scoring and caching logic in the pipeline.
_EASY_TEMPLATES = [
    "What is {a} + {b}?",
    "What is {a} times {b}?",
]
_HARD_TEMPLATES = [
    "A store had {a} apples. They sold {b} apples, then received a new shipment "
    "of {c} apples. After that, {d} apples were found to be spoiled and removed. "
    "How many apples remain?",
    "Tom has {a} marbles. He gives {b} to his friend, then buys {c} more. "
    "His friend then gives him back half of what Tom originally gave. "
    "How many marbles does Tom have in total now?",
]


@dataclass
class WorkloadConfig:
    num_requests: int = 100
    easy_fraction: float = 0.5          # fraction of requests that are "easy"
    repetition_rate: float = 0.2        # fraction of requests that reuse an earlier prompt
    strategy: RoutingStrategy = RoutingStrategy.STATIC_RULES
    seed: int | None = 42               # fixed seed by default for reproducibility


def _fill_template(template: str) -> str:
    return template.format(
        a=random.randint(2, 50),
        b=random.randint(1, 30),
        c=random.randint(1, 20),
        d=random.randint(1, 10),
    )


def generate_workload(config: WorkloadConfig = WorkloadConfig()) -> list[RequestContext]:
    """
    Generate a list of synthetic RequestContext objects.

    Reproducibility note: pass the SAME seed across different strategy
    runs (A/B/C comparisons) so all three strategies see an IDENTICAL
    request sequence — this is required for a fair comparison per the
    synopsis' "Fairness & Reproducibility" section.
    """
    rng = random.Random(config.seed)
    requests: list[RequestContext] = []
    previously_generated_prompts: list[str] = []

    for i in range(config.num_requests):
        # Decide: reuse an earlier prompt (cache-testable) or generate new?
        if previously_generated_prompts and rng.random() < config.repetition_rate:
            prompt = rng.choice(previously_generated_prompts)
        else:
            is_easy = rng.random() < config.easy_fraction
            template_pool = _EASY_TEMPLATES if is_easy else _HARD_TEMPLATES
            template = rng.choice(template_pool)
            prompt = _fill_template(template)
            previously_generated_prompts.append(prompt)

        requests.append(RequestContext(
            request_id=str(uuid.uuid4()),
            prompt=prompt,
            strategy=config.strategy,
        ))

    return requests


def generate_workload_with_fixed_sequence(seed: int, num_requests: int, strategy: RoutingStrategy) -> list[RequestContext]:
    """
    Convenience wrapper for the experiment harness: generates the exact
    same request SEQUENCE (same prompts, same order) regardless of
    strategy, only changing which strategy label is attached. This is
    what makes the A/B/C comparison fair — see experiments/harness.py.
    """
    config = WorkloadConfig(num_requests=num_requests, seed=seed, strategy=strategy)
    return generate_workload(config)
