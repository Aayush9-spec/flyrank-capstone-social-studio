import {
  useState,
  useEffect,
  useCallback,
  useRef,
} from 'react'

export function useQuery<T>(
  fetcher: () => Promise<T>,
  interval = 0,
) {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const fetcherRef = useRef(fetcher)
  const mounted = useRef(false)
  const running = useRef(false)

  useEffect(() => {
    fetcherRef.current = fetcher
  }, [fetcher])

  const refresh = useCallback(async () => {
    if (running.current) return

    running.current = true

    try {
      const result = await fetcherRef.current()

      if (mounted.current) {
        setData(result)
        setError('')
      }
    } catch (err) {
      if (mounted.current) {
        setError(
          err instanceof Error
            ? err.message
            : 'Unable to load data',
        )
      }
    } finally {
      running.current = false

      if (mounted.current) {
        setLoading(false)
      }
    }
  }, [])

  useEffect(() => {
    mounted.current = true

    void refresh()

    const timer = interval > 0
      ? window.setInterval(() => void refresh(), interval)
      : undefined

    return () => {
      mounted.current = false

      if (timer !== undefined) {
        window.clearInterval(timer)
      }
    }
  }, [refresh, interval])

  return {
    data,
    loading,
    error,
    refresh,
  }
}
