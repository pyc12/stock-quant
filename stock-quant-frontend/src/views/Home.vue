<template>
  <div class="home-page">
    <!-- 下拉刷新 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <!-- 推荐股票列表 -->
      <div class="recommend-list">
        <van-cell-group inset>
          <van-cell title="今日推荐" :value="`共 ${recommendations.length} 只`" />
          
          <van-empty v-if="!loading && recommendations.length === 0" description="暂无推荐股票" />
          
          <div v-else class="stock-cards">
            <div 
              v-for="(item, index) in recommendations" 
              :key="item.code"
              class="stock-card"
              @click="goToDetail(item.code)"
            >
              <div class="stock-header">
                <div class="stock-info">
                  <span class="stock-name">{{ item.name }}</span>
                  <span class="stock-code">{{ item.code }}</span>
                </div>
                <van-tag :type="index < 3 ? 'danger' : 'primary'">
                  TOP {{ index + 1 }}
                </van-tag>
              </div>
              
              <div class="stock-scores">
                <div class="score-item">
                  <span class="score-label">综合评分</span>
                  <span class="score-value">{{ item.score }}</span>
                </div>
                <div class="score-item">
                  <span class="score-label">趋势</span>
                  <span class="score-value">{{ item.trend_score }}</span>
                </div>
                <div class="score-item">
                  <span class="score-label">量价</span>
                  <span class="score-value">{{ item.volume_score }}</span>
                </div>
                <div class="score-item">
                  <span class="score-label">资金</span>
                  <span class="score-value">{{ item.fund_score }}</span>
                </div>
              </div>
              
              <div class="stock-reason">
                <van-icon name="info-o" />
                <span>{{ item.reason }}</span>
              </div>
            </div>
          </div>
        </van-cell-group>
      </div>
    </van-pull-refresh>

    <!-- 刷新按钮 -->
    <van-button 
      type="primary" 
      block 
      class="refresh-btn"
      :loading="scanning"
      @click="handleScan"
    >
      {{ scanning ? '扫描中...' : '重新扫描全市场' }}
    </van-button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { getTodayRecommendations, refreshRecommendations, scanStocks } from '../api'

const router = useRouter()

const loading = ref(false)
const refreshing = ref(false)
const scanning = ref(false)
const recommendations = ref([])

// 加载推荐数据
const loadRecommendations = async () => {
  loading.value = true
  try {
    const res = await getTodayRecommendations()
    recommendations.value = res.data || []
  } catch (error) {
    console.error('加载推荐失败:', error)
  } finally {
    loading.value = false
  }
}

// 下拉刷新
const onRefresh = async () => {
  await loadRecommendations()
  refreshing.value = false
  showToast('刷新成功')
}

// 重新扫描
const handleScan = async () => {
  scanning.value = true
  try {
    const res = await refreshRecommendations(10)
    recommendations.value = res.data || []
    showToast(`扫描完成，推荐 ${res.count} 只股票`)
  } catch (error) {
    console.error('扫描失败:', error)
  } finally {
    scanning.value = false
  }
}

// 跳转到股票详情
const goToDetail = (code) => {
  router.push(`/stock/${code}`)
}

onMounted(() => {
  loadRecommendations()
})
</script>

<style scoped>
.home-page {
  padding: 10px;
}

.recommend-list {
  margin-bottom: 20px;
}

.stock-cards {
  padding: 10px;
}

.stock-card {
  background: #fff;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stock-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.stock-info {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.stock-name {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.stock-code {
  font-size: 12px;
  color: #999;
}

.stock-scores {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12px;
  padding: 10px;
  background: #f7f8fa;
  border-radius: 6px;
}

.score-item {
  text-align: center;
}

.score-label {
  display: block;
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.score-value {
  display: block;
  font-size: 16px;
  font-weight: bold;
  color: #ee0a24;
}

.stock-reason {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #666;
}

.refresh-btn {
  margin-top: 20px;
}
</style>
