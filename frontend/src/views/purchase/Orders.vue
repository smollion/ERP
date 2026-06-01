<template>
  <div>
    <a-row :gutter="16" style="margin-bottom: 16px">
      <a-col><a-button type="primary" @click="openModal()">新增</a-button></a-col>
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
            <a-button type="link" size="small" @click="openModal(record)">编辑</a-button>
            <a-popconfirm title="确定删除？" @confirm="handleDelete(record.id)">
              <a-button type="link" size="small" danger>删除</a-button>
            </a-popconfirm>
          </a-space>
        </template>
      </template>
    </a-table>
    <a-modal v-model:open="modalVisible" :title="editingId ? '编辑' : '新增'" @ok="handleSubmit" :confirmLoading="submitLoading">
      <a-form :model="form" layout="vertical">
        <a-form-item label="供应商" required>
          <a-select
            v-model:value="form.supplier_id"
            placeholder="请选择供应商"
            :loading="supplierLoading"
            allow-clear
            show-search
            :filter-option="filterOption"
          >
            <a-select-option v-for="s in supplierOptions" :key="s.id" :value="s.id">
              {{ s.name }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="订单明细">
          <div v-for="(row, index) in form.items" :key="index" class="detail-row">
            <a-space :wrap="true" style="width: 100%">
              <a-select
                v-model:value="row.material_id"
                placeholder="物料"
                style="min-width: 150px"
                allow-clear
              >
                <a-select-option v-for="m in rawMaterialOptions" :key="m.id" :value="m.id">
                  {{ m.name }}
                </a-select-option>
              </a-select>
              <a-input-number v-model:value="row.quantity" :min="0" placeholder="数量" style="min-width: 100px" />
              <a-input-number v-model:value="row.unit_price" :min="0" placeholder="单价" style="min-width: 100px" />
              <a-button type="link" danger size="small" @click="removeItemRow(index)">删除</a-button>
            </a-space>
          </div>
          <a-button type="dashed" block @click="addItemRow" style="margin-top: 8px">添加行</a-button>
        </a-form-item>
        <a-form-item label="备注">
          <a-textarea v-model:value="form.remark" :rows="3" placeholder="请输入备注" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { listPurchaseOrders, createPurchaseOrder, updatePurchaseOrder, deletePurchaseOrder, getPurchaseOrder } from '../../api/purchase'
import { supplierApi, materialApi } from '../../api/masterData'

const statusColorMap: Record<string, string> = {
  pending: 'blue',
  partial: 'orange',
  completed: 'green',
  cancelled: 'red',
}
const statusLabelMap: Record<string, string> = {
  pending: '待处理',
  partial: '部分入库',
  completed: '已完成',
  cancelled: '已取消',
}

const tableData = ref<any[]>([])
const loading = ref(false)
const modalVisible = ref(false)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const supplierLoading = ref(false)
const supplierOptions = ref<any[]>([])
const rawMaterialOptions = ref<any[]>([])

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '订单号', dataIndex: 'order_no', key: 'order_no', width: 150 },
  { title: '供应商', dataIndex: 'supplier_name', key: 'supplier_name', width: 150 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '总金额', dataIndex: 'total_amount', key: 'total_amount', width: 120 },
  { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 150 },
]

const form = reactive({
  supplier_id: undefined as number | undefined,
  remark: '',
  items: [] as { material_id?: number; quantity?: number; unit_price?: number }[],
})

function filterOption(input: string, option: any) {
  const s = supplierOptions.value.find((x) => x.id === option?.value)
  return (s?.name ?? '').toLowerCase().includes(input.toLowerCase())
}

function addItemRow() {
  form.items.push({ material_id: undefined, quantity: undefined, unit_price: undefined })
}

function removeItemRow(index: number) {
  form.items.splice(index, 1)
}

async function fetchOptions() {
  supplierLoading.value = true
  try {
    const [supRes, matRes]: any[] = await Promise.all([
      supplierApi.list({ page_size: 100 }),
      materialApi.list({ category: 'raw_material', page_size: 100 }),
    ])
    supplierOptions.value = supRes.items || []
    rawMaterialOptions.value = matRes.items || []
  } finally {
    supplierLoading.value = false
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listPurchaseOrders({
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

async function openModal(record?: any) {
  editingId.value = record?.id ?? null
  if (record) {
    const detail: any = await getPurchaseOrder(record.id)
    form.supplier_id = detail.supplier_id ?? record.supplier_id
    form.remark = detail.remark || record.remark || ''
    form.items = (detail.items || []).map((d: any) => ({
      material_id: d.material_id,
      quantity: d.quantity,
      unit_price: d.unit_price,
    }))
    if (form.items.length === 0) addItemRow()
  } else {
    form.supplier_id = undefined
    form.remark = ''
    form.items = []
    addItemRow()
  }
  modalVisible.value = true
}

async function handleSubmit() {
  if (!form.supplier_id) {
    message.warning('请选择供应商')
    return
  }
  const validItems = form.items.filter((d) => d.material_id && (d.quantity ?? 0) > 0)
  if (validItems.length === 0) {
    message.warning('请至少添加一条有效的订单明细')
    return
  }
  submitLoading.value = true
  try {
    const payload = {
      supplier_id: form.supplier_id,
      remark: form.remark || '',
      items: validItems.map((d) => ({
        material_id: d.material_id,
        quantity: d.quantity ?? 0,
        unit_price: d.unit_price ?? 0,
      })),
    }
    if (editingId.value) {
      await updatePurchaseOrder(editingId.value, payload)
      message.success('更新成功')
    } else {
      await createPurchaseOrder(payload)
      message.success('新增成功')
    }
    modalVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(id: number) {
  try {
    await deletePurchaseOrder(id)
    message.success('删除成功')
    fetchList()
  } catch {}
}

onMounted(() => {
  fetchOptions()
  fetchList()
})
</script>

<style scoped>
.detail-row {
  margin-bottom: 8px;
}
</style>
