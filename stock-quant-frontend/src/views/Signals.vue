<template>
  <div class="signals-page">
    <!-- 筛选标签 -->
    <van-tabs v-model:active="activeTab" @change="onTabChange">
      <van-tab title="全部" name="all" />
      <van-tab title="买入" name="buy" />
      <van-tab title="卖出" name="sell" />
    </van-tabs>

    <!-- 下拉刷新 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <!-- 信号列表 -->
      <div class="signals-list">
        <van-empty v-if="!loading && signals.length === 0" description="暂无信号" />
        
        <div v-else class="signal-cards">
          <div 
            v-for="item in signals" 
            :key="item.id"
            class="signal-card"
            :class="{ unread: item.status === 'unread' }"
            @click="goToDetail(item.code)"
          >
            <div class="signal-header">
              <div class="signal-info">
                <span class="signal-name">{{ item.name }}</span>
                <span class="signal-code">{{ item.code }}</span>
              </div>
              <van-tag :type="item.signal_type === 'buy' ? 'danger' : 'success'">
                {{ item.signal_type === 'buy' ? '买入' : '卖出' }}
              </van-tag>
            </div>
            
            <div class="signal-content">
              <div class="signal-row">
                <span class="label">触发价格：</span>
                <span class="value">{{ item.trigger_price }}</span>
              </div>
              <div class="signal-row">
                <span class="label">触发时间：</span>
                <span class="value">{{ formatTime(item.trigger_time) }}</span>
              </div>
              <div class="signal-row">
                <span class="label">策略：</span>
                <span class="value">{{ item.strategy }}</span>
              </div>
            </div>
            
            <div class="signal-reason">
              <van-icon name="info-o" />
              <span>{{ item.reason }}</span>
            </div>
          </div>
        </div>
      </div>
    </van-pull-refresh>

    <!-- 生成信号按钮 -->
    <van-button 
      type="primary" 
      block 
      class="generate-btn"
      :loading="generating"
      @click="handleGenerate"
    >
      {{ generating ? '生成中...' : '生成最新信号' }}
    </van-button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { getTodaySignals, generateSignals } from '../api'
import dayjs from 'dayjs'

const router = useRouter()

const loading = ref(false)
const refreshing = ref(false)
const generating = ref(false)
const activeTab = ref('all')
const signals = ref([])

// 加载信号
const loadSignals = async () => {
  loading.value = true
  try {
    const signalType = activeTab.value === 'all' ? null : activeTab.value
    const res = await getTodaySignals(signalType)
    signals.value = res.data || []
  } catch (error) {
    console.error('加载信号失败:', error)
  } finally {
    loading.value = false
  }
}

// 下拉刷新
const onRefresh = async () => {
  await loadSignals()
  refreshing.value = false
  showToast('刷新成功')
}

// 标签切换
const onTabChange = () => {
  loadSignals()
}

// 生成信号
const handleGenerate = async () => {
  generating.value = true
  try {
    const res = await generateSignals()
    showToast(`生成 ${res.count} 个信号`)
    await loadSignals()
  } catch (error) {
    console.error('生成信号失败:', error)
  } finally {
    generating.value = false
  }
}

// 跳转到股票详情
const goToDetail = (code) => {
  router.push(`/stock/${code}`)
}

// 格式化时间
const formatTime = (time) => {
  return dayjs(time).format('MM-DD HH:mm')
}

onMounted(() => {
  loadSignals()
})
</script>

<style scoped>
.signals-page {
  padding-bottom: 20px;
}

.signals-list {
  padding: 10px;
}

.signal-cards {
  margin-top: 10px;
}

.signal-card {
  background: #fff;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.signal-card.unread {
  border-left: 3px solid #ee0a24;
}

.signal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.signal-info {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.signal-name {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.signal-code {
  font-size: 12px;
  color: #999;
}

.signal-content {
  margin-bottom: 12px;
  padding: 10px;
  background: #f7f8fa;
  border-radius: 6px;
}

.signal-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
}

.signal-row:last-child {
  margin-bottom: 0;
}

.signal-row .label {
  color: #999;
  font-size: 13px;
}

.signal-row .value {
  color: #333;
  font-size: 13px;
}

.signal-reason {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #666;
}

.generate-btn {
  margin: 20px 10px 0;
}
</style>
