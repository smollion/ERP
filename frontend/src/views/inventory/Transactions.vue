<template>
  <div>
    <a-table
      :dataSource="tableData"
      :columns="columns"
      :loading="loading"
      :pagination="pagination"
      @change="onTableChange"
      rowKey="id"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'tx_type'">
          <a-tag :color="txTypeColorMap[record.tx_type] || 'default'">
            {{ txTypeLabelMap[record.tx_type] || record.tx_type }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'quantity'">
          <span :style="{ color: (record.quantity ?? 0) >= 0 ? 'green' : 'red' }">
            {{ record.quantity }}
          </span>
        </template>
      </template>
    </a-table>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { listTransactions } from '../../api/inventory'

const txTypeColorMap: Record<string, string> = {
  stock_in: 'green',
  requisition: 'orange',
  shipping: 'red',
}
const txTypeLabelMap: Record<string, string> = {
  stock_in: '入库',
  requisition: '领料',
  shipping: '发货',
}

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
  { title: '物料', dataIndex: 'material_name', key: 'material_name', width: 150 },
  { title: '仓库', dataIndex: 'warehouse_name', key: 'warehouse_name', width: 150 },
  { title: '类型', dataIndex: 'tx_type', key: 'tx_type', width: 100 },
  { title: '数量', dataIndex: 'quantity', key: 'quantity', width: 100 },
  { title: '关联单号', dataIndex: 'ref_order_no', key: 'ref_order_no', width: 150 },
  { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
]

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listTransactions({
      page: pagination.current,
      page_size: pagination.pageSize,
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
