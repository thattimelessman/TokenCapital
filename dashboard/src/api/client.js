// OWNER: Archita
// Thin API client. Everything the dashboard needs from the backend goes
// through functions here — components should never call fetch() directly.
// This means when the real /v1/stats endpoint exists (Phase 2, someone
// on the backend needs to add it), only this file needs to change.

const BASE_URL = '/api'

/**
 * Phase 1 status: this endpoint does NOT exist yet on the backend.
 * Returns mock data so the dashboard can be built and demoed independently
 * of backend progress. Swap MOCK_MODE to false once Agraj/whoever adds
 * a real GET /v1/stats endpoint that returns this same shape.
 */
const MOCK_MODE = true

const MOCK_STATS = {
  total_requests: 1240,
  cache_hit_rate: 0.34,
  total_estimated_cost_usd: 4.82,
  total_avoided_cost_usd: 2.11,
  cost_over_time: [
    { date: '12-01', cost: 0.42 },
    { date: '12-02', cost: 0.55 },
    { date: '12-03', cost: 0.38 },
    { date: '12-04', cost: 0.61 },
    { date: '12-05', cost: 0.49 },
  ],
  routing_distribution: [
    { model: 'gemini-1.5-flash', count: 520 },
    { model: 'gpt-4o-mini', count: 410 },
    { model: 'gpt-4o', count: 310 },
  ],
}

export async function fetchDashboardStats() {
  if (MOCK_MODE) {
    // simulate network latency so loading states can be tested
    await new Promise((resolve) => setTimeout(resolve, 300))
    return MOCK_STATS
  }

  const res = await fetch(`${BASE_URL}/v1/stats`)
  if (!res.ok) {
    throw new Error(`Failed to fetch dashboard stats: ${res.status}`)
  }
  return res.json()
}
