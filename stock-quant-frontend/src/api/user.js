import request from '../utils/request'

// 获取用户自选股
export const getUserStocks = () => {
  return request.get('/user/stocks')
}

// 添加自选股
export const addUserStock = (code) => {
  return request.post('/user/stocks', { code })
}

// 删除自选股
export const removeUserStock = (code) => {
  return request.delete(`/user/stocks/${code}`)
}

// 获取用户设置
export const getUserSettings = () => {
  return request.get('/user/settings')
}

// 更新用户设置
export const updateUserSettings = (settings) => {
  return request.put('/user/settings', settings)
}
