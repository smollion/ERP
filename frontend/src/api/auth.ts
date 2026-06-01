import request from '../utils/request'

export function login(username: string, password: string) {
  const form = new URLSearchParams()
  form.append('username', username)
  form.append('password', password)
  return request.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
}

export function getMe() {
  return request.get('/auth/me')
}

export function listUsers() {
  return request.get('/auth/users')
}

export function registerUser(data: any) {
  return request.post('/auth/register', data)
}

export function updateUser(id: number, data: any) {
  return request.put(`/auth/users/${id}`, data)
}
