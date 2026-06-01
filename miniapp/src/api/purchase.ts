import { request } from '../utils/request'

export function listPurchaseOrders(params?: any) {
  return request<any>({ url: '/purchase/orders', params })
}

export function createPurchaseOrder(data: any) {
  return request<any>({ url: '/purchase/orders', method: 'POST', data })
}

export function listStockIn(params?: any) {
  return request<any>({ url: '/purchase/stock-in', params })
}

export function createStockIn(data: any) {
  return request<any>({ url: '/purchase/stock-in', method: 'POST', data })
}

export function confirmStockIn(id: number) {
  return request<any>({ url: `/purchase/stock-in/${id}/confirm`, method: 'POST' })
}
