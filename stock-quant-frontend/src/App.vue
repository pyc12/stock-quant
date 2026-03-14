<template>
  <div class="app-container">
    <!-- 顶部导航栏 -->
    <van-nav-bar
      :title="pageTitle"
      fixed
      placeholder
      v-if="showNavBar"
    >
      <template #right>
        <van-icon name="refresh" size="20" @click="handleRefresh" />
      </template>
    </van-nav-bar>

    <!-- 主内容区域 -->
    <router-view v-slot="{ Component }">
      <keep-alive>
        <component :is="Component" />
      </keep-alive>
    </router-view>

    <!-- 底部导航栏 -->
    <van-tabbar v-model="active" route fixed>
      <van-tabbar-item to="/" icon="home-o">推荐</van-tabbar-item>
      <van-tabbar-item to="/watchlist" icon="star-o">自选</van-tabbar-item>
      <van-tabbar-item to="/signals" icon="bell" :badge="signalBadge">信号</van-tabbar-item>
      <van-tabbar-item to="/backtest" icon="chart-trending-o">回测</van-tabbar-item>
      <van-tabbar-item to="/settings" icon="setting-o">我的</van-tabbar-item>
    </van-tabbar>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const active = ref(0)

// 页面标题
const pageTitles = {
  '/': '今日推荐',
  '/watchlist': '自选股',
  '/signals': '信号中心',
  '/backtest': '策略回测',
  '/settings': '个人设置'
}

const pageTitle = computed(() => pageTitles[route.path] || 'A股量化信号平台')

// 是否显示导航栏
const showNavBar = computed(() => !route.path.includes('/stock/'))

// 信号未读数量（模拟）
const signalBadge = ref(3)

// 刷新处理
const handleRefresh = () => {
  window.location.reload()
}

// 监听路由变化
watch(
  () => route.path,
  (path) => {
    const paths = ['/', '/watchlist', '/signals', '/backtest', '/settings']
    const index = paths.indexOf(path)
    if (index !== -1) {
      active.value = index
    }
  },
  { immediate: true }
)
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-bottom: 50px;
}
</style>
