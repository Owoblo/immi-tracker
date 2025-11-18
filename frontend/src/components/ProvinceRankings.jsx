import { useState, useEffect } from 'react'
import { fetchProvinceRankings, exportData } from '../api'

function ProvinceRankings({ filters }) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadData()
  }, [filters.month])

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await fetchProvinceRankings({
        month: filters.month,
        limit: 13
      })
      setData(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = () => {
    exportData('province-summary', { month: filters.month })
  }

  const getBadgeLabel = (badge) => {
    const labels = {
      'acute_shortage': 'Acute Shortage',
      'vacancy_surge': 'Vacancy Surge',
      'high_backlog': 'High Backlog'
    }
    return labels[badge] || badge
  }

  const getBadgeClass = (badge) => {
    const classes = {
      'acute_shortage': 'badge-acute',
      'vacancy_surge': 'badge-surge',
      'high_backlog': 'badge-backlog'
    }
    return classes[badge] || ''
  }

  if (loading) return <div className="module"><div className="loading">Loading...</div></div>
  if (error) return <div className="module"><div className="error">Error: {error}</div></div>

  return (
    <div className="module">
      <div className="module-header">
        <div>
          <div className="module-title">Provincial Demand Rankings</div>
          <div className="module-subtitle">Ranked by labour demand intensity (month: {filters.month})</div>
        </div>
        <button className="export-button" onClick={handleExport}>
          Export CSV
        </button>
      </div>

      <ul className="ranking-list">
        {data.map(province => (
          <li key={province.province} className="ranking-item">
            <div className="ranking-number">#{province.rank}</div>
            <div className="ranking-info">
              <div className="ranking-province">{province.province_name}</div>
              <div className="ranking-stats">
                {province.total_vacancies.toLocaleString()} vacancies •{' '}
                {province.total_newcomers.toLocaleString()} newcomers •{' '}
                {province.avg_shortage_ratio.toFixed(1)}x shortage ratio
                {province.vacancy_growth_rate && (
                  <> • {province.vacancy_growth_rate > 0 ? '+' : ''}{province.vacancy_growth_rate.toFixed(1)}% growth</>
                )}
              </div>
            </div>
            <div className="badges">
              {province.badges && province.badges.map(badge => (
                <span key={badge} className={`badge ${getBadgeClass(badge)}`}>
                  {getBadgeLabel(badge)}
                </span>
              ))}
            </div>
          </li>
        ))}
      </ul>

      <div className="commentary">
        <h4>Ranking Methodology</h4>
        <ul>
          <li>Need Score = Vacancy Rate (50%) + Shortage Ratio (30%) + Growth Rate (20%)</li>
          <li>Higher scores indicate greater labour demand relative to immigration supply</li>
          <li>Badges highlight provinces with acute conditions requiring policy attention</li>
        </ul>
      </div>
    </div>
  )
}

export default ProvinceRankings
