import { request } from '../utils/request'

export function listBom(params?: any) {
  return request<any>({ url: '/bom/bom', params })
}

export function getBom(id: number) {
  return request<any>({ url: `/bom/bom/${id}` })
}

export function createBom(data: any) {
  return request<any>({ url: '/bom/bom', method: 'POST', data })
}

export function updateBom(id: number, data: any) {
  return request<any>({ url: `/bom/bom/${id}`, method: 'PUT', data })
}

export function deleteBom(id: number) {
  return request<any>({ url: `/bom/bom/${id}`, method: 'DELETE' })
}
