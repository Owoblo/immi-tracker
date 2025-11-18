import axios from 'axios'

// Use runtime config if available, otherwise fall back to build-time env var
const API_BASE_URL = window.ENV?.VITE_API_URL || import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
})

export const fetchSystemStatus = async () => {
  const response = await api.get('/api/status')
  return response.data
}

export const fetchProcessingTimes = async (params) => {
  const response = await api.get('/api/ircc/processing-times', { params })
  return response.data
}

export const fetchBacklog = async (params) => {
  const response = await api.get('/api/ircc/backlog', { params })
  return response.data
}

export const fetchShortageMatrix = async (params) => {
  const response = await api.get('/api/shortage-matrix', { params })
  return response.data
}

export const fetchProvinceRankings = async (params) => {
  const response = await api.get('/api/province-rankings', { params })
  return response.data
}

export const fetchProvinceSummary = async (province, month) => {
  const response = await api.get('/api/province-summary', {
    params: { province, month }
  })
  return response.data
}

export const fetchProvinces = async () => {
  const response = await api.get('/api/metadata/provinces')
  return response.data
}

export const fetchNOCGroups = async () => {
  const response = await api.get('/api/metadata/noc-groups')
  return response.data
}

export const exportData = async (view, params) => {
  const response = await api.get('/api/export', {
    params: { view, format: 'csv', ...params },
    responseType: 'blob'
  })

  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `${view}_${params.month || 'export'}.csv`)
  document.body.appendChild(link)
  link.click()
  link.remove()
}

export default api
