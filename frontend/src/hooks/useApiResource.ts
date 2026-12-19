import { useEffect, useState } from 'react'
import { api, getApiErrorMessage } from '../services/api'

export function useApiResource<T>(url: string, initialData: T, intervalMs = 0) {
  const [state, setState] = useState<{url: string; data: T; error: string; updatedAt: number | null}>({ url: '', data: initialData, error: '', updatedAt: null })
  useEffect(() => {
    const controller = new AbortController()
    let busy = false
    const load = async () => {
      if (busy || controller.signal.aborted) return
      busy = true
      try {
        const response = await api.get<T>(url, { signal: controller.signal })
        if (!controller.signal.aborted) setState({ url, data: response.data, error: '', updatedAt: Date.now() })
      } catch (error) {
        if (!controller.signal.aborted) setState(previous => ({ ...previous, url, error: getApiErrorMessage(error) }))
      } finally { busy = false }
    }
    void load()
    const interval = intervalMs ? window.setInterval(() => { if (!document.hidden) void load() }, intervalMs) : undefined
    const onFocus = () => { if (intervalMs) void load() }
    window.addEventListener('focus', onFocus)
    return () => {
      controller.abort()
      window.clearInterval(interval)
      window.removeEventListener('focus', onFocus)
    }
  }, [url, intervalMs])
  return { data: state.url === url ? state.data : initialData, loading: state.url !== url, error: state.url === url ? state.error : '', updatedAt: state.url === url ? state.updatedAt : null }
}
