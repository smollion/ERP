import request from '../utils/request'

export function listShippingOrders(params?: any) {
  return request.get('/shipping/orders', { params })
}

export function getShippingOrder(id: number) {
  return request.get(`/shipping/orders/${id}`)
}

export function createShippingOrder(data: any) {
  return request.post('/shipping/orders', data)
}

export function updateShippingOrder(id: number, data: any) {
  return request.put(`/shipping/orders/${id}`, data)
}

export function deleteShippingOrder(id: number) {
  return request.delete(`/shipping/orders/${id}`)
}

export function confirmShippingOrder(id: number) {
  return request.post(`/shipping/orders/${id}/confirm`)
}
