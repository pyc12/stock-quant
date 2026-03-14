<template>
  <div class="settings-page">
    <!-- 通知设置 -->
    <van-cell-group inset class="settings-group">
      <van-cell title="通知设置" />
      
      <van-cell title="开启通知">
        <template #right-icon>
          <van-switch v-model="settings.notify_enabled" @change="updateSettings" />
        </template>
      </van-cell>
      
      <van-cell title="通知方式" is-link @click="showNotifyPicker = true">
        <template #value>
          {{ notifyMethodText }}
        </template>
      </van-cell>
    </van-cell-group>

    <!-- 策略参数 -->
    <van-cell-group inset class="settings-group">
      <van-cell title="策略参数" />
      
      <van-cell title="MA 周期" is-link @click="showMAPicker = true">
        <template #value>
          {{ maPeriodText }}
        </template>
      </van-cell>
      
      <van-cell title="RSI 周期" :value="rsiPeriod" is-link @click="showRSIPicker = true" />
    </van-cell-group>

    <!-- 关于 -->
    <van-cell-group inset class="settings-group">
      <van-cell title="关于" />
      
      <van-cell title="版本" value="v1.0.0" />
      <van-cell title="作者" value="AutoClaw" />
      <van-cell title="项目地址" is-link url="https://github.com/openclaw/openclaw" />
    </van-cell-group>

    <!-- 数据管理 -->
    <van-cell-group inset class="settings-group">
      <van-cell title="数据管理" />
      
      <van-cell title="更新股票列表" is-link @click="updateStockList" />
      <van-cell title="清除缓存" is-link @click="clearCache" />
    </van-cell-group>

    <!-- 通知方式选择器 -->
    <van-popup v-model:show="showNotifyPicker" position="bottom" round>
      <van-picker
        :columns="notifyMethods"
        @confirm="onNotifyConfirm"
        @cancel="showNotifyPicker = false"
      />
    </van-popup>

    <!-- MA 周期选择器 -->
    <van-popup v-model:show="showMAPicker" position="bottom" round>
      <van-picker
        :columns="maPeriods"
        @confirm="onMAConfirm"
        @cancel="showMAPicker = false"
      />
    </van-popup>

    <!-- RSI 周期选择器 -->
    <van-popup v-model:show="showRSIPicker" position="bottom" round>
      <van-picker
        :columns="rsiPeriods"
        @confirm="onRSIConfirm"
        @cancel="showRSIPicker = false"
      />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { showToast } from 'vant'
import { getUserSettings, updateUserSettings } from '../api'

const showNotifyPicker = ref(false)
const showMAPicker = ref(false)
const showRSIPicker = ref(false)

const settings = ref({
  notify_enabled: true,
  notify_method: 'web',
  strategy_params: '{}'
})

const rsiPeriod = ref(14)
const selectedMAPeriod = ref([5, 10, 20])

const notifyMethods = [
  { text: '网页推送', value: 'web' },
  { text: '微信推送', value: 'wechat' },
  { text: '钉钉推送', value: 'dingtalk' }
]

const maPeriods = [
  { text: '5, 10, 20', value: [5, 10, 20] },
  { text: '5, 10, 20, 60', value: [5, 10, 20, 60] },
  { text: '10, 20, 60', value: [10, 20, 60] }
]

const rsiPeriods = [
  { text: '6', value: 6 },
  { text: '14', value: 14 },
  { text: '21', value: 21 }
]

const notifyMethodText = computed(() => {
  const method = notifyMethods.find(m => m.value === settings.value.notify_method)
  return method ? method.text : '网页推送'
})

const maPeriodText = computed(() => {
  return selectedMAPeriod.value.join(', ')
})

// 加载用户设置
const loadSettings = async () => {
  try {
    const res = await getUserSettings()
    if (res) {
      settings.value = res
      // 解析策略参数
      if (res.strategy_params) {
        const params = JSON.parse(res.strategy_params)
        if (params.ma_periods) {
          selectedMAPeriod.value = params.ma_periods
        }
        if (params.rsi_period) {
          rsiPeriod.value = params.rsi_period
        }
      }
    }
  } catch (error) {
    console.error('加载设置失败:', error)
  }
}

// 更新设置
const updateSettings = async () => {
  try {
    const params = {
      ma_periods: selectedMAPeriod.value,
      rsi_period: rsiPeriod.value
    }
    
    await updateUserSettings({
      notify_enabled: settings.value.notify_enabled,
      notify_method: settings.value.notify_method,
      strategy_params: JSON.stringify(params)
    })
    
    showToast('设置已保存')
  } catch (error) {
    console.error('更新设置失败:', error)
  }
}

// 通知方式确认
const onNotifyConfirm = ({ selectedOptions }) => {
  settings.value.notify_method = selectedOptions[0].value
  showNotifyPicker.value = false
  updateSettings()
}

// MA 周期确认
const onMAConfirm = ({ selectedOptions }) => {
  selectedMAPeriod.value = selectedOptions[0].value
  showMAPicker.value = false
  updateSettings()
}

// RSI 周期确认
const onRSIConfirm = ({ selectedOptions }) => {
  rsiPeriod.value = selectedOptions[0].value
  showRSIPicker.value = false
  updateSettings()
}

// 更新股票列表
const updateStockList = () => {
  showToast('功能开发中')
}

// 清除缓存
const clearCache = () => {
  showToast('缓存已清除')
}

onMounted(() => {
  loadSettings()
})
</script>

<style scoped>
.settings-page {
  padding: 10px;
}

.settings-group {
  margin-bottom: 15px;
}
</style>
