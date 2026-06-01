<template>
  <view class="page">
    <scroll-view
      scroll-y
      class="scroll-area"
      :refresher-enabled="true"
      :refresher-triggered="refreshing"
      @refresherrefresh="handleRefresh"
      @scrolltolower="loadMore"
    >
      <view v-if="loading && !list.length" class="loading-wrap">
        <text class="loading-text">加载中...</text>
      </view>
      <view v-else-if="!list.length" class="empty-wrap">
        <text class="empty-text">暂无发货单</text>
      </view>
      <view v-else class="card-list">
        <view v-for="item in list" :key="item.id" class="card">
          <view class="card-row">
            <text class="label">订单号</text>
            <text class="value">{{ item.order_no || '-' }}</text>
          </view>
          <view class="card-row">
            <text class="label">客户</text>
            <text class="value">{{ item.customer_name || '-' }}</text>
          </view>
          <view class="card-row">
            <text class="label">仓库</text>
            <text class="value">{{ item.warehouse_name || '-' }}</text>
          </view>
          <view class="card-row">
            <text class="label">状态</text>
            <view class="status-tag" :class="statusClass(item.status)">
              {{ statusText(item.status) }}
            </view>
          </view>
          <view class="card-row">
            <text class="label">创建时间</text>
            <text class="value">{{ item.created_at || '-' }}</text>
          </view>
          <view v-if="item.status === 'draft'" class="card-actions">
            <button class="btn-primary" size="mini" @click="handleConfirm(item.id)">确认发货</button>
          </view>
        </view>
      </view>
      <view v-if="loading && list.length" class="load-more">
        <text class="load-more-text">加载中...</text>
      </view>
      <view v-else-if="hasMore && list.length" class="load-more">
        <text class="load-more-text">上拉加载更多</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { listShippingOrders, confirmShippingOrder } from '../../api/shipping'

const list = ref<any[]>([])
const loading = ref(false)
const refreshing = ref(false)
const page = ref(1)
const pageSize = 20
const total = ref(0)

const hasMore = computed(() => list.value.length < total.value)

function statusClass(status: string) {
  const map: Record<string, string> = {
    draft: 'tag-blue',
    confirmed: 'tag-green',
    shipped: 'tag-cyan',
  }
  return map[status] || 'tag-default'
}

function statusText(status: string) {
  const map: Record<string, string> = {
    draft: '草稿',
    confirmed: '已确认',
    shipped: '已发货',
  }
  return map[status] || status || '-'
}

function fetchList(isRefresh = false) {
  if (isRefresh) {
    page.value = 1
    refreshing.value = true
  } else if (loading.value) return
  else loading.value = true

  listShippingOrders({ page: page.value, page_size: pageSize })
    .then((res: any) => {
      const items = res?.items ?? res?.data ?? (Array.isArray(res) ? res : [])
      total.value = res?.total ?? items.length
      if (isRefresh) list.value = items
      else list.value = page.value === 1 ? items : [...list.value, ...items]
    })
    .catch(() => {
      if (isRefresh) list.value = []
    })
    .finally(() => {
      loading.value = false
      refreshing.value = false
      uni.stopPullDownRefresh?.()
    })
}

function loadMore() {
  if (!hasMore.value || loading.value) return
  page.value++
  fetchList()
}

function handleRefresh() {
  fetchList(true)
}

onPullDownRefresh(handleRefresh)

function handleConfirm(id: number) {
  uni.showLoading({ title: '处理中...' })
  confirmShippingOrder(id)
    .then(() => {
      uni.showToast({ title: '确认成功' })
      fetchList(true)
    })
    .catch(() => {})
    .finally(() => uni.hideLoading())
}

onShow(() => fetchList(true))
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 24rpx;
}

.scroll-area {
  height: 100vh;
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

.tag-green {
  background: #f6ffed;
  color: #52c41a;
}

.tag-cyan {
  background: #e6fffb;
  color: #13c2c2;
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
