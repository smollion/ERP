import { request } from '../utils/request'

export function listShippingOrders(params?: any) {
  return request<any>({ url: '/shipping/orders', params })
}

export function createShippingOrder(data: any) {
  return request<any>({ url: '/shipping/orders', method: 'POST', data })
}

export function confirmShippingOrder(id: number) {
  return request<any>({ url: `/shipping/orders/${id}/confirm`, method: 'POST' })
}
