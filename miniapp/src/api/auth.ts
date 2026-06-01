import { request } from '../utils/request'

export function wxLogin(code: string) {
  return request<{ access_token: string; token_type: string }>({
    url: '/auth/wx-login',
    method: 'POST',
    data: { code },
  })
}

export function getMe() {
  return request<any>({ url: '/auth/me' })
}
