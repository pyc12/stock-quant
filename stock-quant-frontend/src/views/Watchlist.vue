<template>
  <div class="watchlist-page">
    <!-- 下拉刷新 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <!-- 自选股列表 -->
      <div class="watchlist-content">
        <van-cell-group inset>
          <van-cell title="我的自选" :value="`共 ${watchlist.length} 只`">
            <template #right-icon>
              <van-icon name="plus" @click="showAddDialog = true" />
            </template>
          </van-cell>
          
          <van-empty v-if="!loading && watchlist.length === 0" description="暂无自选股，点击右上角添加" />
          
          <van-swipe-cell v-for="item in watchlist" :key="item.code">
            <div class="stock-item" @click="goToDetail(item.code)">
              <div class="stock-left">
                <div class="stock-name">{{ item.name }}</div>
                <div class="stock-code">{{ item.code }}</div>
              </div>
              <div class="stock-right">
                <div class="stock-price">{{ item.price || '--' }}</div>
                <div class="stock-change" :class="getChangeClass(item.change_pct)">
                  {{ formatChange(item.change_pct) }}
                </div>
              </div>
            </div>
            <template #right>
              <van-button square type="danger" text="删除" @click="handleRemove(item.code)" />
            </template>
          </van-swipe-cell>
        </van-cell-group>
      </div>
    </van-pull-refresh>

    <!-- 添加自选股弹窗 -->
    <van-dialog v-model:show="showAddDialog" title="添加自选股" show-cancel-button @confirm="handleAdd">
      <van-field v-model="stockCode" placeholder="请输入股票代码（如 000001）" />
    </van-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showConfirmDialog } from 'vant'
import { getUserStocks, addUserStock, removeUserStock, getAllRealtimeQuotes } from '../api'

const router = useRouter()

const loading = ref(false)
const refreshing = ref(false)
const watchlist = ref([])
const showAddDialog = ref(false)
const stockCode = ref('')

// 加载自选股
const loadWatchlist = async () => {
  loading.value = true
  try {
    const res = await getUserStocks()
    watchlist.value = res.data || []
    
    // 获取实时行情
    if (watchlist.value.length > 0) {
      const codes = watchlist.value.map(item => item.code)
      const quotesRes = await getAllRealtimeQuotes()
      const quotes = quotesRes.data || []
      
      // 合并行情数据
      watchlist.value = watchlist.value.map(item => {
        const quote = quotes.find(q => q.code === item.code)
        return {
          ...item,
          price: quote?.price,
          change_pct: quote?.change_pct
        }
      })
    }
  } catch (error) {
    console.error('加载自选股失败:', error)
  } finally {
    loading.value = false
  }
}

// 下拉刷新
const onRefresh = async () => {
  await loadWatchlist()
  refreshing.value = false
  showToast('刷新成功')
}

// 添加自选股
const handleAdd = async () => {
  if (!stockCode.value) {
    showToast('请输入股票代码')
    return
  }
  
  try {
    await addUserStock(stockCode.value)
    showToast('添加成功')
    stockCode.value = ''
    await loadWatchlist()
  } catch (error) {
    console.error('添加失败:', error)
  }
}

// 删除自选股
const handleRemove = async (code) => {
  try {
    await showConfirmDialog({
      title: '确认删除',
      message: '确定要删除这只自选股吗？'
    })
    
    await removeUserStock(code)
    showToast('删除成功')
    await loadWatchlist()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

// 跳转到股票详情
const goToDetail = (code) => {
  router.push(`/stock/${code}`)
}

// 格式化涨跌幅
const formatChange = (change) => {
  if (change === undefined || change === null) return '--'
  const prefix = change > 0 ? '+' : ''
  return `${prefix}${change.toFixed(2)}%`
}

// 获取涨跌样式类
const getChangeClass = (change) => {
  if (change > 0) return 'up'
  if (change < 0) return 'down'
  return 'flat'
}

onMounted(() => {
  loadWatchlist()
})
</script>

<style scoped>
.watchlist-page {
  padding: 10px;
}

.watchlist-content {
  margin-bottom: 20px;
}

.stock-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #fff;
}

.stock-left {
  flex: 1;
}

.stock-name {
  font-size: 16px;
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.stock-code {
  font-size: 12px;
  color: #999;
}

.stock-right {
  text-align: right;
}

.stock-price {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 4px;
}

.stock-change {
  font-size: 14px;
}

.stock-change.up {
  color: #ee0a24;
}

.stock-change.down {
  color: #07c160;
}

.stock-change.flat {
  color: #999;
}
</style>
