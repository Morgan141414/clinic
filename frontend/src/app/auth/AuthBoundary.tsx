import { useCallback, useState, type ReactNode } from 'react'

type AuthBoundaryProps = { children: ReactNode }

export function AuthBoundary({ children }: AuthBoundaryProps) {
  const [authenticated, setAuthenticated] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const signIn = useCallback(() => {
    setSubmitting(true)
    window.setTimeout(() => {
      setAuthenticated(true)
      setSubmitting(false)
    }, 350)
  }, [])

  if (!authenticated) {
    return <main className="auth-page"><section className="auth-card" aria-labelledby="auth-title"><span className="brand-mark" aria-hidden="true">✦</span><div className="eyebrow"><span /> ЗАЩИЩЁННАЯ ЗОНА</div><h1 id="auth-title">Вход в <em>CRM.</em></h1><p>Для демо-режима используйте кнопку ниже. Реальная авторизация подключается к backend API.</p><button className="button" onClick={signIn} disabled={submitting}>{submitting ? 'Входим…' : 'Войти в кабинет'} <span>↗</span></button><small>Данные CRM доступны только авторизованным сотрудникам.</small></section></main>
  }

  return <>{children}</>
}

