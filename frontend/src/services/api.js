const BASE_URL = '/api/v1'

export function getToken() {
  return localStorage.getItem('afa_token')
}

export function setToken(token) {
  localStorage.setItem('afa_token', token)
}

export function clearToken() {
  localStorage.removeItem('afa_token')
  localStorage.removeItem('afa_user')
}

export async function apiFetch(path, { method = 'GET', body, auth = true, isForm = false } = {}) {
  const headers = {}
  const token = getToken()
  if (auth && token) headers['Authorization'] = `Bearer ${token}`
  if (body && !isForm) headers['Content-Type'] = 'application/json'

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
  })

  if (!response.ok) {
    let detail = `Error ${response.status}`
    try {
      const data = await response.json()
      detail = data.detail || detail
    } catch {
      /* ignore */
    }
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }

  if (response.status === 204) return null
  const contentType = response.headers.get('content-type') || ''
  return contentType.includes('application/json') ? response.json() : response.text()
}

export const authApi = {
  async login(username, password) {
    const params = new URLSearchParams()
    params.append('username', username)
    params.append('password', password)
    const data = await apiFetch('/auth/login', { method: 'POST', body: params, isForm: true, auth: false })
    setToken(data.access_token)
    return data
  },
  me() {
    return apiFetch('/auth/me')
  },
}
