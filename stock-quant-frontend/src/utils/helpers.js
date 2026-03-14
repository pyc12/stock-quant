/**
 * 工具函数
 */
import dayjs from 'dayjs'

/**
 * 格式化日期
 */
export const formatDate = (date, format = 'YYYY-MM-DD') => {
  return dayjs(date).format(format)
}

/**
 * 格式化时间
 */
export const formatTime = (time, format = 'YYYY-MM-DD HH:mm:ss') => {
  return dayjs(time).format(format)
}

/**
 * 格式化价格
 */
export const formatPrice = (price, decimal = 2) => {
  if (price === null || price === undefined) return '--'
  return price.toFixed(decimal)
}

/**
 * 格式化涨跌幅
 */
export const formatChangePct = (pct) => {
  if (pct === null || pct === undefined) return '--'
  const prefix = pct > 0 ? '+' : ''
  return `${prefix}${pct.toFixed(2)}%`
}

/**
 * 格式化成交量
 */
export const formatVolume = (volume) => {
  if (volume === null || volume === undefined) return '--'
  if (volume >= 1e8) {
    return `${(volume / 1e8).toFixed(2)}亿`
  } else if (volume >= 1e4) {
    return `${(volume / 1e4).toFixed(2)}万`
  }
  return volume.toString()
}

/**
 * 格式化金额
 */
export const formatAmount = (amount) => {
  if (amount === null || amount === undefined) return '--'
  if (amount >= 1e8) {
    return `${(amount / 1e8).toFixed(2)}亿`
  } else if (amount >= 1e4) {
    return `${(amount / 1e4).toFixed(2)}万`
  }
  return amount.toFixed(2)
}

/**
 * 获取涨跌颜色类
 */
export const getChangeClass = (pct) => {
  if (pct > 0) return 'up'
  if (pct < 0) return 'down'
  return 'flat'
}

/**
 * 格式化股票代码
 */
export const formatStockCode = (code) => {
  if (!code) return code
  // 补全6位
  return code.toString().padStart(6, '0')
}

/**
 * 获取市场代码
 */
export const getMarketCode = (code) => {
  code = formatStockCode(code)
  if (code.startsWith('60') || code.startsWith('68')) {
    return `sh${code}`
  } else if (code.startsWith('00') || code.startsWith('30')) {
    return `sz${code}`
  }
  return code
}

/**
 * 防抖函数
 */
export const debounce = (fn, delay = 300) => {
  let timer = null
  return function (...args) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

/**
 * 节流函数
 */
export const throttle = (fn, delay = 300) => {
  let last = 0
  return function (...args) {
    const now = Date.now()
    if (now - last > delay) {
      last = now
      fn.apply(this, args)
    }
  }
}
