import request from '../utils/request'

export function listPurchaseOrders(params?: any) {
  return request.get('/purchase/orders', { params })
}

export function getPurchaseOrder(id: number) {
  return request.get(`/purchase/orders/${id}`)
}

export function createPurchaseOrder(data: any) {
  return request.post('/purchase/orders', data)
}

export function updatePurchaseOrder(id: number, data: any) {
  return request.put(`/purchase/orders/${id}`, data)
}

export function deletePurchaseOrder(id: number) {
  return request.delete(`/purchase/orders/${id}`)
}

export function listStockIn(params?: any) {
  return request.get('/purchase/stock-in', { params })
}

export function getStockIn(id: number) {
  return request.get(`/purchase/stock-in/${id}`)
}

export function createStockIn(data: any) {
  return request.post('/purchase/stock-in', data)
}

export function confirmStockIn(id: number) {
  return request.post(`/purchase/stock-in/${id}/confirm`)
}
