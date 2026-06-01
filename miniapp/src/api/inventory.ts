import { request } from '../utils/request'

export function listInventory(params?: any) {
  return request<any>({ url: '/inventory/list', params })
}

export function listTransactions(params?: any) {
  return request<any>({ url: '/inventory/transactions', params })
}

export function getInventorySummary() {
  return request<any>({ url: '/inventory/summary' })
}
