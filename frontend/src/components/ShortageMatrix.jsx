import { useState, useEffect } from 'react'
import { fetchShortageMatrix, exportData } from '../api'

function ShortageMatrix({ filters }) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedCell, setSelectedCell] = useState(null)

  useEffect(() => {
    loadData()
  }, [filters.month])

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await fetchShortageMatrix({
        month: filters.month
      })
      setData(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = () => {
    exportData('shortage-matrix', { month: filters.month })
  }

  const getShortageClass = (ratio) => {
    if (!ratio) return ''
    if (ratio > 10) return 'shortage-critical'
    if (ratio > 5) return 'shortage-high'
    if (ratio > 2) return 'shortage-medium'
    return 'shortage-low'
  }

  const handleCellClick = (item) => {
    setSelectedCell(item)
  }

  if (loading) return <div className="module"><div className="loading">Loading...</div></div>
  if (error) return <div className="module"><div className="error">Error: {error}</div></div>

  // Get unique provinces and NOCs
  const provinces = [...new Set(data.map(d => d.province))].sort()
  const nocs = [...new Set(data.map(d => d.noc_group))].sort()

  // Create matrix
  const matrix = {}
  data.forEach(item => {
    const key = `${item.province}-${item.noc_group}`
    matrix[key] = item
  })

  return (
    <div className="module">
      <div className="module-header">
        <div>
          <div className="module-title">Labour Demand vs Newcomer Supply Matrix</div>
          <div className="module-subtitle">Shortage ratio by province and occupation (month: {filters.month})</div>
        </div>
        <button className="export-button" onClick={handleExport}>
          Export CSV
        </button>
      </div>

      <div style={{ overflowX: 'auto' }}>
        <table className="heatmap-table">
          <thead>
            <tr>
              <th>NOC / Province</th>
              {provinces.map(prov => (
                <th key={prov}>{prov}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {nocs.map(noc => (
              <tr key={noc}>
                <th>{noc}</th>
                {provinces.map(prov => {
                  const key = `${prov}-${noc}`
                  const item = matrix[key]
                  const ratio = item?.shortage_ratio || 0
                  return (
                    <td
                      key={key}
                      className={`heatmap-cell ${getShortageClass(ratio)}`}
                      onClick={() => item && handleCellClick(item)}
                      title={item ? `${item.province_name}: ${ratio.toFixed(1)}x shortage` : 'No data'}
                    >
                      {ratio > 0 ? ratio.toFixed(1) : '-'}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selectedCell && (
        <div className="commentary">
          <h4>
            {selectedCell.province_name} - {selectedCell.noc_title || selectedCell.noc_group}
          </h4>
          <ul>
            <li>Vacancies: {selectedCell.vacancies_count.toLocaleString()}</li>
            <li>Newcomers: {selectedCell.immigrants_landed_count.toLocaleString()}</li>
            <li>Shortage Ratio: {selectedCell.shortage_ratio?.toFixed(2)}x</li>
          </ul>
          {selectedCell.commentary && selectedCell.commentary.length > 0 && (
            <>
              <h4 style={{ marginTop: '10px' }}>Analysis</h4>
              <ul>
                {selectedCell.commentary.map((comment, i) => (
                  <li key={i}>{comment}</li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}

      <div className="commentary">
        <h4>Legend</h4>
        <ul>
          <li>
            <span className="shortage-low" style={{ padding: '2px 8px', borderRadius: '3px' }}>Green</span>
            {' '}- Ratio {'<'} 2 (Balanced)
          </li>
          <li>
            <span className="shortage-medium" style={{ padding: '2px 8px', borderRadius: '3px' }}>Yellow</span>
            {' '}- Ratio 2-5 (Moderate shortage)
          </li>
          <li>
            <span className="shortage-high" style={{ padding: '2px 8px', borderRadius: '3px' }}>Orange</span>
            {' '}- Ratio 5-10 (High shortage)
          </li>
          <li>
            <span className="shortage-critical" style={{ padding: '2px 8px', borderRadius: '3px', color: 'white' }}>Red</span>
            {' '}- Ratio {'>'} 10 (Critical shortage)
          </li>
        </ul>
      </div>
    </div>
  )
}

export default ShortageMatrix
