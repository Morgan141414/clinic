import { useState, useEffect, useCallback } from "react"
import {
  fetchCurrentUser,
  login as apiLogin,
  logout as apiLogout,
  hasTokens,
  clearTokens,
  type CurrentUser,
} from "@/services/api"

interface AuthState {
  user: CurrentUser | null
  isLoading: boolean
  error: string | null
}

export function useAuth() {
  const [state, setState] = useState<AuthState>({
    user: null,
    isLoading: true,
    error: null,
  })

  const loadUser = useCallback(async () => {
    if (!hasTokens()) {
      setState({ user: null, isLoading: false, error: null })
      return
    }
    try {
      const user = await fetchCurrentUser()
      setState({ user, isLoading: false, error: null })
    } catch {
      clearTokens()
      setState({ user: null, isLoading: false, error: null })
    }
  }, [])

  useEffect(() => {
    void loadUser()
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
