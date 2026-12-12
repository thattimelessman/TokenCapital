"""
PHASE 3 STUB — not yet implemented. Owner TBD (synopsis assigns this to
the same person doing forecasting + dashboard, per role table).

Planned interface (do not change the signature without updating gateway/main.py
which will call this once Phase 3 begins):

    def check_budget_risk(recent_costs: list[float], budget_limit_usd: float) -> BudgetAlert:
        '''
        Returns whether recent spend trend suggests the budget will be
        breached soon, using a simple moving average — NOT a complex
        time-series model (see synopsis Section 9: keep forecasting simple).
        '''

For Phase 1/2, the gateway does not call this module at all — budget
checking is simply skipped. This file exists so the directory structure
and import paths are ready when Phase 3 starts.
"""

# TODO (Phase 3): implement moving-average based budget forecasting.
