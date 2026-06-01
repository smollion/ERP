<template>
  <view class="page">
    <!-- Filter bar -->
    <view class="filter-bar">
      <view class="radio-group">
        <view
          v-for="opt in categoryOptions"
          :key="opt.value"
          class="radio-item"
          :class="{ active: category === opt.value }"
          @click="category = opt.value; loadList(true)"
        >
          <text>{{ opt.label }}</text>
        </view>
      </view>
      <view class="search-row">
        <input
          class="search-input"
          v-model="keyword"
          placeholder="搜索物料编码/名称"
          confirm-type="search"
          @confirm="loadList(true)"
        />
        <button class="search-btn" @click="loadList(true)">搜索</button>
      </view>
    </view>

    <!-- List -->
    <scroll-view
      class="scroll-list"
      scroll-y
      :style="{ height: scrollHeight + 'px' }"
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onRefresh"
      @scrolltolower="loadMore"
    >
      <view v-if="loading && list.length === 0" class="loading-wrap">
        <text>加载中...</text>
      </view>
      <view v-else-if="list.length === 0" class="empty-wrap">
        <text>暂无库存数据</text>
      </view>
      <view v-else class="card-list">
        <view v-for="item in list" :key="item.id" class="card">
          <view class="card-row">
            <text class="label">物料编码</text>
            <text class="value">{{ item.material_code || '-' }}</text>
          </view>
          <view class="card-row">
            <text class="label">物料名称</text>
            <text class="value">{{ item.material_name || '-' }}</text>
          </view>
          <view class="card-row">
            <text class="label">类型</text>
            <view class="tag" :class="getTypeClass(item.material_category)">
              {{ getTypeLabel(item.material_category) }}
            </view>
          </view>
          <view class="card-row">
            <text class="label">仓库名称</text>
            <text class="value">{{ item.warehouse_name || '-' }}</text>
          </view>
          <view class="card-row">
            <text class="label">库存数量</text>
            <text class="value quantity" :class="{ low: isLowStock(item) }">
              {{ item.quantity }}
            </text>
          </view>
        </view>
      </view>
      <view v-if="hasMore && list.length > 0" class="load-more">
        <text v-if="loadingMore">加载更多...</text>
        <text v-else>上拉加载更多</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { listInventory } from '../../api/inventory'

const PAGE_SIZE = 20
const categoryOptions = [
  { label: '全部', value: '' },
  { label: '原材料', value: 'raw_material' },
  { label: '成品', value: 'finished_good' },
]

const category = ref('')
const keyword = ref('')
const list = ref<any[]>([])
const page = ref(1)
const total = ref(0)
const loading = ref(false)
const loadingMore = ref(false)
const refreshing = ref(false)
const scrollHeight = ref(500)

const hasMore = computed(() => list.value.length < total.value)

function getTypeLabel(cat: string) {
  if (cat === 'raw_material') return '原材料'
  if (cat === 'finished_good') return '成品'
  return cat || '-'
}

function getTypeClass(cat: string) {
  if (cat === 'raw_material') return 'raw'
  if (cat === 'finished_good') return 'finished'
  return ''
}

function isLowStock(item: any) {
  return (item.quantity ?? 0) <= 0
}

async function loadList(reset = false) {
  if (reset) {
    page.value = 1
    list.value = []
  }
  if (loading.value && list.value.length === 0) return
  if (!reset && (loadingMore.value || !hasMore.value)) return

  if (reset) {
    loading.value = true
  } else {
    loadingMore.value = true
  }

  try {
    const res: any = await listInventory({
      page: page.value,
      page_size: PAGE_SIZE,
      category: category.value,
      keyword: keyword.value,
    })
    const items = res?.items ?? []
    total.value = res?.total ?? 0
    if (reset) {
      list.value = items
    } else {
      list.value = [...list.value, ...items]
    }
    page.value += 1
  } catch (e) {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
    loadingMore.value = false
    refreshing.value = false
    uni.stopPullDownRefresh()
  }
}

function onRefresh() {
  refreshing.value = true
  loadList(true)
}

function loadMore() {
  if (!loadingMore.value && hasMore.value) {
    loadList(false)
  }
}

onMounted(() => {
  const sys = uni.getSystemInfoSync()
  scrollHeight.value = (sys.windowHeight ?? 500) - 220
})

onShow(() => {
  loadList(true)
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

.filter-bar {
  background: #fff;
  padding: 24rpx;
  margin-bottom: 16rpx;
}

.radio-group {
  display: flex;
  gap: 24rpx;
  margin-bottom: 24rpx;
}

.radio-item {
  padding: 12rpx 28rpx;
  border-radius: 8rpx;
  background: #f0f0f0;
  font-size: 28rpx;
  color: #666;

  &.active {
    background: #1890ff;
    color: #fff;
  }
}

.search-row {
  display: flex;
  gap: 16rpx;
  align-items: center;
}

.search-input {
  flex: 1;
  height: 64rpx;
  padding: 0 24rpx;
  background: #f5f5f5;
  border-radius: 8rpx;
  font-size: 28rpx;
}

.search-btn {
  padding: 0 32rpx;
  height: 64rpx;
  line-height: 64rpx;
  background: #1890ff;
  color: #fff;
  font-size: 28rpx;
  border-radius: 8rpx;
  border: none;
}

.search-btn::after {
  border: none;
}

.scroll-list {
  padding: 0 24rpx;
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

  &.quantity {
    font-weight: 600;
    font-size: 32rpx;

    &.low {
      color: #ff4d4f;
    }
  }
}

.tag {
  padding: 4rpx 16rpx;
  border-radius: 6rpx;
  font-size: 24rpx;

  &.raw {
    background: #e6f7ff;
    color: #1890ff;
  }

  &.finished {
    background: #f6ffed;
    color: #52c41a;
  }
}

.load-more {
  padding: 32rpx 0;
  text-align: center;
  font-size: 26rpx;
  color: #999;
}
</style>
