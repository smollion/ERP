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
          <a-tag :color="statusColorMap[record.status] || 'default'">
            {{ statusLabelMap[record.status] || record.status }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'action'">
          <a-space>
            <a-button
              v-if="record.status === 'draft'"
              type="primary"
              size="small"
              @click="handleConfirm(record.id)"
            >
              确认发货
            </a-button>
            <a-button type="link" size="small" @click="openEditModal(record)">编辑</a-button>
            <a-popconfirm title="确定删除？" @confirm="handleDelete(record.id)">
              <a-button type="link" size="small" danger>删除</a-button>
            </a-popconfirm>
          </a-space>
        </template>
      </template>
    </a-table>
    <a-modal v-model:open="addModalVisible" title="新增发货单" @ok="handleAddSubmit" :confirmLoading="submitLoading">
      <a-form :model="addForm" layout="vertical">
        <a-form-item label="客户" required>
          <a-select
            v-model:value="addForm.customer_id"
            placeholder="请选择客户"
            :loading="customerLoading"
            allow-clear
          >
            <a-select-option v-for="c in customerOptions" :key="c.id" :value="c.id">
              {{ c.name }}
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
        <a-form-item label="发货明细" required>
          <div v-for="(row, index) in addForm.items" :key="index" class="detail-row">
            <a-space :wrap="true" style="width: 100%">
              <a-select
                v-model:value="row.material_id"
                placeholder="成品物料"
                style="min-width: 180px"
                :loading="materialLoading"
                allow-clear
                show-search
                :filter-option="filterOption"
              >
                <a-select-option v-for="m in finishedGoodOptions" :key="m.id" :value="m.id">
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
    <a-modal v-model:open="editModalVisible" title="编辑发货单" @ok="handleEditSubmit" :confirmLoading="submitLoading">
      <a-form :model="editForm" layout="vertical">
        <a-form-item label="备注">
          <a-textarea v-model:value="editForm.remark" :rows="3" placeholder="请输入备注" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import {
  listShippingOrders,
  createShippingOrder,
  updateShippingOrder,
  deleteShippingOrder,
  confirmShippingOrder,
} from '../../api/shipping'
import { customerApi, warehouseApi, materialApi } from '../../api/masterData'

const statusColorMap: Record<string, string> = {
  draft: 'blue',
  confirmed: 'green',
  shipped: 'cyan',
}
const statusLabelMap: Record<string, string> = {
  draft: '草稿',
  confirmed: '已确认',
  shipped: '已发货',
}

const tableData = ref<any[]>([])
const loading = ref(false)
const addModalVisible = ref(false)
const editModalVisible = ref(false)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const customerLoading = ref(false)
const warehouseLoading = ref(false)
const materialLoading = ref(false)
const customerOptions = ref<any[]>([])
const warehouseOptions = ref<any[]>([])
const finishedGoodOptions = ref<any[]>([])

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '发货单号', dataIndex: 'order_no', key: 'order_no', width: 150 },
  { title: '客户', dataIndex: 'customer_name', key: 'customer_name', width: 150 },
  { title: '仓库', dataIndex: 'warehouse_name', key: 'warehouse_name', width: 150 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 200 },
]

const addForm = reactive({
  customer_id: undefined as number | undefined,
  warehouse_id: undefined as number | undefined,
  items: [] as { material_id?: number; quantity?: number }[],
})

const editForm = reactive({
  remark: '',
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

async function fetchCustomers() {
  customerLoading.value = true
  try {
    const res: any = await customerApi.list({ page_size: 100 })
    customerOptions.value = res.items || []
  } finally {
    customerLoading.value = false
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

async function fetchFinishedGoods() {
  materialLoading.value = true
  try {
    const res: any = await materialApi.list({ category: 'finished_good', page_size: 100 })
    finishedGoodOptions.value = res.items || []
  } finally {
    materialLoading.value = false
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listShippingOrders({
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
  addForm.customer_id = undefined
  addForm.warehouse_id = undefined
  addForm.items = []
  addDetailRow()
  addModalVisible.value = true
}

function openEditModal(record: any) {
  editingId.value = record.id
  editForm.remark = record.remark || ''
  editModalVisible.value = true
}

async function handleAddSubmit() {
  if (!addForm.customer_id) {
    message.warning('请选择客户')
    return
  }
  if (!addForm.warehouse_id) {
    message.warning('请选择仓库')
    return
  }
  const validItems = addForm.items.filter((i: { material_id?: number; quantity?: number }) => i.material_id && (i.quantity ?? 0) > 0)
  if (validItems.length === 0) {
    message.warning('请至少添加一条发货明细')
    return
  }
  submitLoading.value = true
  try {
    await createShippingOrder({
      customer_id: addForm.customer_id,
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

async function handleEditSubmit() {
  if (!editingId.value) return
  submitLoading.value = true
  try {
    await updateShippingOrder(editingId.value, {
      remark: editForm.remark || undefined,
    })
    message.success('更新成功')
    editModalVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

async function handleConfirm(id: number) {
  try {
    await confirmShippingOrder(id)
    message.success('确认发货成功')
    fetchList()
  } catch {}
}

async function handleDelete(id: number) {
  try {
    await deleteShippingOrder(id)
    message.success('删除成功')
    fetchList()
  } catch {}
}

onMounted(() => {
  fetchCustomers()
  fetchWarehouses()
  fetchFinishedGoods()
  fetchList()
})
</script>

<style scoped>
.detail-row {
  margin-bottom: 8px;
}
</style>
