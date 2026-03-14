<template>
  <div class="stock-detail-page">
    <!-- 加载中 -->
    <van-loading v-if="loading" class="loading" />
    
    <template v-else>
      <!-- 股票基本信息 -->
      <van-cell-group inset class="info-group">
        <div class="stock-header">
          <div class="stock-title">
            <h2>{{ stockInfo.name || stockCode }}</h2>
            <span class="stock-code">{{ stockCode }}</span>
          </div>
          <div class="stock-price" :class="priceClass">
            <div class="current-price">{{ realtime?.price || '--' }}</div>
            <div class="price-change">
              <span>{{ formatChange(realtime?.change) }}</span>
              <span>{{ formatChangePct(realtime?.change_pct) }}</span>
            </div>
          </div>
        </div>
      </van-cell-group>

      <!-- 技术指标 -->
      <van-cell-group inset class="indicators-group">
        <van-cell title="技术指标" />
        
        <div class="indicators-grid">
          <div class="indicator-item">
            <span class="label">MA5</span>
            <span class="value">{{ indicators?.ma5?.toFixed(2) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">MA10</span>
            <span class="value">{{ indicators?.ma10?.toFixed(2) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">MA20</span>
            <span class="value">{{ indicators?.ma20?.toFixed(2) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">MA60</span>
            <span class="value">{{ indicators?.ma60?.toFixed(2) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">MACD</span>
            <span class="value">{{ indicators?.macd?.toFixed(3) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">RSI</span>
            <span class="value">{{ indicators?.rsi?.toFixed(2) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">K</span>
            <span class="value">{{ indicators?.k?.toFixed(2) || '--' }}</span>
          </div>
          <div class="indicator-item">
            <span class="label">D</span>
            <span class="value">{{ indicators?.d?.toFixed(2) || '--' }}</span>
          </div>
        </div>
      </van-cell-group>

      <!-- K线图区域 -->
      <van-cell-group inset class="chart-group">
        <van-cell title="K线图" />
        <div ref="chartRef" class="chart-container"></div>
      </van-cell-group>

      <!-- 最新信号 -->
      <van-cell-group inset class="signals-group">
        <van-cell title="最新信号" />
        
        <van-empty v-if="signals.length === 0" description="暂无信号" />
        
        <div v-else class="signal-list">
          <div v-for="item in signals" :key="item.id" class="signal-item">
            <van-tag :type="item.signal_type === 'buy' ? 'danger' : 'success'">
              {{ item.signal_type === 'buy' ? '买入' : '卖出' }}
            </van-tag>
            <span class="signal-strategy">{{ item.strategy }}</span>
            <span class="signal-time">{{ formatTime(item.trigger_time) }}</span>
          </div>
        </div>
      </van-cell-group>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <van-button 
          :type="isInWatchlist ? 'default' : 'primary'" 
          block 
          @click="toggleWatchlist"
        >
          {{ isInWatchlist ? '取消自选' : '加入自选' }}
        </van-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import { getStockDetail, getStockIndicators, getStockDaily, addUserStock, removeUserStock, getUserStocks } from '../api'
import * as echarts from 'echarts'
import dayjs from 'dayjs'

const route = useRoute()
const router = useRouter()

const stockCode = route.params.code
const loading = ref(true)
const stockInfo = ref({})
const realtime = ref(null)
const indicators = ref(null)
const signals = ref([])
const isInWatchlist = ref(false)
const chartRef = ref(null)
let chartInstance = null

// 价格样式类
const priceClass = computed(() => {
  if (!realtime.value) return ''
  return realtime.value.change_pct > 0 ? 'up' : realtime.value.change_pct < 0 ? 'down' : ''
})

// 格式化涨跌额
const formatChange = (change) => {
  if (change === undefined || change === null) return '--'
  const prefix = change > 0 ? '+' : ''
  return `${prefix}${change.toFixed(2)}`
}

// 格式化涨跌幅
const formatChangePct = (pct) => {
  if (pct === undefined || pct === null) return '--'
  const prefix = pct > 0 ? '+' : ''
  return `${prefix}${pct.toFixed(2)}%`
}

// 格式化时间
const formatTime = (time) => {
  return dayjs(time).format('MM-DD HH:mm')
}

// 加载股票详情
const loadStockDetail = async () => {
  loading.value = true
  try {
    const res = await getStockDetail(stockCode)
    stockInfo.value = res.stock || {}
    realtime.value = res.realtime
    signals.value = res.signals || []
  } catch (error) {
    console.error('加载股票详情失败:', error)
  } finally {
    loading.value = false
  }
}

// 加载技术指标
const loadIndicators = async () => {
  try {
    const res = await getStockIndicators(stockCode)
    indicators.value = res.indicators
  } catch (error) {
    console.error('加载技术指标失败:', error)
  }
}

// 加载K线数据并绘制图表
const loadChart = async () => {
  try {
    const res = await getStockDaily(stockCode, 60)
    const data = res.data || []
    
    if (data.length === 0) return
    
    // 初始化图表
    if (chartRef.value) {
      chartInstance = echarts.init(chartRef.value)
      
      // 准备数据
      const dates = data.map(d => d.date).reverse()
      const prices = data.map(d => [d.open, d.close, d.low, d.high]).reverse()
      const volumes = data.map(d => d.volume).reverse()
      
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: { type: 'cross' }
        },
        legend: { data: ['K线', '成交量'] },
        grid: [
          { left: '10%', right: '8%', height: '50%' },
          { left: '10%', right: '8%', top: '65%', height: '20%' }
        ],
        xAxis: [
          { type: 'category', data: dates, gridIndex: 0 },
          { type: 'category', data: dates, gridIndex: 1 }
        ],
        yAxis: [
          { scale: true, gridIndex: 0 },
          { scale: true, gridIndex: 1 }
        ],
        series: [
          {
            name: 'K线',
            type: 'candlestick',
            data: prices,
            xAxisIndex: 0,
            yAxisIndex: 0,
            itemStyle: {
              color: '#ef5350',
              color0: '#26a69a',
              borderColor: '#ef5350',
              borderColor0: '#26a69a'
            }
          },
          {
            name: '成交量',
            type: 'bar',
            data: volumes,
            xAxisIndex: 1,
            yAxisIndex: 1
          }
        ]
      }
      
      chartInstance.setOption(option)
    }
  } catch (error) {
    console.error('加载K线数据失败:', error)
  }
}

// 检查是否在自选股中
const checkWatchlist = async () => {
  try {
    const res = await getUserStocks()
    const stocks = res.data || []
    isInWatchlist.value = stocks.some(s => s.code === stockCode)
  } catch (error) {
    console.error('检查自选股失败:', error)
  }
}

// 切换自选股
const toggleWatchlist = async () => {
  try {
    if (isInWatchlist.value) {
      await removeUserStock(stockCode)
      showToast('已取消自选')
    } else {
      await addUserStock(stockCode)
      showToast('已加入自选')
    }
    isInWatchlist.value = !isInWatchlist.value
  } catch (error) {
    console.error('操作失败:', error)
  }
}

// 窗口大小变化时重绘图表
const handleResize = () => {
  chartInstance?.resize()
}

onMounted(async () => {
  await Promise.all([
    loadStockDetail(),
    loadIndicators(),
    checkWatchlist()
  ])
  await loadChart()
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  chartInstance?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.stock-detail-page {
  padding: 10px;
  padding-bottom: 80px;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.info-group {
  margin-bottom: 15px;
}

.stock-header {
  padding: 15px;
}

.stock-title {
  margin-bottom: 15px;
}

.stock-title h2 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.stock-code {
  font-size: 14px;
  color: #999;
  margin-left: 8px;
}

.stock-price {
  display: flex;
  align-items: baseline;
  gap: 15px;
}

.stock-price.up .current-price,
.stock-price.up .price-change {
  color: #ee0a24;
}

.stock-price.down .current-price,
.stock-price.down .price-change {
  color: #07c160;
}

.current-price {
  font-size: 28px;
  font-weight: bold;
}

.price-change {
  display: flex;
  gap: 8px;
  font-size: 14px;
}

.indicators-group {
  margin-bottom: 15px;
}

.indicators-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  padding: 15px;
}

.indicator-item {
  text-align: center;
}

.indicator-item .label {
  display: block;
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.indicator-item .value {
  display: block;
  font-size: 14px;
  font-weight: bold;
  color: #333;
}

.chart-group {
  margin-bottom: 15px;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.signals-group {
  margin-bottom: 15px;
}

.signal-list {
  padding: 10px;
}

.signal-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: #f7f8fa;
  border-radius: 6px;
  margin-bottom: 8px;
}

.signal-strategy {
  flex: 1;
  font-size: 14px;
}

.signal-time {
  font-size: 12px;
  color: #999;
}

.action-buttons {
  position: fixed;
  bottom: 60px;
  left: 10px;
  right: 10px;
}
</style>
