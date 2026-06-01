<template>
  <a-layout class="main-layout">
    <!-- Desktop Sidebar -->
    <a-layout-sider
      v-if="!isMobile"
      v-model:collapsed="collapsed"
      :trigger="null"
      collapsible
      breakpoint="lg"
      :width="220"
      :collapsed-width="64"
      class="sider"
    >
      <div class="logo">
        <span v-if="!collapsed">ERP 进销存</span>
        <span v-else>ERP</span>
      </div>
      <a-menu
        v-model:selectedKeys="selectedKeys"
        theme="dark"
        mode="inline"
        @click="onMenuClick"
      >
        <a-menu-item key="/dashboard">
          <DashboardOutlined /><span>首页看板</span>
        </a-menu-item>
        <a-sub-menu key="masterData">
          <template #title><DatabaseOutlined /><span>主数据</span></template>
          <a-menu-item key="/materials">物料管理</a-menu-item>
          <a-menu-item key="/suppliers">供应商</a-menu-item>
          <a-menu-item key="/customers">客户</a-menu-item>
          <a-menu-item key="/warehouses">仓库</a-menu-item>
        </a-sub-menu>
        <a-menu-item key="/bom">
          <ApartmentOutlined /><span>BOM管理</span>
        </a-menu-item>
        <a-sub-menu key="purchase">
          <template #title><ShoppingCartOutlined /><span>采购入库</span></template>
          <a-menu-item key="/purchase-orders">采购订单</a-menu-item>
          <a-menu-item key="/stock-in">入库单</a-menu-item>
        </a-sub-menu>
        <a-sub-menu key="production">
          <template #title><ToolOutlined /><span>生产领料</span></template>
          <a-menu-item key="/production-orders">生产工单</a-menu-item>
          <a-menu-item key="/requisitions">领料单</a-menu-item>
        </a-sub-menu>
        <a-sub-menu key="inventoryMenu">
          <template #title><InboxOutlined /><span>库存管理</span></template>
          <a-menu-item key="/inventory">库存查询</a-menu-item>
          <a-menu-item key="/transactions">库存流水</a-menu-item>
        </a-sub-menu>
        <a-menu-item key="/shipping">
          <SendOutlined /><span>发货管理</span>
        </a-menu-item>
      </a-menu>
    </a-layout-sider>

    <a-layout>
      <!-- Desktop Header -->
      <a-layout-header v-if="!isMobile" class="header">
        <div class="header-left">
          <MenuFoldOutlined v-if="!collapsed" class="trigger" @click="collapsed = true" />
          <MenuUnfoldOutlined v-else class="trigger" @click="collapsed = false" />
          <a-breadcrumb class="breadcrumb">
            <a-breadcrumb-item>{{ currentTitle }}</a-breadcrumb-item>
          </a-breadcrumb>
        </div>
        <div class="header-right">
          <a-dropdown>
            <span class="user-info">
              <UserOutlined /> {{ userStore.userInfo?.real_name || userStore.userInfo?.username }}
            </span>
            <template #overlay>
              <a-menu @click="onUserMenuClick">
                <a-menu-item key="logout">退出登录</a-menu-item>
              </a-menu>
            </template>
          </a-dropdown>
        </div>
      </a-layout-header>

      <!-- Mobile Header -->
      <a-layout-header v-if="isMobile" class="mobile-header">
        <a-dropdown>
          <MenuOutlined class="mobile-menu-icon" />
          <template #overlay>
            <a-menu @click="onMenuClick">
              <a-menu-item key="/materials">物料管理</a-menu-item>
              <a-menu-item key="/suppliers">供应商</a-menu-item>
              <a-menu-item key="/customers">客户</a-menu-item>
              <a-menu-item key="/warehouses">仓库</a-menu-item>
              <a-menu-item key="/bom">BOM管理</a-menu-item>
              <a-menu-item key="/purchase-orders">采购订单</a-menu-item>
              <a-menu-item key="/stock-in">入库单</a-menu-item>
              <a-menu-item key="/production-orders">生产工单</a-menu-item>
              <a-menu-item key="/requisitions">领料单</a-menu-item>
              <a-menu-item key="/transactions">库存流水</a-menu-item>
            </a-menu>
          </template>
        </a-dropdown>
        <span class="mobile-title">{{ currentTitle }}</span>
        <a-dropdown>
          <UserOutlined class="mobile-menu-icon" />
          <template #overlay>
            <a-menu @click="onUserMenuClick">
              <a-menu-item key="logout">退出登录</a-menu-item>
            </a-menu>
          </template>
        </a-dropdown>
      </a-layout-header>

      <!-- Content -->
      <a-layout-content class="content" :class="{ 'mobile-content': isMobile }">
        <router-view />
      </a-layout-content>

      <!-- Mobile Bottom Tab Bar -->
      <div v-if="isMobile" class="mobile-tabbar">
        <div
          v-for="tab in mobileTabs"
          :key="tab.path"
          class="tab-item"
          :class="{ active: route.path === tab.path }"
          @click="router.push(tab.path)"
        >
          <component :is="tab.icon" />
          <span>{{ tab.label }}</span>
        </div>
      </div>
    </a-layout>
  </a-layout>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import {
  DashboardOutlined,
  DatabaseOutlined,
  ApartmentOutlined,
  ShoppingCartOutlined,
  ToolOutlined,
  InboxOutlined,
  SendOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  UserOutlined,
  MenuOutlined,
} from '@ant-design/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const collapsed = ref(false)
const isMobile = ref(window.innerWidth < 768)
const selectedKeys = ref<string[]>([route.path])

const mobileTabs = [
  { path: '/dashboard', label: '看板', icon: DashboardOutlined },
  { path: '/inventory', label: '库存', icon: InboxOutlined },
  { path: '/purchase-orders', label: '采购', icon: ShoppingCartOutlined },
  { path: '/shipping', label: '发货', icon: SendOutlined },
]

const currentTitle = computed(() => {
  return (route.meta?.title as string) || 'ERP 进销存'
})

watch(() => route.path, (path) => {
  selectedKeys.value = [path]
})

function onMenuClick({ key }: { key: string }) {
  router.push(key)
}

function onUserMenuClick({ key }: { key: string }) {
  if (key === 'logout') {
    userStore.clearToken()
    router.push('/login')
  }
}

function handleResize() {
  isMobile.value = window.innerWidth < 768
}

onMounted(() => {
  userStore.fetchUser()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.main-layout {
  min-height: 100vh;
}

.sider {
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.08);
}

.logo {
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.08);
  margin: 8px;
  border-radius: 6px;
}

.header {
  background: #fff;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  height: 48px;
  line-height: 48px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.trigger {
  font-size: 18px;
  cursor: pointer;
  padding: 4px;
}

.trigger:hover {
  color: #1890ff;
}

.breadcrumb {
  font-size: 14px;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
}

.content {
  margin: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  min-height: calc(100vh - 80px);
}

.mobile-content {
  margin: 8px;
  padding: 12px;
  min-height: calc(100vh - 160px);
  margin-bottom: 60px;
}

/* Mobile Header */
.mobile-header {
  background: #fff;
  padding: 0 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  height: 48px;
  line-height: 48px;
}

.mobile-title {
  font-size: 16px;
  font-weight: 500;
}

.mobile-menu-icon {
  font-size: 20px;
  cursor: pointer;
  padding: 8px;
}

/* Mobile Bottom Tab Bar */
.mobile-tabbar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: #fff;
  border-top: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 100;
  padding-bottom: env(safe-area-inset-bottom, 0);
}

.tab-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  font-size: 11px;
  color: #999;
  cursor: pointer;
  padding: 4px 12px;
}

.tab-item.active {
  color: #1890ff;
}

.tab-item :deep(.anticon) {
  font-size: 20px;
}
</style>
