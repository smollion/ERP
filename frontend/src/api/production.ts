import request from '../utils/request'

export function listProductionOrders(params?: any) {
  return request.get('/production/orders', { params })
}

export function getProductionOrder(id: number) {
  return request.get(`/production/orders/${id}`)
}

export function createProductionOrder(data: any) {
  return request.post('/production/orders', data)
}

export function updateProductionOrder(id: number, data: any) {
  return request.put(`/production/orders/${id}`, data)
}

export function listRequisitions(params?: any) {
  return request.get('/production/requisitions', { params })
}

export function createRequisition(data: any) {
  return request.post('/production/requisitions', data)
}

export function confirmRequisition(id: number) {
  return request.post(`/production/requisitions/${id}/confirm`)
}
