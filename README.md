# TokenCapital

Closed-loop, quality-aware adaptive routing and caching for multi-model LLM
cost control. Final-year B.Tech major project — see `/docs` for the full
synopsis.

**Status: Phase 1-2 scaffolding complete and verified working end-to-end.**
Every module below runs, imports correctly, and has been smoke-tested.

---

## Who owns what

| Person | Module(s) | Path |
|---|---|---|
| **Agraj** | Gateway, LiteLLM client, exact-match cache, logging | `backend/app/gateway/`, `backend/app/cache/` |
| **Anshika** | Cost estimator, pricing config, unit tests | `backend/app/cost/`, `backend/tests/test_cost_estimator.py` |
| **Ananya** | Static routing rules, difficulty features | `backend/app/routing/` |
| **Mazhar** | Synthetic workload generator, GSM8K loader, experiment harness | `backend/app/workload/`, `experiments/` |
| **Archita** | Dashboard (React + Vite + Recharts) | `dashboard/` |
| **6th (nominal)** | Documentation, testing support | wherever needed |

Phase 3+ stubs (forecasting, evaluation pipeline, adaptive bandit routing)
are left as clearly marked TODOs — see "What's NOT built yet" below.

---

## Quick start

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.gateway.main:app --reload --port 8000
```

Test it:
```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2 + 2?", "strategy": "static_rules"}'
```

Run the same request twice — the second call should return `"cache_hit": true`
with zero new cost.

### Tests

```bash
cd backend
pytest -v
```

### Experiment harness (runs the full pipeline, no server needed)

```bash
python -m experiments.harness
```

This generates a synthetic workload, runs it through both currently-available
strategies (always-strongest, static-rules), and prints a cost/cache-hit
summary. Use this to sanity-check changes to routing or cost logic without
spinning up the server.

### Dashboard

```bash
cd dashboard
npm install
npm run dev
```

Currently shows **mock data** (see `src/api/client.js`, `MOCK_MODE = true`).
Swap to `false` once a real `GET /v1/stats` endpoint exists on the backend.

---

## How the pieces fit together

```
Demo Client / Workload Generator (Mazhar)
        |
        v
Gateway (Agraj) --- Cache Check (Agraj) --> HIT: return cached, log avoided cost
        |
    MISS
        v
Routing Decision (Ananya: static rules / always-strongest)
        |
        v
LiteLLM Client (Agraj) --- simulation mode by default, zero cost
        |
        v
Cost Estimator (Anshika) --- pricing config, versioned
        |
        v
Cache Store (Agraj) + Logging (Agraj)
        |
        v
Dashboard (Archita) --- reads from stats endpoint (not yet built)
```

**Everyone's code talks to everyone else's through `app/schemas.py`.** If you
need to change a field there, post in the group chat first — changing a
shared schema after others have built against it breaks their code.

---

## Simulation mode (default, zero cost)

`LiteLLMClient` runs in simulation mode by default — no real API calls, no
spend, fake-but-plausible token counts and responses. This is intentional
and matches the project's zero-spend-by-default decision (see synopsis
Section 3, Economic Feasibility).

To enable real API calls later (optional, small validation batch only):
```bash
export TOKENCAPITAL_LIVE_MODE=1
```
Do NOT do this casually — it will make real, billed API calls via LiteLLM.

---

## What's working right now (Phase 1-2)

- ✅ FastAPI gateway with `/health` and `/v1/chat` endpoints
- ✅ Exact-match caching (in-memory for now, Redis swap planned for Phase 2 completion)
- ✅ Cost estimation with versioned pricing, 13 passing unit tests
- ✅ Static rule-based routing with difficulty-based model selection
- ✅ "Always strongest" baseline routing strategy
- ✅ Synthetic workload generator with controllable difficulty mix and repetition rate
- ✅ GSM8K loader (dataset download script included, not yet wired into evaluation)
- ✅ Experiment harness comparing strategies A and B end-to-end
- ✅ Dashboard skeleton with mock data, cost-over-time and routing-distribution charts
- ✅ Request logging to local JSONL (PostgreSQL swap planned)

## What's NOT built yet (Phase 3+, clearly stubbed)

- ❌ Adaptive contextual-bandit routing (`app/routing/decide.py` has a stub
  that falls back to static rules with a warning — see TODO there)
- ❌ Spend forecasting / budget alerts (`app/forecasting/budget_forecast.py`
  is an empty stub)
- ❌ Full evaluation pipeline connecting GSM8K correctness checking to
  routing/caching decisions (`app/evaluation/pipeline.py` is a stub —
  note `app.workload.gsm8k_loader.check_answer_correct()` already has a
  basic exact-match checker you can build on top of)
- ❌ PostgreSQL persistence (currently logs to local JSONL file)
- ❌ Redis cache backend (currently in-memory dict — same interface, swap later)
- ❌ Real `/v1/stats` endpoint for the dashboard (currently mocked)
- ❌ Semantic caching (intentionally out of scope per synopsis — stretch goal only)

---

## Before you start Phase 3

1. **Download GSM8K once:** `python -m app.workload.download_gsm8k`
2. **Agree on the `/v1/stats` response shape** between Agraj and Archita
   before building the real endpoint — match the mock shape in
   `dashboard/src/api/client.js` if possible, to minimize rework.
3. **Pin your pricing numbers** — `app/cost/pricing_config.py` has
   placeholder prices. Verify against actual provider pricing pages
   before running real experiments, and document the source + date.
