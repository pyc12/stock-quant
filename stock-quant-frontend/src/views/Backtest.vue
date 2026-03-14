<template>
  <div class="backtest-page">
    <!-- 回测表单 -->
    <van-cell-group inset class="form-group">
      <van-cell title="策略回测" />
      
      <van-field
        v-model="form.code"
        label="股票代码"
        placeholder="请输入股票代码"
        required
      />
      
      <van-field
        v-model="form.strategy"
        is-link
        readonly
        label="策略类型"
        placeholder="请选择策略"
        @click="showStrategyPicker = true"
      />
      
      <van-field
        v-model="form.startDate"
        is-link
        readonly
        label="开始日期"
        placeholder="请选择日期"
        @click="showStartPicker = true"
      />
      
      <van-field
        v-model="form.endDate"
        is-link
        readonly
        label="结束日期"
        placeholder="请选择日期"
        @click="showEndPicker = true"
      />
    </van-cell-group>

    <!-- 开始回测按钮 -->
    <van-button 
      type="primary" 
      block 
      class="backtest-btn"
      :loading="loading"
      @click="handleBacktest"
    >
      开始回测
    </van-button>

    <!-- 回测结果 -->
    <div v-if="result" class="result-section">
      <van-cell-group inset>
        <van-cell title="回测结果" />
        
        <div class="result-summary">
          <div class="result-item">
            <span class="label">总收益率</span>
            <span class="value" :class="result.total_return >= 0 ? 'up' : 'down'">
              {{ result.total_return }}%
            </span>
          </div>
          <div class="result-item">
            <span class="label">年化收益</span>
            <span class="value" :class="result.annual_return >= 0 ? 'up' : 'down'">
              {{ result.annual_return }}%
            </span>
          </div>
          <div class="result-item">
            <span class="label">最大回撤</span>
            <span class="value down">-{{ result.max_drawdown }}%</span>
          </div>
          <div class="result-item">
            <span class="label">胜率</span>
            <span class="value">{{ result.win_rate }}%</span>
          </div>
          <div class="result-item">
            <span class="label">交易次数</span>
            <span class="value">{{ result.trade_count }}次</span>
          </div>
        </div>
      </van-cell-group>

      <!-- 交易记录 -->
      <van-cell-group inset class="trades-group">
        <van-cell title="交易记录" />
        
        <div class="trades-list">
          <div v-for="(trade, index) in result.trades" :key="index" class="trade-item">
            <div class="trade-header">
              <van-tag :type="trade.type === 'buy' ? 'danger' : 'success'">
                {{ trade.type === 'buy' ? '买入' : '卖出' }}
              </van-tag>
              <span class="trade-date">{{ trade.date }}</span>
            </div>
            <div class="trade-info">
              <span>价格：{{ trade.price }}</span>
              <span v-if="trade.profit" :class="trade.profit >= 0 ? 'up' : 'down'">
                收益：{{ trade.profit }}%
              </span>
            </div>
            <div class="trade-reason">{{ trade.reason }}</div>
          </div>
        </div>
      </van-cell-group>
    </div>

    <!-- 策略选择器 -->
    <van-popup v-model:show="showStrategyPicker" position="bottom" round>
      <van-picker
        :columns="strategies"
        @confirm="onStrategyConfirm"
        @cancel="showStrategyPicker = false"
      />
    </van-popup>

    <!-- 日期选择器 -->
    <van-popup v-model:show="showStartPicker" position="bottom" round>
      <van-date-picker
        v-model="startDateValue"
        @confirm="onStartDateConfirm"
        @cancel="showStartPicker = false"
      />
    </van-popup>

    <van-popup v-model:show="showEndPicker" position="bottom" round>
      <van-date-picker
        v-model="endDateValue"
        @confirm="onEndDateConfirm"
        @cancel="showEndPicker = false"
      />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { showToast } from 'vant'
import { runBacktest } from '../api'
import dayjs from 'dayjs'

const loading = ref(false)
const showStrategyPicker = ref(false)
const showStartPicker = ref(false)
const showEndPicker = ref(false)

const form = ref({
  code: '',
  strategy: '',
  startDate: '',
  endDate: ''
})

const result = ref(null)

const strategies = [
  { text: '均线交叉策略', value: 'ma_cross' },
  { text: 'MACD策略', value: 'macd' },
  { text: 'RSI策略', value: 'rsi' },
  { text: 'KDJ策略', value: 'kdj' }
]

const startDateValue = computed(() => {
  const date = form.value.startDate || dayjs().subtract(1, 'year').format('YYYY-MM-DD')
  return date.split('-')
})

const endDateValue = computed(() => {
  const date = form.value.endDate || dayjs().format('YYYY-MM-DD')
  return date.split('-')
})

// 策略选择确认
const onStrategyConfirm = ({ selectedOptions }) => {
  form.value.strategy = selectedOptions[0].text
  form.value.strategyValue = selectedOptions[0].value
  showStrategyPicker.value = false
}

// 开始日期确认
const onStartDateConfirm = ({ selectedValues }) => {
  form.value.startDate = selectedValues.join('-')
  showStartPicker.value = false
}

// 结束日期确认
const onEndDateConfirm = ({ selectedValues }) => {
  form.value.endDate = selectedValues.join('-')
  showEndPicker.value = false
}

// 开始回测
const handleBacktest = async () => {
  if (!form.value.code) {
    showToast('请输入股票代码')
    return
  }
  if (!form.value.strategyValue) {
    showToast('请选择策略类型')
    return
  }
  if (!form.value.startDate || !form.value.endDate) {
    showToast('请选择日期范围')
    return
  }

  loading.value = true
  try {
    const res = await runBacktest({
      code: form.value.code,
      strategy: form.value.strategyValue,
      start_date: form.value.startDate,
      end_date: form.value.endDate
    })
    result.value = res
    showToast('回测完成')
  } catch (error) {
    console.error('回测失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.backtest-page {
  padding: 10px;
}

.form-group {
  margin-bottom: 20px;
}

.backtest-btn {
  margin-bottom: 20px;
}

.result-section {
  margin-top: 20px;
}

.result-summary {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  padding: 15px;
}

.result-item {
  text-align: center;
}

.result-item .label {
  display: block;
  font-size: 12px;
  color: #999;
  margin-bottom: 6px;
}

.result-item .value {
  display: block;
  font-size: 18px;
  font-weight: bold;
}

.value.up {
  color: #ee0a24;
}

.value.down {
  color: #07c160;
}

.trades-group {
  margin-top: 15px;
}

.trades-list {
  padding: 10px;
}

.trade-item {
  background: #f7f8fa;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 10px;
}

.trade-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.trade-date {
  font-size: 12px;
  color: #999;
}

.trade-info {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  margin-bottom: 6px;
}

.trade-reason {
  font-size: 12px;
  color: #666;
}
</style>
