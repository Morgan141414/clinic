import { useState, useEffect, useCallback, useRef } from "react"
import {
  fetchCurrentUser,
  login as apiLogin,
  logout as apiLogout,
  hasTokens,
  clearTokens,
  isAbortError,
  isApiError,
  type CurrentUser,
} from "@/services/api"

interface AuthState {
  user: CurrentUser | null
  isLoading: boolean
  error: string | null
}

export function useAuth() {
  const mountedRef = useRef(true)
  const requestControllerRef = useRef<AbortController | null>(null)
  const [state, setState] = useState<AuthState>({
    user: null,
    isLoading: true,
    error: null,
  })

  const loadUser = useCallback(async () => {
    requestControllerRef.current?.abort()

    if (!hasTokens()) {
      if (mountedRef.current) setState({ user: null, isLoading: false, error: null })
      return
    }

    const controller = new AbortController()
    requestControllerRef.current = controller
    try {
      const user = await fetchCurrentUser(controller.signal)
      if (mountedRef.current && !controller.signal.aborted) {
        setState({ user, isLoading: false, error: null })
      }
    } catch (error) {
      if (isAbortError(error) || controller.signal.aborted || !mountedRef.current) return

      if (isApiError(error) && error.status === 401) {
        clearTokens()
        setState({ user: null, isLoading: false, error: null })
        return
      }

      const message = error instanceof Error ? error.message : "Не удалось проверить сессию"
      setState({ user: null, isLoading: false, error: message })
    } finally {
      if (requestControllerRef.current === controller) {
        requestControllerRef.current = null
      }
    }
  }, [])

  useEffect(() => {
    mountedRef.current = true
    void loadUser()
    return () => {
      mountedRef.current = false
      requestControllerRef.current?.abort()
    }
  }, [loadUser])

  const login = useCallback(
    async (email: string, password: string) => {
      setState((prev) => ({ ...prev, isLoading: true, error: null }))
      try {
        await apiLogin(email, password)
        await loadUser()
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Ошибка авторизации"
        setState({ user: null, isLoading: false, error: message })
        throw err
      }
    },
    [loadUser]
  )

  const logout = useCallback(async () => {
    try {
      await apiLogout()
    } finally {
      setState({ user: null, isLoading: false, error: null })
    }
  }, [])

  return {
    user: state.user,
    isLoading: state.isLoading,
    error: state.error,
    login,
    logout,
  }
}
