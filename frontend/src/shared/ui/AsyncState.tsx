import type { ReactNode } from 'react'

type AsyncStateProps = {
  loading: boolean
  error: Error | null
  onRetry?: () => void
  children: ReactNode
}

export function AsyncState({ loading, error, onRetry, children }: AsyncStateProps) {
  if (loading) {
    return <div className="async-state" role="status" aria-live="polite"><span className="loading-spinner" aria-hidden="true" /> Загрузка данных…</div>
  }

  if (error) {
    return <div className="async-state async-state-error" role="alert"><strong>Не удалось загрузить данные.</strong><span>{error.message}</span>{onRetry && <button className="button small" onClick={onRetry}>Повторить</button>}</div>
  }

  return <>{children}</>
}

