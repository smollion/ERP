<template>
  <div>
    <a-row :gutter="16" style="margin-bottom: 16px" :wrap="true">
      <a-col :flex="1">
        <a-input v-model:value="keyword" placeholder="搜索..." allow-clear @press-enter="fetchList" />
      </a-col>
      <a-col><a-button type="primary" @click="fetchList">搜索</a-button></a-col>
      <a-col><a-button @click="keyword = ''; fetchList()">重置</a-button></a-col>
      <a-col><a-button type="primary" @click="openModal()">新增</a-button></a-col>
      <a-col><a-button @click="downloadFile(supplierApi.templateUrl, 'suppliers_template.csv')">下载模板</a-button></a-col>
      <a-col>
        <a-upload :show-upload-list="false" :before-upload="handleImport" accept=".csv">
          <a-button>导入</a-button>
        </a-upload>
      </a-col>
      <a-col><a-button @click="downloadFile(supplierApi.exportUrl, 'suppliers_export.csv')">导出</a-button></a-col>
    </a-row>
    <a-table
      :dataSource="tableData"
      :columns="columns"
      :loading="loading"
      :pagination="pagination"
      @change="onTableChange"
      :scroll="{ x: 800 }"
      rowKey="id"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'action'">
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
        <a-form-item v-if="editingId" label="编码">
          <a-input :value="editingCode" disabled />
        </a-form-item>
        <a-form-item label="名称" required>
          <a-input v-model:value="form.name" placeholder="请输入名称" />
        </a-form-item>
        <a-form-item label="联系人">
          <a-input v-model:value="form.contact" placeholder="请输入联系人" />
        </a-form-item>
        <a-form-item label="电话">
          <a-input v-model:value="form.phone" placeholder="请输入电话" />
        </a-form-item>
        <a-form-item label="地址">
          <a-input v-model:value="form.address" placeholder="请输入地址" />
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
import { supplierApi } from '../../api/masterData'

const keyword = ref('')
const tableData = ref<any[]>([])
const loading = ref(false)
const modalVisible = ref(false)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const editingCode = ref('')
const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showTotal: (t: number) => `共 ${t} 条`,
})

const columns = [
  { title: '编码', dataIndex: 'code', key: 'code', width: 120 },
  { title: '名称', dataIndex: 'name', key: 'name', width: 150 },
  { title: '联系人', dataIndex: 'contact', key: 'contact', width: 100 },
  { title: '电话', dataIndex: 'phone', key: 'phone', width: 120 },
  { title: '地址', dataIndex: 'address', key: 'address', width: 200 },
  { title: '操作', key: 'action', width: 150, fixed: 'right' as const },
]

const form = reactive({ name: '', contact: '', phone: '', address: '', remark: '' })

function resetForm() {
  form.name = ''; form.contact = ''; form.phone = ''; form.address = ''; form.remark = ''
}

async function fetchList() {
  loading.value = true
  try {
    const res: any = await supplierApi.list({ page: pagination.current, page_size: pagination.pageSize, keyword: keyword.value })
    tableData.value = res.items || []
    pagination.total = res.total || 0
  } finally { loading.value = false }
}

function onTableChange(pag: { current?: number; pageSize?: number }) {
  if (pag.current) pagination.current = pag.current
  if (pag.pageSize) { pagination.pageSize = pag.pageSize; pagination.current = 1 }
  fetchList()
}

function openModal(record?: any) {
  editingId.value = record?.id ?? null
  editingCode.value = record?.code ?? ''
  if (record) {
    form.name = record.name; form.contact = record.contact || ''
    form.phone = record.phone || ''; form.address = record.address || ''; form.remark = record.remark || ''
  } else { resetForm() }
  modalVisible.value = true
}

async function handleSubmit() {
  if (!form.name?.trim()) { message.warning('请输入名称'); return }
  submitLoading.value = true
  try {
    const payload = { name: form.name.trim(), contact: form.contact || '', phone: form.phone || '', address: form.address || '', remark: form.remark || '' }
    if (editingId.value) { await supplierApi.update(editingId.value, payload); message.success('更新成功') }
    else { await supplierApi.create(payload); message.success('新增成功') }
    modalVisible.value = false; fetchList()
  } finally { submitLoading.value = false }
}

async function handleDelete(id: number) {
  try { await supplierApi.remove(id); message.success('删除成功'); fetchList() } catch {}
}

function downloadFile(url: string, filename: string) {
  const token = localStorage.getItem('token')
  fetch(url, { headers: { Authorization: `Bearer ${token}` } })
    .then(res => res.blob())
    .then(blob => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = filename; a.click(); URL.revokeObjectURL(a.href) })
}

function handleImport(file: File) {
  supplierApi.importFile(file).then((res: any) => {
    message.success(`导入完成：成功 ${res.success} 条`)
    if (res.errors?.length) res.errors.forEach((e: string) => message.warning(e))
    fetchList()
  })
  return false
}

onMounted(fetchList)
</script>
