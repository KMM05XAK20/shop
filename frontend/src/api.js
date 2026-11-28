const ADMIN_KEY = 'adminToken'

export const getAdminToken = () => localStorage.getItem(ADMIN_KEY)
export const setAdminToken = (t) => localStorage.setItem(ADMIN_KEY, t)
export const clearAdminToken = () => localStorage.removeItem(ADMIN_KEY)

function errorText(data, status) {
  const d = data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.map((e) => e.msg).join('; ') // ошибки валидации pydantic
  return `Ошибка ${status}`
}

async function request(path, { method = 'GET', body, admin = false } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (admin) headers['Authorization'] = `Bearer ${getAdminToken()}`

  const res = await fetch(`/api${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })
  const data = await res.json().catch(() => null)

  if (!res.ok) {
    // токен протух/неверный — выкидываем на логин
    if (admin && res.status === 401) {
      clearAdminToken()
      if (!window.location.pathname.startsWith('/admin/login')) {
        window.location.href = '/admin/login'
      }
    }
    const err = new Error(errorText(data, res.status))
    err.status = res.status
    throw err
  }
  return data
}

export const api = {
  // публичное
  getCatalog: () => request('/catalog'),
  getPublicOrder: (token) => request(`/pay/${token}`),
  pay: (token) => request(`/pay/${token}`, { method: 'POST' }),

  // админка
  ping: () => request('/admin/ping', { admin: true }),
  listProducts: () => request('/admin/products', { admin: true }),
  addProduct: (body) => request('/admin/products', { method: 'POST', body, admin: true }),
  updateProduct: (id, body) =>
    request(`/admin/products/${id}`, { method: 'PATCH', body, admin: true }),
  listOrders: (status) =>
    request(`/admin/orders${status ? `?status=${status}` : ''}`, { admin: true }),
  addOrder: (body) => request('/admin/orders', { method: 'POST', body, admin: true }),
  cancelOrder: (id) => request(`/admin/orders/${id}/cancel`, { method: 'POST', admin: true }),
  sendInvoice: (id) =>
    request(`/admin/orders/${id}/send-invoice`, { method: 'POST', admin: true }),
}