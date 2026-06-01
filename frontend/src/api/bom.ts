import request from '../utils/request'

export function listBom(params?: any) {
  return request.get('/bom', { params })
}

export function getBom(id: number) {
  return request.get(`/bom/${id}`)
}

export function createBom(data: any) {
  return request.post('/bom', data)
}

export function updateBom(id: number, data: any) {
  return request.put(`/bom/${id}`, data)
}

export function deleteBom(id: number) {
  return request.delete(`/bom/${id}`)
}
