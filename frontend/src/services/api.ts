import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  withCredentials: true,
  timeout: 150000,
  headers: { 'X-Auth-Mode': 'cookie' },
})

export function getApiErrorMessage(error: unknown) {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) return 'Please check the entered information.'
    return error.response
      ? 'The request could not be completed. Please try again.'
      : 'Unable to reach the service. Check your connection and try again.'
  }
  return 'Something went wrong while loading this information.'
}

api.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401 && !String(error.config?.url).includes('/api/auth/')) {
    window.dispatchEvent(new Event('memora:expired'))
  }
  const config = error.config
  if (config) {
    const method = String(config.method || 'get').toLowerCase()
    const status = error.response?.status
    const retryableMethod = method === 'get' || (method === 'post' && Boolean(config.headers?.['Idempotency-Key']))
    const retryableStatus = !status || [408, 429, 500, 502, 503, 504].includes(status)
    const attempt = Number(config._retryAttempt || 0)
    if (retryableMethod && retryableStatus && attempt < 2) {
      config._retryAttempt = attempt + 1
      const retryAfter = Number(error.response?.headers?.['retry-after'])
      const delay = Number.isFinite(retryAfter) && retryAfter > 0
        ? retryAfter * 1000
        : 400 * (attempt + 1)
      return new Promise(resolve => window.setTimeout(resolve, delay)).then(() => api(config))
    }
  }
  return Promise.reject(error)
})
