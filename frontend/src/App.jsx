import { useState, useEffect } from 'react'
import ProcessingTimesMonitor from './components/ProcessingTimesMonitor'
import BacklogTrendlines from './components/BacklogTrendlines'
import ShortageMatrix from './components/ShortageMatrix'
import ProvinceRankings from './components/ProvinceRankings'
import Filters from './components/Filters'
import { fetchSystemStatus } from './api'

function App() {
  const [lastUpdated, setLastUpdated] = useState(null)
  const [filters, setFilters] = useState({
    month: new Date().toISOString().slice(0, 7), // Current month YYYY-MM
    fromDate: '2024-01',
    toDate: new Date().toISOString().slice(0, 7),
    province: 'ON',
    provinces: ['ON', 'BC', 'AB'],
    program: 'work_permit'
  })

  useEffect(() => {
    // Fetch system status to get last updated time
    fetchSystemStatus().then(data => {
      if (data.last_updated) {
        setLastUpdated(new Date(data.last_updated))
      }
    }).catch(err => {
      console.error('Error fetching system status:', err)
    })
  }, [])

  const handleFilterChange = (newFilters) => {
    setFilters(prev => ({ ...prev, ...newFilters }))
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <div>
            <h1>🇨🇦 Immigration Tracker</h1>
            <div className="header-subtitle">
              Analyzing Canada's Labour Needs vs Immigration Flows
            </div>
          </div>
          {lastUpdated && (
            <div className="last-updated">
              Last Updated: {lastUpdated.toLocaleString()}
            </div>
          )}
        </div>
      </header>

      <div className="container">
        <Filters filters={filters} onChange={handleFilterChange} />

        <div className="modules-grid">
          <ProcessingTimesMonitor filters={filters} />
          <BacklogTrendlines filters={filters} />
          <ShortageMatrix filters={filters} />
          <ProvinceRankings filters={filters} />
        </div>

        <footer className="footer">
          <h3>Methodology & Data Sources</h3>
          <p>
            This dashboard aggregates public data from IRCC (Immigration, Refugees and Citizenship Canada),
            Statistics Canada Job Vacancy and Wage Survey (JVWS), and provincial immigration reports.
            Metrics are computed to identify misalignments between labour demand and immigration supply.
          </p>
          <p style={{ marginTop: '10px' }}>
            <strong>Key Metrics:</strong> Shortage Ratio = Vacancies / Newcomers;
            Processing Delay Index = Actual Time / Service Standard;
            Provincial Need Score = Weighted composite of vacancy rate, shortage ratio, and growth.
          </p>
          <div className="footer-links">
            <a href="https://github.com/buildcanada/immi-tracker" target="_blank" rel="noopener noreferrer">
              GitHub Repository
            </a>
            <a href="https://open.canada.ca" target="_blank" rel="noopener noreferrer">
              Data Sources
            </a>
            <a href="https://buildcanada.org" target="_blank" rel="noopener noreferrer">
              Build Canada
            </a>
          </div>
        </footer>
      </div>
    </div>
  )
}

export default App
