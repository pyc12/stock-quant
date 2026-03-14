import request from '../utils/request'

// 获取所有股票实时行情
export const getAllRealtimeQuotes = () => {
  return request.get('/stocks/realtime/all')
}

// 获取单只股票实时行情
export const getRealtimeQuote = (code) => {
  return request.get(`/stocks/realtime/${code}`)
}

// 获取股票日线数据
export const getStockDaily = (code, days = 60) => {
  return request.get(`/stocks/${code}/daily?days=${days}`)
}

// 获取股票技术指标
export const getStockIndicators = (code) => {
  return request.get(`/stocks/${code}/indicators`)
}

// 获取股票详情
export const getStockDetail = (code) => {
  return request.get(`/stocks/${code}/detail`)
}

// 获取股票列表
export const getStockList = (skip = 0, limit = 100) => {
  return request.get(`/stocks/list?skip=${skip}&limit=${limit}`)
}
