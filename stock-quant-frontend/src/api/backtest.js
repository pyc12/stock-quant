import request from '../utils/request'

// 运行回测
export const runBacktest = (data) => {
  return request.post('/backtest/', data)
}
