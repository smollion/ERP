<template>
  <view class="page">
    <view class="tabs">
      <view
        v-for="(tab, idx) in tabs"
        :key="idx"
        class="tab-item"
        :class="{ active: currentTab === idx }"
        @click="switchTab(idx)"
      >
        <text class="tab-text">{{ tab }}</text>
      </view>
    </view>

    <scroll-view
      scroll-y
      class="scroll-area"
      :refresher-enabled="true"
      :refresher-triggered="refreshing"
      @refresherrefresh="handleRefresh"
      @scrolltolower="loadMore"
    >
      <!-- Tab 1: 生产工单 -->
      <view v-if="currentTab === 0">
        <view v-if="loading && !productionList.length" class="loading-wrap">
          <text class="loading-text">加载中...</text>
        </view>
        <view v-else-if="!productionList.length" class="empty-wrap">
          <text class="empty-text">暂无生产工单</text>
        </view>
        <view v-else class="card-list">
          <view v-for="item in productionList" :key="item.id" class="card">
            <view class="card-row">
              <text class="label">工单号</text>
              <text class="value">{{ item.order_no || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">物料</text>
              <text class="value">{{ item.material_name || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">计划数量</text>
              <text class="value">{{ item.planned_qty ?? '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">完成数量</text>
              <text class="value">{{ item.completed_qty ?? '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">状态</text>
              <view class="status-tag" :class="prodStatusClass(item.status)">
                {{ prodStatusText(item.status) }}
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Tab 2: 领料单 -->
      <view v-if="currentTab === 1">
        <view v-if="loading && !requisitionList.length" class="loading-wrap">
          <text class="loading-text">加载中...</text>
        </view>
        <view v-else-if="!requisitionList.length" class="empty-wrap">
          <text class="empty-text">暂无领料单</text>
        </view>
        <view v-else class="card-list">
          <view v-for="item in requisitionList" :key="item.id" class="card">
            <view class="card-row">
              <text class="label">领料单号</text>
              <text class="value">{{ item.order_no || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">仓库</text>
              <text class="value">{{ item.warehouse_name || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">状态</text>
              <view class="status-tag" :class="reqStatusClass(item.status)">
                {{ reqStatusText(item.status) }}
              </view>
            </view>
            <view v-if="item.status === 'draft'" class="card-actions">
              <button class="btn-primary" size="mini" @click="handleConfirmRequisition(item.id)">确认领料</button>
            </view>
          </view>
        </view>
      </view>

      <view v-if="loading && (productionList.length || requisitionList.length)" class="load-more">
        <text class="load-more-text">加载中...</text>
      </view>
      <view v-else-if="hasMore && (productionList.length || requisitionList.length)" class="load-more">
        <text class="load-more-text">上拉加载更多</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { listProductionOrders, listRequisitions, confirmRequisition } from '../../api/production'

const tabs = ['生产工单', '领料单']
const currentTab = ref(0)
const productionList = ref<any[]>([])
const requisitionList = ref<any[]>([])
const loading = ref(false)
const refreshing = ref(false)
const page = ref(1)
const pageSize = 20
const prodTotal = ref(0)
const reqTotal = ref(0)

const hasMore = computed(() => {
  if (currentTab.value === 0) return productionList.value.length < prodTotal.value
  return requisitionList.value.length < reqTotal.value
})

function prodStatusClass(status: string) {
  const map: Record<string, string> = {
    pending: 'tag-blue',
    in_progress: 'tag-orange',
    completed: 'tag-green',
    cancelled: 'tag-red',
  }
  return map[status] || 'tag-default'
}

function prodStatusText(status: string) {
  const map: Record<string, string> = {
    pending: '待生产',
    in_progress: '生产中',
    completed: '已完成',
    cancelled: '已取消',
  }
  return map[status] || status || '-'
}

function reqStatusClass(status: string) {
  return status === 'draft' ? 'tag-blue' : 'tag-green'
}

function reqStatusText(status: string) {
  return status === 'draft' ? '草稿' : '已确认'
}

function fetchProduction(isRefresh = false) {
  if (isRefresh) page.value = 1
  else if (loading.value) return
  loading.value = true

  listProductionOrders({ page: page.value, page_size: pageSize })
    .then((res: any) => {
      const items = res?.items ?? res?.data ?? (Array.isArray(res) ? res : [])
      prodTotal.value = res?.total ?? items.length
      if (isRefresh) productionList.value = items
      else productionList.value = page.value === 1 ? items : [...productionList.value, ...items]
    })
    .catch(() => {
      if (isRefresh) productionList.value = []
    })
    .finally(() => {
      loading.value = false
      refreshing.value = false
      uni.stopPullDownRefresh?.()
    })
}

function fetchRequisitions(isRefresh = false) {
  if (isRefresh) page.value = 1
  else if (loading.value) return
  loading.value = true

  listRequisitions({ page: page.value, page_size: pageSize })
    .then((res: any) => {
      const items = res?.items ?? res?.data ?? (Array.isArray(res) ? res : [])
      reqTotal.value = res?.total ?? items.length
      if (isRefresh) requisitionList.value = items
      else requisitionList.value = page.value === 1 ? items : [...requisitionList.value, ...items]
    })
    .catch(() => {
      if (isRefresh) requisitionList.value = []
    })
    .finally(() => {
      loading.value = false
      refreshing.value = false
      uni.stopPullDownRefresh?.()
    })
}

function switchTab(idx: number) {
  currentTab.value = idx
}

function loadMore() {
  if (!hasMore.value || loading.value) return
  page.value++
  if (currentTab.value === 0) fetchProduction()
  else fetchRequisitions()
}

function handleRefresh() {
  refreshing.value = true
  if (currentTab.value === 0) fetchProduction(true)
  else fetchRequisitions(true)
}

onPullDownRefresh(handleRefresh)

function handleConfirmRequisition(id: number) {
  uni.showLoading({ title: '处理中...' })
  confirmRequisition(id)
    .then(() => {
      uni.showToast({ title: '确认成功' })
      fetchRequisitions(true)
    })
    .catch(() => {})
    .finally(() => uni.hideLoading())
}

function loadCurrentTab() {
  if (currentTab.value === 0) fetchProduction(true)
  else fetchRequisitions(true)
}

watch(currentTab, () => loadCurrentTab())

onShow(() => loadCurrentTab())
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 24rpx;
}

.tabs {
  display: flex;
  background: #fff;
  border-radius: 16rpx;
  padding: 8rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.tab-item {
  flex: 1;
  text-align: center;
  padding: 20rpx 0;
  border-radius: 12rpx;
  transition: all 0.2s;
}

.tab-item.active {
  background: #1890ff;
}

.tab-text {
  font-size: 28rpx;
  color: #666;
}

.tab-item.active .tab-text {
  color: #fff;
  font-weight: 500;
}

.scroll-area {
  height: calc(100vh - 140rpx);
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

.card-list {
  padding-bottom: 32rpx;
}

.card {
  background: #fff;
  border-radius: 16rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
  margin-bottom: 16rpx;
  padding: 24rpx;
}

.card-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
  font-size: 28rpx;
}

.card-row:last-of-type {
  margin-bottom: 0;
}

.label {
  color: #666;
  flex-shrink: 0;
  margin-right: 16rpx;
}

.value {
  color: #333;
  flex: 1;
  text-align: right;
}

.status-tag {
  padding: 4rpx 16rpx;
  border-radius: 8rpx;
  font-size: 24rpx;
}

.tag-blue {
  background: #e6f7ff;
  color: #1890ff;
}

.tag-orange {
  background: #fff7e6;
  color: #fa8c16;
}

.tag-green {
  background: #f6ffed;
  color: #52c41a;
}

.tag-red {
  background: #fff2f0;
  color: #ff4d4f;
}

.tag-default {
  background: #f5f5f5;
  color: #666;
}

.card-actions {
  margin-top: 24rpx;
  padding-top: 24rpx;
  border-top: 1rpx solid #f0f0f0;
}

.btn-primary {
  background: #1890ff;
  color: #fff;
  border-radius: 8rpx;
}

.load-more {
  padding: 24rpx;
  text-align: center;
}

.load-more-text {
  font-size: 26rpx;
  color: #999;
}
</style>
