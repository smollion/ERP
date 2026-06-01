<template>
  <view class="page">
    <!-- Stat cards -->
    <view class="stats-row">
      <view class="stat-card">
        <text class="stat-value">{{ summary.total_raw_materials_count ?? '-' }}</text>
        <text class="stat-label">原材料种类</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ summary.total_finished_goods_count ?? '-' }}</text>
        <text class="stat-label">成品种类</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ summary.low_stock_alerts?.length ?? 0 }}</text>
        <text class="stat-label">库存预警数</text>
      </view>
    </view>

    <!-- Navigation shortcuts -->
    <view class="section">
      <text class="section-title">快捷入口</text>
      <view class="grid">
        <view class="grid-item" @click="navigateTo('/pages/inventory/index', true)">
          <view class="grid-icon">📦</view>
          <text class="grid-text">库存查询</text>
        </view>
        <view class="grid-item" @click="navigateTo('/pages/purchase/index', true)">
          <view class="grid-icon">📥</view>
          <text class="grid-text">采购入库</text>
        </view>
        <view class="grid-item" @click="navigateTo('/pages/production/index', false)">
          <view class="grid-icon">🔧</view>
          <text class="grid-text">生产领料</text>
        </view>
        <view class="grid-item" @click="navigateTo('/pages/shipping/index', true)">
          <view class="grid-icon">🚚</view>
          <text class="grid-text">发货管理</text>
        </view>
      </view>
    </view>

    <!-- Low stock alerts -->
    <view class="section">
      <text class="section-title">库存预警</text>
      <view v-if="loading" class="loading-wrap">
        <text class="loading-text">加载中...</text>
      </view>
      <view v-else-if="!summary.low_stock_alerts?.length" class="empty-wrap">
        <text class="empty-text">暂无库存预警</text>
      </view>
      <view v-else class="alert-list">
        <view
          v-for="(item, idx) in summary.low_stock_alerts"
          :key="idx"
          class="alert-card"
        >
          <view class="alert-row">
            <text class="alert-label">物料编码</text>
            <text class="alert-value">{{ item.material_code }}</text>
          </view>
          <view class="alert-row">
            <text class="alert-label">物料名称</text>
            <text class="alert-value">{{ item.material_name }}</text>
          </view>
          <view class="alert-row">
            <text class="alert-label">当前库存</text>
            <text class="alert-value warn">{{ item.quantity }}</text>
          </view>
          <view class="alert-row">
            <text class="alert-label">最低库存</text>
            <text class="alert-value">{{ item.min_stock }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getInventorySummary } from '../../api/inventory'

const loading = ref(false)
const summary = ref<{
  total_raw_materials_count?: number
  total_finished_goods_count?: number
  low_stock_alerts?: Array<{
    material_code: string
    material_name: string
    quantity: number
    min_stock: number
  }>
}>({})

function fetchSummary() {
  loading.value = true
  getInventorySummary()
    .then((data) => {
      summary.value = data
    })
    .catch(() => {
      summary.value = {}
    })
    .finally(() => {
      loading.value = false
    })
}

function navigateTo(url: string, isTab: boolean) {
  if (isTab) {
    uni.switchTab({ url })
  } else {
    uni.navigateTo({ url })
  }
}

onMounted(fetchSummary)
onShow(fetchSummary)
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 24rpx;
  padding-bottom: 48rpx;
}

.stats-row {
  display: flex;
  gap: 24rpx;
  margin-bottom: 24rpx;
}

.stat-card {
  flex: 1;
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  text-align: center;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.stat-value {
  display: block;
  font-size: 40rpx;
  font-weight: 600;
  color: #1890ff;
  margin-bottom: 8rpx;
}

.stat-label {
  font-size: 24rpx;
  color: #666;
}

.section {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.section-title {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: #333;
  margin-bottom: 24rpx;
}

.grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24rpx;
}

.grid-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16rpx 0;
}

.grid-icon {
  font-size: 48rpx;
  margin-bottom: 12rpx;
}

.grid-text {
  font-size: 24rpx;
  color: #333;
}

.loading-wrap,
.empty-wrap {
  padding: 48rpx;
  text-align: center;
}

.loading-text,
.empty-text {
  font-size: 28rpx;
  color: #999;
}

.alert-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.alert-card {
  background: #fafafa;
  border-radius: 12rpx;
  padding: 20rpx;
  border-left: 6rpx solid #ff4d4f;
}

.alert-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.alert-row:last-child {
  margin-bottom: 0;
}

.alert-label {
  font-size: 26rpx;
  color: #666;
}

.alert-value {
  font-size: 26rpx;
  color: #333;
}

.alert-value.warn {
  color: #ff4d4f;
  font-weight: 500;
}
</style>
