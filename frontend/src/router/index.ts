import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/auth/Login.vue'),
    meta: { public: true },
  },
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/dashboard/Index.vue'),
        meta: { title: '首页看板' },
      },
      {
        path: 'materials',
        name: 'Materials',
        component: () => import('../views/master-data/Materials.vue'),
        meta: { title: '物料管理' },
      },
      {
        path: 'suppliers',
        name: 'Suppliers',
        component: () => import('../views/master-data/Suppliers.vue'),
        meta: { title: '供应商管理' },
      },
      {
        path: 'customers',
        name: 'Customers',
        component: () => import('../views/master-data/Customers.vue'),
        meta: { title: '客户管理' },
      },
      {
        path: 'warehouses',
        name: 'Warehouses',
        component: () => import('../views/master-data/Warehouses.vue'),
        meta: { title: '仓库管理' },
      },
      {
        path: 'bom',
        name: 'BOM',
        component: () => import('../views/bom/Index.vue'),
        meta: { title: 'BOM管理' },
      },
      {
        path: 'purchase-orders',
        name: 'PurchaseOrders',
        component: () => import('../views/purchase/Orders.vue'),
        meta: { title: '采购订单' },
      },
      {
        path: 'stock-in',
        name: 'StockIn',
        component: () => import('../views/purchase/StockIn.vue'),
        meta: { title: '采购入库' },
      },
      {
        path: 'production-orders',
        name: 'ProductionOrders',
        component: () => import('../views/production/Orders.vue'),
        meta: { title: '生产工单' },
      },
      {
        path: 'requisitions',
        name: 'Requisitions',
        component: () => import('../views/production/Requisitions.vue'),
        meta: { title: '生产领料' },
      },
      {
        path: 'inventory',
        name: 'Inventory',
        component: () => import('../views/inventory/Index.vue'),
        meta: { title: '库存查询' },
      },
      {
        path: 'transactions',
        name: 'Transactions',
        component: () => import('../views/inventory/Transactions.vue'),
        meta: { title: '库存流水' },
      },
      {
        path: 'shipping',
        name: 'Shipping',
        component: () => import('../views/shipping/Index.vue'),
        meta: { title: '发货管理' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (!to.meta.public && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
