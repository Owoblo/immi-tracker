import { useState, useEffect } from 'react'
import { fetchProvinces } from '../api'

function Filters({ filters, onChange }) {
  const [provinces, setProvinces] = useState([])

  useEffect(() => {
    fetchProvinces().then(setProvinces).catch(console.error)
  }, [])

  const handleChange = (field, value) => {
    onChange({ [field]: value })
  }

  return (
    <div className="filters">
      <div className="filter-group">
        <label>Month</label>
        <input
          type="month"
          value={filters.month}
          onChange={(e) => handleChange('month', e.target.value)}
        />
      </div>

      <div className="filter-group">
        <label>From Date</label>
        <input
          type="month"
          value={filters.fromDate}
          onChange={(e) => handleChange('fromDate', e.target.value)}
        />
      </div>

      <div className="filter-group">
        <label>To Date</label>
        <input
          type="month"
          value={filters.toDate}
          onChange={(e) => handleChange('toDate', e.target.value)}
        />
      </div>

      <div className="filter-group">
        <label>Province</label>
        <select
          value={filters.province}
          onChange={(e) => handleChange('province', e.target.value)}
        >
          {provinces.map(p => (
            <option key={p.province_code} value={p.province_code}>
              {p.province_name}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label>Program</label>
        <select
          value={filters.program}
          onChange={(e) => handleChange('program', e.target.value)}
        >
          <option value="work_permit">Work Permits</option>
          <option value="express_entry">Express Entry</option>
          <option value="pnp">Provincial Nominee</option>
          <option value="study_permit">Study Permits</option>
          <option value="family_sponsorship">Family Sponsorship</option>
        </select>
      </div>
    </div>
  )
}

export default Filters
