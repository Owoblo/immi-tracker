import { useState, useEffect } from 'react'
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { fetchBacklog, exportData } from '../api'

function BacklogTrendlines({ filters }) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadData()
  }, [filters.fromDate, filters.toDate])

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await fetchBacklog({
        from: filters.fromDate,
        to: filters.toDate
      })

      // Group by month
      const grouped = {}
      result.forEach(item => {
        if (!grouped[item.year_month]) {
          grouped[item.year_month] = { month: item.year_month }
        }
        grouped[item.year_month][item.program] = item.applications_in_inventory
      })

      const chartData = Object.values(grouped).sort((a, b) => a.month.localeCompare(b.month))
      setData(chartData)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = () => {
    exportData('backlog', {
      from: filters.fromDate,
      to: filters.toDate
    })
  }

  if (loading) return <div className="module"><div className="loading">Loading...</div></div>
  if (error) return <div className="module"><div className="error">Error: {error}</div></div>

  return (
    <div className="module">
      <div className="module-header">
        <div>
          <div className="module-title">Application Backlog Trendlines</div>
          <div className="module-subtitle">Monthly inventory by program</div>
        </div>
        <button className="export-button" onClick={handleExport}>
          Export CSV
        </button>
      </div>

      <div className="chart-container">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis label={{ value: 'Applications', angle: -90, position: 'insideLeft' }} />
            <Tooltip />
            <Legend />
            <Area type="monotone" dataKey="work_permit" stackId="1" stroke="#8884d8" fill="#8884d8" name="Work Permits" />
            <Area type="monotone" dataKey="express_entry" stackId="1" stroke="#82ca9d" fill="#82ca9d" name="Express Entry" />
            <Area type="monotone" dataKey="pnp" stackId="1" stroke="#ffc658" fill="#ffc658" name="PNP" />
            <Area type="monotone" dataKey="study_permit" stackId="1" stroke="#ff7c7c" fill="#ff7c7c" name="Study Permits" />
            <Area type="monotone" dataKey="family_sponsorship" stackId="1" stroke="#a28fd0" fill="#a28fd0" name="Family" />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="commentary">
        <h4>Key Insights</h4>
        <ul>
          <li>Growing backlog indicates longer wait times for newcomers to fill labour gaps</li>
          <li>Stacked areas show total system inventory across all programs</li>
          <li>Work permit backlog directly affects employer ability to hire foreign workers</li>
        </ul>
      </div>
    </div>
  )
}

export default BacklogTrendlines
