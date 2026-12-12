// OWNER: Archita
import { useEffect, useState } from 'react'
import { fetchDashboardStats } from './api/client'
import StatCard from './components/StatCard'
import CostOverTimeChart from './components/CostOverTimeChart'
import RoutingDistributionChart from './components/RoutingDistributionChart'

export default function App() {
  const [stats, setStats] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchDashboardStats()
      .then(setStats)
      .catch((err) => setError(err.message))
  }, [])

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>TokenCapital Dashboard</h1>
        <div className="subtitle">Cost, routing, and cache performance — currently showing mock data (Phase 1)</div>
      </header>

      {error && <div className="error-note">Failed to load stats: {error}</div>}
      {!stats && !error && <div className="loading-note">Loading...</div>}

      {stats && (
        <>
          <div className="stat-grid">
            <StatCard label="Total Requests" value={stats.total_requests.toLocaleString()} />
            <StatCard label="Cache Hit Rate" value={`${(stats.cache_hit_rate * 100).toFixed(1)}%`} />
            <StatCard label="Estimated Cost" value={`$${stats.total_estimated_cost_usd.toFixed(2)}`} />
            <StatCard label="Avoided Cost (Cache)" value={`$${stats.total_avoided_cost_usd.toFixed(2)}`} />
          </div>

          <CostOverTimeChart data={stats.cost_over_time} />
          <RoutingDistributionChart data={stats.routing_distribution} />
        </>
      )}
    </div>
  )
}
