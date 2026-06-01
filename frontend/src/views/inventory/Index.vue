<template>
  <div>
    <a-row :gutter="16" style="margin-bottom: 16px">
      <a-col>
        <a-radio-group v-model:value="category" @change="fetchList">
          <a-radio-button value="">全部</a-radio-button>
          <a-radio-button value="raw_material">原材料</a-radio-button>
          <a-radio-button value="finished_good">成品</a-radio-button>
        </a-radio-group>
      </a-col>
      <a-col :flex="1">
        <a-input v-model:value="keyword" placeholder="搜索物料编码/名称" allow-clear @press-enter="fetchList" />
      </a-col>
      <a-col><a-button type="primary" @click="fetchList">搜索</a-button></a-col>
    </a-row>
    <a-table
      :dataSource="tableData"
      :columns="columns"
      :loading="loading"
      :pagination="pagination"
      @change="onTableChange"
      rowKey="id"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'category'">
          <a-tag :color="record.material_category === 'raw_material' ? 'blue' : 'green'">
            {{ record.material_category === 'raw_material' ? '原材料' : '成品' }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'quantity'">
          <span :style="{ color: isLowStock(record) ? 'red' : undefined }">
            {{ record.quantity }}
          </span>
        </template>
      </template>
    </a-table>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { listInventory } from '../../api/inventory'

const category = ref('')
const keyword = ref('')
const tableData = ref<any[]>([])
const loading = ref(false)

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '物料编码', dataIndex: 'material_code', key: 'material_code', width: 120 },
  { title: '物料名称', dataIndex: 'material_name', key: 'material_name', width: 150 },
  { title: '类型', dataIndex: 'material_category', key: 'category', width: 100 },
  { title: '仓库', dataIndex: 'warehouse_name', key: 'warehouse_name', width: 150 },
  { title: '库存数量', dataIndex: 'quantity', key: 'quantity', width: 100 },
  { title: '更新时间', dataIndex: 'updated_at', key: 'updated_at', width: 180 },
]

const LOW_STOCK_THRESHOLD = 10

function isLowStock(record: any): boolean {
  const qty = record.quantity ?? 0
  return qty <= LOW_STOCK_THRESHOLD && qty >= 0
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listInventory({
      page: pagination.current,
      page_size: pagination.pageSize,
      category: category.value || undefined,
      keyword: keyword.value || undefined,
    })
    tableData.value = res.items || []
    pagination.total = res.total || 0
  } finally {
    loading.value = false
  }
}

function onTableChange(pag: { current?: number; pageSize?: number }) {
  if (pag.current) pagination.current = pag.current
  if (pag.pageSize) {
    pagination.pageSize = pag.pageSize
    pagination.current = 1
  }
  fetchList()
}

onMounted(fetchList)
</script>
