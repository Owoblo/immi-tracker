import { useState, useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { fetchProcessingTimes, exportData } from '../api'

function ProcessingTimesMonitor({ filters }) {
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
      const result = await fetchProcessingTimes({
        from: filters.fromDate + '-01',
        to: filters.toDate + '-28'
      })

      // Group by program and date
      const grouped = {}
      result.forEach(item => {
        const date = item.source_date.substring(0, 7) // YYYY-MM
        if (!grouped[date]) {
          grouped[date] = { date }
        }
        grouped[date][item.program] = item.median_processing_days
      })

      const chartData = Object.values(grouped).sort((a, b) => a.date.localeCompare(b.date))
      setData(chartData)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = () => {
    exportData('processing-times', {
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
          <div className="module-title">Processing Times Monitor</div>
          <div className="module-subtitle">Median processing days by program over time</div>
        </div>
        <button className="export-button" onClick={handleExport}>
          Export CSV
        </button>
      </div>

      <div className="chart-container">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis label={{ value: 'Days', angle: -90, position: 'insideLeft' }} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="work_permit" stroke="#8884d8" name="Work Permits" />
            <Line type="monotone" dataKey="express_entry" stroke="#82ca9d" name="Express Entry" />
            <Line type="monotone" dataKey="pnp" stroke="#ffc658" name="PNP" />
            <Line type="monotone" dataKey="study_permit" stroke="#ff7c7c" name="Study Permits" />
            <Line type="monotone" dataKey="family_sponsorship" stroke="#a28fd0" name="Family" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="commentary">
        <h4>Key Insights</h4>
        <ul>
          <li>Hover over the chart to see exact processing times for each program</li>
          <li>Service standards: Work Permits (60 days), Express Entry (180 days), PNP (120 days)</li>
          <li>Sharp increases indicate processing bottlenecks affecting labour supply</li>
        </ul>
      </div>
    </div>
  )
}

export default ProcessingTimesMonitor
