import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000,
})

export const getPrices = async (days = 365) => {
  const { data } = await api.get('/api/prices', { params: { days } })
  return data
}

export const getForecast = async (model = 'xgboost') => {
  const { data } = await api.get('/api/forecast', { params: { model } })
  return data
}

export const getModelMetrics = async () => {
  const { data } = await api.get('/api/forecast/metrics')
  return data
}

export default api
