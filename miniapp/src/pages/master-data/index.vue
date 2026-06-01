<template>
  <view class="page">
    <!-- Navigation grid -->
    <view v-if="currentSection === null" class="nav-grid">
      <view class="nav-card" @click="showSection('material')">
        <view class="nav-icon">📦</view>
        <text class="nav-text">物料管理</text>
      </view>
      <view class="nav-card" @click="showSection('supplier')">
        <view class="nav-icon">🏭</view>
        <text class="nav-text">供应商</text>
      </view>
      <view class="nav-card" @click="showSection('customer')">
        <view class="nav-icon">👤</view>
        <text class="nav-text">客户</text>
      </view>
      <view class="nav-card" @click="showSection('warehouse')">
        <view class="nav-icon">🏪</view>
        <text class="nav-text">仓库</text>
      </view>
    </view>

    <!-- List section (inline, v-if switch) -->
    <view v-else class="list-section">
      <view class="section-header">
        <text class="back-btn" @click="backToNav">← 返回</text>
        <text class="section-title">{{ sectionTitle }}</text>
      </view>
      <view class="search-wrap">
        <input
          v-model="searchKeyword"
          class="search-input"
          placeholder="搜索..."
          placeholder-class="search-placeholder"
          @confirm="onSearch"
        />
      </view>
      <scroll-view
        scroll-y
        class="scroll-area"
        :refresher-enabled="true"
        :refresher-triggered="refreshing"
        @refresherrefresh="handleRefresh"
      >
        <view v-if="loading && !sectionList.length" class="loading-wrap">
          <text class="loading-text">加载中...</text>
        </view>
        <view v-else-if="!sectionList.length" class="empty-wrap">
          <text class="empty-text">暂无数据</text>
        </view>
        <view v-else class="card-list">
          <view v-for="item in sectionList" :key="item.id" class="card">
            <view v-if="currentSection === 'material'" class="card-content">
              <text class="card-title">{{ item.name || item.material_name || item.code || '-' }}</text>
              <text class="card-sub">{{ item.code || item.material_code || '' }}</text>
            </view>
            <view v-else-if="currentSection === 'supplier'" class="card-content">
              <text class="card-title">{{ item.name || item.supplier_name || '-' }}</text>
              <text class="card-sub">{{ item.contact || item.phone || '' }}</text>
            </view>
            <view v-else-if="currentSection === 'customer'" class="card-content">
              <text class="card-title">{{ item.name || item.customer_name || '-' }}</text>
              <text class="card-sub">{{ item.contact || item.phone || '' }}</text>
            </view>
            <view v-else-if="currentSection === 'warehouse'" class="card-content">
              <text class="card-title">{{ item.name || item.warehouse_name || '-' }}</text>
              <text class="card-sub">{{ item.address || item.code || '' }}</text>
            </view>
          </view>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { materialApi, supplierApi, customerApi, warehouseApi } from '../../api/masterData'

type SectionType = 'material' | 'supplier' | 'customer' | 'warehouse' | null

const currentSection = ref<SectionType>(null)
const sectionList = ref<any[]>([])
const loading = ref(false)
const refreshing = ref(false)
const searchKeyword = ref('')

const sectionTitle = computed(() => {
  const map: Record<string, string> = {
    material: '物料管理',
    supplier: '供应商',
    customer: '客户',
    warehouse: '仓库',
  }
  return map[currentSection.value || ''] || ''
})

const apiMap: Record<string, { list: (p?: any) => Promise<any> }> = {
  material: materialApi,
  supplier: supplierApi,
  customer: customerApi,
  warehouse: warehouseApi,
}

function showSection(section: SectionType) {
  currentSection.value = section
  searchKeyword.value = ''
  fetchSectionList(true)
}

function backToNav() {
  currentSection.value = null
  sectionList.value = []
}

function fetchSectionList(isRefresh = false) {
  if (!currentSection.value) return
  if (isRefresh) refreshing.value = true
  else loading.value = true

  const api = apiMap[currentSection.value]
  const params: any = {}
  if (searchKeyword.value) params.search = searchKeyword.value

  api
    .list(params)
    .then((res: any) => {
      const items = res?.items ?? res?.data ?? (Array.isArray(res) ? res : [])
      sectionList.value = items
    })
    .catch(() => {
      sectionList.value = []
    })
    .finally(() => {
      loading.value = false
      refreshing.value = false
      uni.stopPullDownRefresh?.()
    })
}

function onSearch() {
  fetchSectionList(true)
}

function handleRefresh() {
  if (!currentSection.value) {
    uni.stopPullDownRefresh?.()
    return
  }
  fetchSectionList(true)
}

onPullDownRefresh(handleRefresh)

watch(currentSection, (val) => {
  if (val) fetchSectionList(true)
})

onShow(() => {
  if (currentSection.value) fetchSectionList(true)
})
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 24rpx;
}

.nav-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24rpx;
}

.nav-card {
  background: #fff;
  border-radius: 16rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
  padding: 48rpx 24rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.nav-icon {
  font-size: 64rpx;
  margin-bottom: 16rpx;
}

.nav-text {
  font-size: 30rpx;
  font-weight: 500;
  color: #333;
}

.list-section {
  min-height: 100vh;
}

.section-header {
  display: flex;
  align-items: center;
  margin-bottom: 24rpx;
}

.back-btn {
  font-size: 28rpx;
  color: #1890ff;
  margin-right: 24rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
}

.search-wrap {
  margin-bottom: 24rpx;
}

.search-input {
  background: #fff;
  border-radius: 12rpx;
  padding: 20rpx 24rpx;
  font-size: 28rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.search-placeholder {
  color: #999;
}

.scroll-area {
  height: calc(100vh - 220rpx);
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

.card-content {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.card-title {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
}

.card-sub {
  font-size: 24rpx;
  color: #999;
}
</style>
