import request from '../utils/request'

const endpoints = ['materials', 'suppliers', 'customers', 'warehouses'] as const
type Endpoint = (typeof endpoints)[number]

function crud(endpoint: Endpoint) {
  return {
    list: (params?: any) => request.get(`/master-data/${endpoint}`, { params }),
    get: (id: number) => request.get(`/master-data/${endpoint}/${id}`),
    create: (data: any) => request.post(`/master-data/${endpoint}`, data),
    update: (id: number, data: any) => request.put(`/master-data/${endpoint}/${id}`, data),
    remove: (id: number) => request.delete(`/master-data/${endpoint}/${id}`),
    importFile: (file: File) => {
      const form = new FormData()
      form.append('file', file)
      return request.post(`/master-data/${endpoint}/import`, form)
    },
    exportUrl: `/api/master-data/${endpoint}/export`,
    templateUrl: `/api/master-data/${endpoint}/template`,
  }
}

export const materialApi = crud('materials')
export const supplierApi = crud('suppliers')
export const customerApi = crud('customers')
export const warehouseApi = crud('warehouses')
