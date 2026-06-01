<template>
  <div class="dashboard">
    <a-row :gutter="[16, 16]">
      <a-col :xs="24" :sm="8">
        <a-card class="stat-card">
          <a-statistic title="原材料种类数" :value="summary.total_raw_materials_count" />
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="8">
        <a-card class="stat-card">
          <a-statistic title="成品种类数" :value="summary.total_finished_goods_count" />
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="8">
        <a-card class="stat-card">
          <a-statistic title="库存预警数" :value="summary.low_stock_alerts.length" />
        </a-card>
      </a-col>
    </a-row>

    <a-card title="库存预警" class="alerts-card">
      <a-table
        :columns="columns"
        :data-source="summary.low_stock_alerts"
        :loading="loading"
        :pagination="false"
        :row-key="(record: any) => `${record.material_id}-${record.warehouse_id}`"
        size="middle"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'quantity'">
            <a-tag color="red">{{ record.quantity }}</a-tag>
          </template>
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { getInventorySummary } from '../../api/inventory'

interface LowStockAlert {
  material_id: number
  material_code: string
  material_name: string
  quantity: number
  min_stock: number
  warehouse_id: number
  warehouse_name?: string
}

interface InventorySummary {
  total_raw_materials_count: number
  total_finished_goods_count: number
  low_stock_alerts: LowStockAlert[]
}

const summary = reactive<InventorySummary>({
  total_raw_materials_count: 0,
  total_finished_goods_count: 0,
  low_stock_alerts: [],
})

const loading = ref(false)

const columns = [
  { title: '物料编码', dataIndex: 'material_code', key: 'material_code' },
  { title: '物料名称', dataIndex: 'material_name', key: 'material_name' },
  { title: '当前库存', dataIndex: 'quantity', key: 'quantity' },
  { title: '安全库存', dataIndex: 'min_stock', key: 'min_stock' },
  { title: '仓库', dataIndex: 'warehouse_name', key: 'warehouse_name' },
]

onMounted(async () => {
  loading.value = true
  try {
    const data: InventorySummary = await getInventorySummary()
    summary.total_raw_materials_count = data.total_raw_materials_count ?? 0
    summary.total_finished_goods_count = data.total_finished_goods_count ?? 0
    summary.low_stock_alerts = data.low_stock_alerts ?? []
  } catch {
    summary.low_stock_alerts = []
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.stat-card {
  border-radius: 8px;
}

.alerts-card {
  border-radius: 8px;
}
</style>
