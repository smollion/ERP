import { request } from '../utils/request'

export function listProductionOrders(params?: any) {
  return request<any>({ url: '/production/orders', params })
}

export function createProductionOrder(data: any) {
  return request<any>({ url: '/production/orders', method: 'POST', data })
}

export function listRequisitions(params?: any) {
  return request<any>({ url: '/production/requisitions', params })
}

export function createRequisition(data: any) {
  return request<any>({ url: '/production/requisitions', method: 'POST', data })
}

export function confirmRequisition(id: number) {
  return request<any>({ url: `/production/requisitions/${id}/confirm`, method: 'POST' })
}
