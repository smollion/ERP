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
          <a-tag :color="record.status === 'active' ? 'green' : 'red'">
            {{ record.status === 'active' ? '启用' : '停用' }}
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
        <a-form-item label="成品物料" required>
          <a-select
            v-model:value="form.material_id"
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
        <a-form-item label="版本">
          <a-input v-model:value="form.version" placeholder="请输入版本" />
        </a-form-item>
        <a-form-item label="BOM明细">
          <div v-for="(row, index) in form.details" :key="index" class="detail-row">
            <a-space :wrap="true" style="width: 100%">
              <a-select
                v-model:value="row.material_id"
                placeholder="原材料"
                style="min-width: 150px"
                allow-clear
              >
                <a-select-option v-for="m in rawMaterialOptions" :key="m.id" :value="m.id">
                  {{ m.name }}
                </a-select-option>
              </a-select>
              <a-input-number v-model:value="row.quantity" :min="0" placeholder="用量" style="min-width: 100px" />
              <a-input v-model:value="row.remark" placeholder="备注" style="min-width: 120px" />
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
import { ref, reactive, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { listBom, createBom, updateBom, deleteBom, getBom } from '../../api/bom'
import { materialApi } from '../../api/masterData'

const tableData = ref<any[]>([])
const loading = ref(false)
const modalVisible = ref(false)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const materialLoading = ref(false)
const finishedGoodOptions = ref<any[]>([])
const rawMaterialOptions = ref<any[]>([])

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '成品物料', dataIndex: 'material_name', key: 'material_name', width: 150 },
  { title: '版本', dataIndex: 'version', key: 'version', width: 100 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 150 },
]

const form = reactive({
  material_id: undefined as number | undefined,
  version: '',
  details: [] as { material_id?: number; quantity?: number; remark?: string }[],
})

function filterOption(input: string, option: any) {
  const m = finishedGoodOptions.value.find((x) => x.id === option?.value)
  return (m?.name ?? '').toLowerCase().includes(input.toLowerCase())
}

function addDetailRow() {
  form.details.push({ material_id: undefined, quantity: undefined, remark: '' })
}

function removeDetailRow(index: number) {
  form.details.splice(index, 1)
}

async function fetchMaterialOptions() {
  materialLoading.value = true
  try {
    const [fgRes, rmRes]: any[] = await Promise.all([
      materialApi.list({ category: 'finished_good', page_size: 100 }),
      materialApi.list({ category: 'raw_material', page_size: 100 }),
    ])
    finishedGoodOptions.value = fgRes.items || []
    rawMaterialOptions.value = rmRes.items || []
  } finally {
    materialLoading.value = false
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await listBom({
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
    const detail: any = await getBom(record.id)
    form.material_id = detail.material_id ?? record.material_id
    form.version = detail.version || record.version || ''
    form.details = (detail.details || []).map((d: any) => ({
      material_id: d.material_id,
      quantity: d.quantity,
      remark: d.remark || '',
    }))
    if (form.details.length === 0) addDetailRow()
  } else {
    form.material_id = undefined
    form.version = ''
    form.details = []
    addDetailRow()
  }
  modalVisible.value = true
}

async function handleSubmit() {
  if (!form.material_id) {
    message.warning('请选择成品物料')
    return
  }
  const validDetails = form.details.filter((d) => d.material_id && (d.quantity ?? 0) > 0)
  if (validDetails.length === 0) {
    message.warning('请至少添加一条有效的BOM明细')
    return
  }
  submitLoading.value = true
  try {
    const payload = {
      material_id: form.material_id,
      version: form.version || undefined,
      remark: '',
      details: validDetails.map((d) => ({
        material_id: d.material_id,
        quantity: d.quantity ?? 0,
        remark: d.remark || '',
      })),
    }
    if (editingId.value) {
      await updateBom(editingId.value, payload)
      message.success('更新成功')
    } else {
      await createBom(payload)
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
    await deleteBom(id)
    message.success('删除成功')
    fetchList()
  } catch {}
}

onMounted(() => {
  fetchMaterialOptions()
  fetchList()
})
</script>

<style scoped>
.detail-row {
  margin-bottom: 8px;
}
</style>
