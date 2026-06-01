import { request } from '../utils/request'

function crud(endpoint: string) {
  return {
    list: (params?: any) => request<any>({ url: `/master-data/${endpoint}`, params }),
    get: (id: number) => request<any>({ url: `/master-data/${endpoint}/${id}` }),
    create: (data: any) => request<any>({ url: `/master-data/${endpoint}`, method: 'POST', data }),
    update: (id: number, data: any) => request<any>({ url: `/master-data/${endpoint}/${id}`, method: 'PUT', data }),
    remove: (id: number) => request<any>({ url: `/master-data/${endpoint}/${id}`, method: 'DELETE' }),
  }
}

export const materialApi = crud('materials')
export const supplierApi = crud('suppliers')
export const customerApi = crud('customers')
export const warehouseApi = crud('warehouses')
