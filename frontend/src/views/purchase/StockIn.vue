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
          <a-tag :color="record.status === 'draft' ? 'blue' : 'green'">
            {{ record.status === 'draft' ? '草稿' : '已确认' }}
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
              确认入库
            </a-button>
            <a-button type="link" size="small" @click="viewDetails(record)">查看明细</a-button>
          </a-space>
        </template>
      </template>
    </a-table>
    <a-modal v-model:open="modalVisible" title="新增入库单" @ok="handleSubmit" :confirmLoading="submitLoading">
      <a-form :model="form" layout="vertical">
        <a-form-item label="关联采购单">
          <a-select
            v-model:value="form.purchase_order_id"
            placeholder="请选择采购单（可选）"
            :loading="orderLoading"
            allow-clear
          >
            <a-select-option v-for="o in purchaseOrderOptions" :key="o.id" :value="o.id">
              {{ o.order_no }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="仓库" required>
          <a-select
            v-model:value="form.warehouse_id"
            placeholder="请选择仓库"
            :loading="warehouseLoading"
            allow-clear
          >
            <a-select-option v-for="w in warehouseOptions" :key="w.id" :value="w.id">
              {{ w.name }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="入库明细">
          <div v-for="(row, index) in form.details" :key="index" class="detail-row">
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
              <a-button type="link" danger size="small" @click="removeDetailRow(index)">删除</a-button>
            </a-space>
          </div>
          <a-button type="dashed" block @click="addDetailRow" style="margin-top: 8px">添加行</a-button>
        </a-form-item>
      </a-form>
    </a-modal>
    <a-modal v-model:open="detailModalVisible" title="入库明细" :footer="null">
      <a-descriptions v-if="currentDetail" bordered size="small">
        <a-descriptions-item label="入库单号">{{ currentDetail.order_no }}</a-descriptions-item>
        <a-descriptions-item label="仓库">{{ currentDetail.warehouse_name }}</a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="currentDetail.status === 'draft' ? 'blue' : 'green'">
            {{ currentDetail.status === 'draft' ? '草稿' : '已确认' }}
          </a-tag>
        </a-descriptions-item>
      </a-descriptions>
      <a-table
        v-if="currentDetail?.details?.length"
        :dataSource="currentDetail.details"
        :columns="detailColumns"
        :pagination="false"
        size="small"
        style="margin-top: 16px"
      />
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { listStockIn, createStockIn, confirmStockIn, getStockIn } from '../../api/purchase'
import { listPurchaseOrders } from '../../api/purchase'
import { warehouseApi, materialApi } from '../../api/masterData'

const tableData = ref<any[]>([])
const loading = ref(false)
const modalVisible = ref(false)
const detailModalVisible = ref(false)
const submitLoading = ref(false)
const orderLoading = ref(false)
const warehouseLoading = ref(false)
const purchaseOrderOptions = ref<any[]>([])
const warehouseOptions = ref<any[]>([])
const rawMaterialOptions = ref<any[]>([])
const currentDetail = ref<any>(null)

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '入库单号', dataIndex: 'order_no', key: 'order_no', width: 150 },
  { title: '关联采购单', dataIndex: 'purchase_order_id', key: 'purchase_order_id', width: 120 },
  { title: '仓库', dataIndex: 'warehouse_name', key: 'warehouse_name', width: 120 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 180 },
]

const detailColumns = [
  { title: '物料', dataIndex: 'material_name', key: 'material_name' },
  { title: '数量', dataIndex: 'quantity', key: 'quantity' },
]

const form = reactive({
  purchase_order_id: undefined as number | undefined,
  warehouse_id: undefined as number | undefined,
  details: [] as { material_id?: number; quantity?: number }[],
})

function addDetailRow() {
  form.details.push({ material_id: undefined, quantity: undefined })
}

function removeDetailRow(index: number) {
  form.details.splice(index, 1)
}

async function fetchOptions() {
  orderLoading.value = true
  warehouseLoading.value = true
  try {
    const [orderRes, whRes, matRes]: any[] = await Promise.all([
      listPurchaseOrders({ page_size: 100 }),
      warehouseApi.list({ page_size: 100 }),
      materialApi.list({ category: 'raw_material', page_size: 100 }),
    ])
    purchaseOrderOptions.value = orderRes.items || []
    warehouseOptions.value = whRes.items || []
    rawMaterialOptions.value = matRes.items || []
  } finally {
    orderLoading.value = false
    warehouseLoading.value = false
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listStockIn({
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

function openModal() {
  form.purchase_order_id = undefined
  form.warehouse_id = undefined
  form.details = []
  addDetailRow()
  modalVisible.value = true
}

async function viewDetails(record: any) {
  const detail: any = await getStockIn(record.id)
  currentDetail.value = detail
  detailModalVisible.value = true
}

async function handleSubmit() {
  if (!form.warehouse_id) {
    message.warning('请选择仓库')
    return
  }
  const validDetails = form.details.filter((d) => d.material_id && (d.quantity ?? 0) > 0)
  if (validDetails.length === 0) {
    message.warning('请至少添加一条有效的入库明细')
    return
  }
  submitLoading.value = true
  try {
    await createStockIn({
      purchase_order_id: form.purchase_order_id || undefined,
      warehouse_id: form.warehouse_id,
      details: validDetails.map((d) => ({
        material_id: d.material_id,
        quantity: d.quantity ?? 0,
      })),
    })
    message.success('新增成功')
    modalVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

async function handleConfirm(id: number) {
  try {
    await confirmStockIn(id)
    message.success('确认入库成功')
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
