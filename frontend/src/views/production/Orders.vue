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
            <a-button type="link" size="small" @click="openEditModal(record)">编辑</a-button>
          </a-space>
        </template>
      </template>
    </a-table>
    <a-modal v-model:open="addModalVisible" title="新增工单" @ok="handleAddSubmit" :confirmLoading="submitLoading">
      <a-form :model="addForm" layout="vertical">
        <a-form-item label="成品物料" required>
          <a-select
            v-model:value="addForm.material_id"
            placeholder="请选择成品物料"
            :loading="materialLoading"
            allow-clear
            show-search
            :filter-option="filterOption"
          >
            <a-select-option v-for="m in finishedGoodOptions" :key="m.id" :value="m.id">
              {{ m.name }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="BOM">
          <a-select
            v-model:value="addForm.bom_id"
            placeholder="请选择BOM（可选）"
            :loading="bomLoading"
            allow-clear
          >
            <a-select-option v-for="b in bomOptions" :key="b.id" :value="b.id">
              {{ b.material_name }} - {{ b.version || '默认' }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="计划数量" required>
          <a-input-number v-model:value="addForm.planned_qty" :min="1" style="width: 100%" placeholder="请输入计划数量" />
        </a-form-item>
        <a-form-item label="备注">
          <a-textarea v-model:value="addForm.remark" :rows="3" placeholder="请输入备注" />
        </a-form-item>
      </a-form>
    </a-modal>
    <a-modal v-model:open="editModalVisible" title="编辑工单" @ok="handleEditSubmit" :confirmLoading="submitLoading">
      <a-form :model="editForm" layout="vertical">
        <a-form-item label="状态">
          <a-select v-model:value="editForm.status" placeholder="请选择状态">
            <a-select-option value="pending">待生产</a-select-option>
            <a-select-option value="in_progress">生产中</a-select-option>
            <a-select-option value="completed">已完成</a-select-option>
            <a-select-option value="cancelled">已取消</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="完成数量">
          <a-input-number v-model:value="editForm.completed_qty" :min="0" style="width: 100%" placeholder="请输入完成数量" />
        </a-form-item>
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
import { listProductionOrders, createProductionOrder, updateProductionOrder } from '../../api/production'
import { materialApi } from '../../api/masterData'
import { listBom } from '../../api/bom'

const statusColorMap: Record<string, string> = {
  pending: 'blue',
  in_progress: 'orange',
  completed: 'green',
  cancelled: 'red',
}
const statusLabelMap: Record<string, string> = {
  pending: '待生产',
  in_progress: '生产中',
  completed: '已完成',
  cancelled: '已取消',
}

const tableData = ref<any[]>([])
const loading = ref(false)
const addModalVisible = ref(false)
const editModalVisible = ref(false)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const materialLoading = ref(false)
const bomLoading = ref(false)
const finishedGoodOptions = ref<any[]>([])
const bomOptions = ref<any[]>([])

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '工单号', dataIndex: 'order_no', key: 'order_no', width: 150 },
  { title: '成品', dataIndex: 'material_name', key: 'material_name', width: 150 },
  { title: '计划数量', dataIndex: 'planned_qty', key: 'planned_qty', width: 100 },
  { title: '完成数量', dataIndex: 'completed_qty', key: 'completed_qty', width: 100 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 120 },
]

const addForm = reactive({
  material_id: undefined as number | undefined,
  bom_id: undefined as number | undefined,
  planned_qty: undefined as number | undefined,
  remark: '',
})

const editForm = reactive({
  status: '',
  completed_qty: 0,
  remark: '',
})

function filterOption(input: string, option: any) {
  const label = option?.children?.[0] ?? option?.label ?? ''
  return String(label).toLowerCase().includes(input.toLowerCase())
}

async function fetchMaterialOptions() {
  materialLoading.value = true
  try {
    const res: any = await materialApi.list({ category: 'finished_good', page_size: 100 })
    finishedGoodOptions.value = res.items || []
  } finally {
    materialLoading.value = false
  }
}

async function fetchBomOptions() {
  bomLoading.value = true
  try {
    const res: any = await listBom({ page_size: 100 })
    bomOptions.value = res.items || []
  } finally {
    bomLoading.value = false
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listProductionOrders({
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
  addForm.material_id = undefined
  addForm.bom_id = undefined
  addForm.planned_qty = undefined
  addForm.remark = ''
  addModalVisible.value = true
}

function openEditModal(record: any) {
  editingId.value = record.id
  editForm.status = record.status
  editForm.completed_qty = record.completed_qty ?? 0
  editForm.remark = record.remark || ''
  editModalVisible.value = true
}

async function handleAddSubmit() {
  if (!addForm.material_id) {
    message.warning('请选择成品物料')
    return
  }
  if (addForm.planned_qty == null || addForm.planned_qty < 1) {
    message.warning('请输入计划数量')
    return
  }
  submitLoading.value = true
  try {
    await createProductionOrder({
      material_id: addForm.material_id,
      bom_id: addForm.bom_id || undefined,
      planned_qty: addForm.planned_qty,
      remark: addForm.remark || '',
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
    await updateProductionOrder(editingId.value, {
      status: editForm.status || undefined,
      completed_qty: editForm.completed_qty,
      remark: editForm.remark || undefined,
    })
    message.success('更新成功')
    editModalVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchMaterialOptions()
  fetchBomOptions()
  fetchList()
})
</script>
