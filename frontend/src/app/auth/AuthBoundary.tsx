import { createContext, useCallback, useContext, useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { ApiError, getCurrentUser, hasAuthSession, isDemoMode, login, logout } from '../../api'

type AuthBoundaryProps = { children: ReactNode }
type AuthContextValue = { demo: boolean; logout: () => Promise<void> }

const AuthContext = createContext<AuthContextValue | null>(null)

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth must be used inside AuthBoundary')
  return value
}

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return 'Неверный email или пароль.'
    if (error.status >= 500) return 'Сервис временно недоступен. Попробуйте позже.'
  }
  if (error instanceof TypeError) return 'Не удалось связаться с API. Проверьте адрес backend и подключение.'
  return error instanceof Error ? error.message : 'Не удалось выполнить вход.'
}

export function AuthBoundary({ children }: AuthBoundaryProps) {
  const demoEnvironment = isDemoMode()
  const [authenticated, setAuthenticated] = useState(false)
  const [demo, setDemo] = useState(false)
  const [checking, setChecking] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  useEffect(() => {
    let active = true
    async function restoreSession() {
      if (demoEnvironment || !hasAuthSession()) {
        if (active) setChecking(false)
        return
      }
      try {
        await getCurrentUser()
        if (active) setAuthenticated(true)
      } catch (cause) {
        if (active) setError(errorMessage(cause))
        await logout()
      } finally {
        if (active) setChecking(false)
      }
    }
    void restoreSession()
    return () => { active = false }
  }, [demoEnvironment])

  const submit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      await login({ email: email.trim(), password })
      setAuthenticated(true)
      setPassword('')
    } catch (cause) {
      setError(errorMessage(cause))
    } finally {
      setSubmitting(false)
    }
  }, [email, password])

  const enterDemo = useCallback(() => {
    setError(null)
    setDemo(true)
  }, [])

  const signOut = useCallback(async () => {
    setSubmitting(true)
    try {
      await logout()
    } finally {
      setAuthenticated(false)
      setDemo(false)
      setSubmitting(false)
    }
  }, [])

  if (checking) {
    return <main className="auth-page"><section className="auth-card" role="status" aria-live="polite"><span className="brand-mark" aria-hidden="true">✦</span><p>Проверяем сессию…</p></section></main>
  }

  if (authenticated || demo) {
    return <AuthContext.Provider value={{ demo, logout: signOut }}>{children}</AuthContext.Provider>
  }

  return <main className="auth-page">
    <section className="auth-card" aria-labelledby="auth-title">
      <span className="brand-mark" aria-hidden="true">✦</span>
      <div className="eyebrow"><span /> ЗАЩИЩЁННАЯ ЗОНА</div>
      <h1 id="auth-title">Вход в <em>CRM.</em></h1>
      <p>{demoEnvironment ? 'Войдите через backend API или откройте демонстрационный режим без реальных данных.' : 'Войдите, чтобы открыть рабочее пространство клиники.'}</p>
      {error && <div className="auth-error" role="alert">{error}</div>}
      <form onSubmit={submit}>
        <label>Email<input type="email" value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="username" required /></label>
        <label>Пароль<input type="password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="current-password" required /></label>
        <button className="button" type="submit" disabled={submitting}>{submitting ? 'Входим…' : 'Войти'} <span>↗</span></button>
      </form>
      {demoEnvironment && <button className="button demo-button" type="button" onClick={enterDemo} disabled={submitting}>Войти в DEMO <span>↗</span></button>}
      <small>{demoEnvironment ? 'DEMO: используются только синтетические данные. В production этот режим недоступен.' : 'CRM доступна только при успешной авторизации через backend API.'}</small>
    </section>
  </main>
}

