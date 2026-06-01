<template>
  <view class="page">
    <scroll-view
      scroll-y
      class="scroll-area"
      :refresher-enabled="true"
      :refresher-triggered="refreshing"
      @refresherrefresh="handleRefresh"
    >
      <view v-if="loading && !list.length" class="loading-wrap">
        <text class="loading-text">加载中...</text>
      </view>
      <view v-else-if="!list.length" class="empty-wrap">
        <text class="empty-text">暂无BOM</text>
      </view>
      <view v-else class="card-list">
        <view
          v-for="item in list"
          :key="item.id"
          class="card"
          :class="{ expanded: expandedId === item.id }"
          @click="toggleExpand(item.id)"
        >
          <view class="card-header">
            <view class="card-row">
              <text class="label">成品物料</text>
              <text class="value material-name">{{ item.material_name || item.name || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">版本</text>
              <text class="value">{{ item.version || '-' }}</text>
            </view>
            <view class="card-row">
              <text class="label">状态</text>
              <view class="status-tag" :class="item.status === 'active' ? 'tag-green' : 'tag-red'">
                {{ item.status === 'active' ? '生效' : '失效' }}
              </view>
            </view>
            <view class="card-row">
              <text class="label">明细数量</text>
              <text class="value">{{ item.detail_count ?? item.details?.length ?? 0 }}</text>
            </view>
          </view>
          <view v-if="expandedId === item.id" class="card-detail">
            <text class="detail-title">BOM明细</text>
            <view v-if="!item.details?.length" class="detail-empty">
              <text>暂无明细</text>
            </view>
            <view v-else class="detail-list">
              <view v-for="(d, i) in item.details" :key="i" class="detail-item">
                <text class="detail-material">{{ d.material_name || d.child_name || d.name || '-' }}</text>
                <text class="detail-qty">× {{ d.quantity ?? d.qty ?? '-' }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { listBom, getBom } from '../../api/bom'

const list = ref<any[]>([])
const loading = ref(false)
const refreshing = ref(false)
const expandedId = ref<number | null>(null)

function toggleExpand(id: number) {
  if (expandedId.value === id) {
    expandedId.value = null
    return
  }
  const item = list.value.find((x) => x.id === id)
  if (item && (!item.details || !item.details.length) && item.id) {
    getBom(item.id).then((res: any) => {
      const details = res?.details ?? res?.items ?? []
      item.details = details
      expandedId.value = id
    })
  } else {
    expandedId.value = id
  }
}

function fetchList(isRefresh = false) {
  if (isRefresh) refreshing.value = true
  else loading.value = true

  listBom()
    .then((res: any) => {
      const items = res?.items ?? res?.data ?? (Array.isArray(res) ? res : [])
      list.value = items
    })
    .catch(() => {
      list.value = []
    })
    .finally(() => {
      loading.value = false
      refreshing.value = false
      uni.stopPullDownRefresh?.()
    })
}

function handleRefresh() {
  fetchList(true)
}

onPullDownRefresh(handleRefresh)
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

.card-header .card-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
  font-size: 28rpx;
}

.card-header .card-row:last-child {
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

.material-name {
  font-weight: 500;
  color: #1890ff;
}

.status-tag {
  padding: 4rpx 16rpx;
  border-radius: 8rpx;
  font-size: 24rpx;
}

.tag-green {
  background: #f6ffed;
  color: #52c41a;
}

.tag-red {
  background: #fff2f0;
  color: #ff4d4f;
}

.card-detail {
  margin-top: 24rpx;
  padding-top: 24rpx;
  border-top: 1rpx solid #f0f0f0;
}

.detail-title {
  display: block;
  font-size: 26rpx;
  color: #666;
  margin-bottom: 16rpx;
}

.detail-empty {
  padding: 16rpx 0;
  text-align: center;
  font-size: 26rpx;
  color: #999;
}

.detail-list {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12rpx 16rpx;
  background: #fafafa;
  border-radius: 8rpx;
  font-size: 26rpx;
}

.detail-material {
  color: #333;
}

.detail-qty {
  color: #1890ff;
  font-weight: 500;
}
</style>
