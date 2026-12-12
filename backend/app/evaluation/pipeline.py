"""
PHASE 3 STUB — not yet implemented. Per synopsis role assignment, this
connects to GSM8K (Mazhar's workload module) and produces EvaluationResult
objects (see app/schemas.py).

Planned interface:

    def evaluate_response(predicted_text: str, problem: GSM8KProblem) -> EvaluationResult:
        '''
        Wraps app.workload.gsm8k_loader.check_answer_correct() with
        additional structure (quality_score, etc.) for logging/analysis.
        '''

Note: app.workload.gsm8k_loader.check_answer_correct() already exists
(Phase 1/2, Mazhar) as a simple exact-match checker — this module should
build on top of that, not duplicate it.
"""

# TODO (Phase 3): implement full evaluation pipeline wiring routing +
# caching decisions to GSM8K-based correctness checking.
