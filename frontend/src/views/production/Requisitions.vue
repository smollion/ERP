<template>
  <div>
    <a-row :gutter="16" style="margin-bottom: 16px">
      <a-col><a-button type="primary" @click="openAddModal()">新增</a-button></a-col>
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
        <template v-if="column.key === 'status'">
          <a-tag :color="record.status === 'draft' ? 'blue' : 'green'">
            {{ record.status === 'draft' ? '草稿' : '已确认' }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'production_order'">
          {{ productionOrderMap[record.production_order_id] || `工单#${record.production_order_id}` }}
        </template>
        <template v-else-if="column.key === 'action'">
          <a-space>
            <a-button
              v-if="record.status === 'draft'"
              type="primary"
              size="small"
              @click="handleConfirm(record.id)"
            >
              确认领料
            </a-button>
          </a-space>
        </template>
      </template>
    </a-table>
    <a-modal v-model:open="addModalVisible" title="新增领料单" @ok="handleAddSubmit" :confirmLoading="submitLoading">
      <a-form :model="addForm" layout="vertical">
        <a-form-item label="生产工单" required>
          <a-select
            v-model:value="addForm.production_order_id"
            placeholder="请选择生产工单"
            :loading="orderLoading"
            allow-clear
          >
            <a-select-option v-for="o in productionOrderOptions" :key="o.id" :value="o.id">
              {{ o.order_no }} - {{ o.material_name }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="仓库" required>
          <a-select
            v-model:value="addForm.warehouse_id"
            placeholder="请选择仓库"
            :loading="warehouseLoading"
            allow-clear
          >
            <a-select-option v-for="w in warehouseOptions" :key="w.id" :value="w.id">
              {{ w.name }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="领料明细" required>
          <div v-for="(row, index) in addForm.items" :key="index" class="detail-row">
            <a-space :wrap="true" style="width: 100%">
              <a-select
                v-model:value="row.material_id"
                placeholder="物料"
                style="min-width: 180px"
                :loading="materialLoading"
                allow-clear
                show-search
                :filter-option="filterOption"
              >
                <a-select-option v-for="m in rawMaterialOptions" :key="m.id" :value="m.id">
                  {{ m.name }}
                </a-select-option>
              </a-select>
              <a-input-number v-model:value="row.quantity" :min="0" placeholder="数量" style="min-width: 120px" />
              <a-button type="link" danger size="small" @click="removeDetailRow(index)">删除</a-button>
            </a-space>
          </div>
          <a-button type="dashed" block @click="addDetailRow" style="margin-top: 8px">添加行</a-button>
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { listRequisitions, createRequisition, confirmRequisition, listProductionOrders } from '../../api/production'
import { warehouseApi, materialApi } from '../../api/masterData'

const tableData = ref<any[]>([])
const loading = ref(false)
const addModalVisible = ref(false)
const submitLoading = ref(false)
const orderLoading = ref(false)
const warehouseLoading = ref(false)
const materialLoading = ref(false)
const productionOrderOptions = ref<any[]>([])
const warehouseOptions = ref<any[]>([])
const rawMaterialOptions = ref<any[]>([])

const productionOrderMap = computed(() =>
  Object.fromEntries(productionOrderOptions.value.map((o: any) => [o.id, o.order_no]))
)

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '领料单号', dataIndex: 'order_no', key: 'order_no', width: 150 },
  { title: '生产工单', key: 'production_order', width: 150 },
  { title: '仓库', dataIndex: 'warehouse_name', key: 'warehouse_name', width: 150 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 120 },
]

const addForm = reactive({
  production_order_id: undefined as number | undefined,
  warehouse_id: undefined as number | undefined,
  items: [] as { material_id?: number; quantity?: number }[],
})

function filterOption(input: string, option: any) {
  const label = option?.children?.[0] ?? option?.label ?? ''
  return String(label).toLowerCase().includes(input.toLowerCase())
}

function addDetailRow() {
  addForm.items.push({ material_id: undefined, quantity: undefined })
}

function removeDetailRow(index: number) {
  addForm.items.splice(index, 1)
}

async function fetchProductionOrders() {
  orderLoading.value = true
  try {
    const res: any = await listProductionOrders({ page_size: 100 })
    productionOrderOptions.value = res.items || []
  } finally {
    orderLoading.value = false
  }
}

async function fetchWarehouses() {
  warehouseLoading.value = true
  try {
    const res: any = await warehouseApi.list({ page_size: 100 })
    warehouseOptions.value = res.items || []
  } finally {
    warehouseLoading.value = false
  }
}

async function fetchRawMaterials() {
  materialLoading.value = true
  try {
    const res: any = await materialApi.list({ category: 'raw_material', page_size: 100 })
    rawMaterialOptions.value = res.items || []
  } finally {
    materialLoading.value = false
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listRequisitions({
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

function openAddModal() {
  addForm.production_order_id = undefined
  addForm.warehouse_id = undefined
  addForm.items = []
  addDetailRow()
  addModalVisible.value = true
}

async function handleAddSubmit() {
  if (!addForm.production_order_id) {
    message.warning('请选择生产工单')
    return
  }
  if (!addForm.warehouse_id) {
    message.warning('请选择仓库')
    return
  }
  const validItems = addForm.items.filter((i: { material_id?: number; quantity?: number }) => i.material_id && (i.quantity ?? 0) > 0)
  if (validItems.length === 0) {
    message.warning('请至少添加一条领料明细')
    return
  }
  submitLoading.value = true
  try {
    await createRequisition({
      production_order_id: addForm.production_order_id,
      warehouse_id: addForm.warehouse_id,
      items: validItems.map((i: { material_id?: number; quantity?: number }) => ({
        material_id: i.material_id!,
        quantity: i.quantity ?? 0,
      })),
    })
    message.success('新增成功')
    addModalVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

async function handleConfirm(id: number) {
  try {
    await confirmRequisition(id)
    message.success('确认领料成功')
    fetchList()
  } catch {}
}

onMounted(() => {
  fetchProductionOrders()
  fetchWarehouses()
  fetchRawMaterials()
  fetchList()
})
</script>

<style scoped>
.detail-row {
  margin-bottom: 8px;
}
</style>
