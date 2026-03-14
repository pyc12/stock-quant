import request from '../utils/request'

// 获取今日信号
export const getTodaySignals = (signalType = null) => {
  const url = signalType 
    ? `/signals/today?signal_type=${signalType}`
    : '/signals/today'
  return request.get(url)
}

// 获取股票信号历史
export const getStockSignals = (code, limit = 20) => {
  return request.get(`/signals/stock/${code}?limit=${limit}`)
}

// 生成信号
export const generateSignals = (codes = null) => {
  return request.post('/signals/generate', codes)
}

// 标记信号已读
export const markSignalRead = (signalId) => {
  return request.put(`/signals/${signalId}/read`)
}
