import request from '../utils/request'

export function listInventory(params?: any) {
  return request.get('/inventory/list', { params })
}

export function listTransactions(params?: any) {
  return request.get('/inventory/transactions', { params })
}

export function getInventorySummary(): Promise<any> {
  return request.get('/inventory/summary')
}
