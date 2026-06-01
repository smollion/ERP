<template>
  <view class="page">
    <!-- Tab bar -->
    <view class="tab-bar">
      <view
        class="tab-item"
        :class="{ active: activeTab === 'orders' }"
        @click="switchTab('orders')"
      >
        <text>采购订单</text>
      </view>
      <view
        class="tab-item"
        :class="{ active: activeTab === 'stockin' }"
        @click="switchTab('stockin')"
      >
        <text>入库单</text>
      </view>
    </view>

    <!-- Content -->
    <scroll-view
      class="scroll-list"
      scroll-y
      :style="{ height: scrollHeight + 'px' }"
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onRefresh"
      @scrolltolower="loadMore"
    >
      <!-- Purchase Orders -->
      <view v-if="activeTab === 'orders'" class="tab-content">
        <view v-if="ordersLoading && ordersList.length === 0" class="loading-wrap">
          <text>加载中...</text>
        </view>
        <view v-else-if="ordersList.length === 0" class="empty-wrap">
          <text>暂无采购订单</text>
        </view>
        <view v-else class="card-list">
          <view v-for="item in ordersList" :key="item.id" class="card">
            <view class="card-row">
              <text class="label">订单号</text>
              <text class="value">{{ item.order_no }}</text>
            </view>
            <view class="card-row">
              <text class="label">供应商</text>
              <text class="value">{{ item.supplier_name || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">状态</text>
              <view class="tag" :class="getOrderStatusClass(item.status)">
                {{ getOrderStatusLabel(item.status) }}
              </view>
            </view>
            <view class="card-row">
              <text class="label">金额</text>
              <text class="value amount">¥{{ item.total_amount }}</text>
            </view>
            <view class="card-row">
              <text class="label">创建时间</text>
              <text class="value">{{ formatDate(item.created_at) }}</text>
            </view>
          </view>
        </view>
        <view v-if="ordersHasMore && ordersList.length > 0" class="load-more">
          <text v-if="ordersLoadingMore">加载更多...</text>
          <text v-else>上拉加载更多</text>
        </view>
      </view>

      <!-- Stock In -->
      <view v-if="activeTab === 'stockin'" class="tab-content">
        <view v-if="stockinLoading && stockinList.length === 0" class="loading-wrap">
          <text>加载中...</text>
        </view>
        <view v-else-if="stockinList.length === 0" class="empty-wrap">
          <text>暂无入库单</text>
        </view>
        <view v-else class="card-list">
          <view v-for="item in stockinList" :key="item.id" class="card">
            <view class="card-row">
              <text class="label">入库单号</text>
              <text class="value">{{ item.order_no }}</text>
            </view>
            <view class="card-row">
              <text class="label">仓库</text>
              <text class="value">{{ item.warehouse_name || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">状态</text>
              <view class="tag" :class="getStockInStatusClass(item.status)">
                {{ getStockInStatusLabel(item.status) }}
              </view>
            </view>
            <view class="card-row">
              <text class="label">创建时间</text>
              <text class="value">{{ formatDate(item.created_at) }}</text>
            </view>
            <view v-if="item.status === 'draft'" class="card-row">
              <button class="confirm-btn" @click="handleConfirmStockIn(item.id)">
                确认入库
              </button>
            </view>
          </view>
        </view>
        <view v-if="stockinHasMore && stockinList.length > 0" class="load-more">
          <text v-if="stockinLoadingMore">加载更多...</text>
          <text v-else>上拉加载更多</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { listPurchaseOrders, listStockIn, confirmStockIn } from '../../api/purchase'

const PAGE_SIZE = 20
const activeTab = ref<'orders' | 'stockin'>('orders')

// Orders
const ordersList = ref<any[]>([])
const ordersPage = ref(1)
const ordersTotal = ref(0)
const ordersLoading = ref(false)
const ordersLoadingMore = ref(false)
const ordersHasMore = computed(() => ordersList.value.length < ordersTotal.value)

// Stock In
const stockinList = ref<any[]>([])
const stockinPage = ref(1)
const stockinTotal = ref(0)
const stockinLoading = ref(false)
const stockinLoadingMore = ref(false)
const stockinHasMore = computed(() => stockinList.value.length < stockinTotal.value)

const refreshing = ref(false)
const scrollHeight = ref(500)

function getOrderStatusLabel(s: string) {
  const map: Record<string, string> = {
    pending: '待处理',
    partial: '部分入库',
    completed: '已完成',
    cancelled: '已取消',
  }
  return map[s] || s
}

function getOrderStatusClass(s: string) {
  const map: Record<string, string> = {
    pending: 'pending',
    partial: 'partial',
    completed: 'completed',
    cancelled: 'cancelled',
  }
  return map[s] || ''
}

function getStockInStatusLabel(s: string) {
  const map: Record<string, string> = {
    draft: '草稿',
    confirmed: '已确认',
  }
  return map[s] || s
}

function getStockInStatusClass(s: string) {
  const map: Record<string, string> = {
    draft: 'draft',
    confirmed: 'confirmed',
  }
  return map[s] || ''
}

function formatDate(d: string) {
  if (!d) return '-'
  const d2 = new Date(d)
  return d2.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function switchTab(tab: 'orders' | 'stockin') {
  activeTab.value = tab
  if (tab === 'orders' && ordersList.value.length === 0) {
    loadOrders(true)
  }

  if (tab === 'stockin' && stockinList.value.length === 0) {
    loadStockIn(true)
  }
}

async function loadOrders(reset = false) {
  if (reset) {
    ordersPage.value = 1
    ordersList.value = []
  }
  if (ordersLoading.value && ordersList.value.length === 0) return
  if (!reset && (ordersLoadingMore.value || !ordersHasMore.value)) return

  if (reset) {
    ordersLoading.value = true
  } else {
    ordersLoadingMore.value = true
  }

  try {
    const res: any = await listPurchaseOrders({
      page: ordersPage.value,
      page_size: PAGE_SIZE,
    })
    const items = res?.items ?? []
    ordersTotal.value = res?.total ?? 0
    if (reset) {
      ordersList.value = items
    } else {
      ordersList.value = [...ordersList.value, ...items]
    }
    ordersPage.value += 1
  } catch (e) {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    ordersLoading.value = false
    ordersLoadingMore.value = false
    refreshing.value = false
    uni.stopPullDownRefresh()
  }
}

async function loadStockIn(reset = false) {
  if (reset) {
    stockinPage.value = 1
    stockinList.value = []
  }
  if (stockinLoading.value && stockinList.value.length === 0) return
  if (!reset && (stockinLoadingMore.value || !stockinHasMore.value)) return

  if (reset) {
    stockinLoading.value = true
  } else {
    stockinLoadingMore.value = true
  }

  try {
    const res: any = await listStockIn({
      page: stockinPage.value,
      page_size: PAGE_SIZE,
    })
    const items = res?.items ?? []
    stockinTotal.value = res?.total ?? 0
    if (reset) {
      stockinList.value = items
    } else {
      stockinList.value = [...stockinList.value, ...items]
    }
    stockinPage.value += 1
  } catch (e) {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    stockinLoading.value = false
    stockinLoadingMore.value = false
    refreshing.value = false
    uni.stopPullDownRefresh()
  }
}

async function handleConfirmStockIn(id: number) {
  try {
    await confirmStockIn(id)
    uni.showToast({ title: '入库成功', icon: 'success' })
    loadStockIn(true)
  } catch (e) {
    uni.showToast({ title: '操作失败', icon: 'none' })
  }
}

function onRefresh() {
  refreshing.value = true
  if (activeTab.value === 'orders') {
    loadOrders(true)
  } else {
    loadStockIn(true)
  }
}

function loadMore() {
  if (activeTab.value === 'orders') {
    if (!ordersLoadingMore.value && ordersHasMore.value) loadOrders(false)
  } else {
    if (!stockinLoadingMore.value && stockinHasMore.value) loadStockIn(false)
  }
}

onShow(() => {
  const sys = uni.getSystemInfoSync()
  scrollHeight.value = (sys.windowHeight ?? 500) - 120
  if (activeTab.value === 'orders') {
    loadOrders(true)
  } else {
    loadStockIn(true)
  }
})

onPullDownRefresh(() => {
  onRefresh()
})
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 32rpx;
}

.tab-bar {
  display: flex;
  background: #fff;
  padding: 0 24rpx;
  margin-bottom: 16rpx;
}

.tab-item {
  flex: 1;
  padding: 28rpx 0;
  text-align: center;
  font-size: 30rpx;
  color: #666;
  position: relative;

  &.active {
    color: #1890ff;
    font-weight: 600;

    &::after {
      content: '';
      position: absolute;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 48rpx;
      height: 4rpx;
      background: #1890ff;
      border-radius: 2rpx;
    }
  }
}

.scroll-list {
  padding: 0 24rpx;
}

.tab-content {
  min-height: 400rpx;
}

.loading-wrap,
.empty-wrap {
  padding: 80rpx 0;
  text-align: center;
  color: #999;
  font-size: 28rpx;
}

.card-list {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 28rpx;
  box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.06);
}

.card-row {
  display: flex;
  align-items: center;
  margin-bottom: 16rpx;
  font-size: 28rpx;

  &:last-child {
    margin-bottom: 0;
  }
}

.label {
  width: 160rpx;
  color: #999;
  flex-shrink: 0;
}

.value {
  flex: 1;
  color: #333;

  &.amount {
    font-weight: 600;
    color: #1890ff;
  }
}

.tag {
  padding: 4rpx 16rpx;
  border-radius: 6rpx;
  font-size: 24rpx;

  &.pending {
    background: #e6f7ff;
    color: #1890ff;
  }

  &.partial {
    background: #fff7e6;
    color: #fa8c16;
  }

  &.completed {
    background: #f6ffed;
    color: #52c41a;
  }

  &.cancelled {
    background: #fff2f0;
    color: #ff4d4f;
  }

  &.draft {
    background: #e6f7ff;
    color: #1890ff;
  }

  &.confirmed {
    background: #f6ffed;
    color: #52c41a;
  }
}

.confirm-btn {
  margin-top: 16rpx;
  width: 100%;
  height: 72rpx;
  line-height: 72rpx;
  background: #1890ff;
  color: #fff;
  font-size: 28rpx;
  border-radius: 12rpx;
  border: none;
}

.confirm-btn::after {
  border: none;
}

.load-more {
  padding: 32rpx 0;
  text-align: center;
  font-size: 26rpx;
  color: #999;
}
</style>
