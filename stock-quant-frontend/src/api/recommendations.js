import request from '../utils/request'

// 获取今日推荐股票
export const getTodayRecommendations = () => {
  return request.get('/recommendations/today')
}

// 刷新推荐
export const refreshRecommendations = (topN = 10) => {
  return request.post(`/recommendations/refresh?top_n=${topN}`)
}

// 扫描股票（预览）
export const scanStocks = (topN = 10) => {
  return request.post(`/recommendations/scan?top_n=${topN}`)
}

// 获取股票推荐历史
export const getStockRecommendations = (code) => {
  return request.get(`/recommendations/stock/${code}`)
}
