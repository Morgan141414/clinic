import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useAuth } from "@/hooks/useAuth"

export function LoginPage() {
  const navigate = useNavigate()
  const { login, isLoading, error } = useAuth()
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [localError, setLocalError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLocalError(null)
    try {
      await login(email, password)
      navigate("/admin", { replace: true })
    } catch (err) {
      setLocalError(
        err instanceof Error ? err.message : "Ошибка авторизации"
      )
    }
  }

  const displayError = localError ?? error

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-ivory to-soft-blue p-6">
      <div className="w-full max-w-[440px] bg-white p-10 md:p-12 shadow-elevated rounded-lg">
        <span className="text-3xl font-light text-navy block mb-8">✦</span>
        <h1 className="text-4xl md:text-5xl font-medium tracking-tight text-navy mb-3">
          <em className="font-display not-italic">Dental</em> CRM
        </h1>
        <p className="text-xs text-muted leading-relaxed mb-6">
          Вход в систему управления клиникой.<br />
          Используйте учётные данные, предоставленные администратором.
        </p>

        {displayError && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-xs p-3 rounded mb-4">
            {displayError}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="email" className="text-xs text-muted mb-1.5 block">
              Email
            </Label>
            <Input
              id="email"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@dentalatelier.kz"
              required
            />
          </div>
          <div>
            <Label htmlFor="password" className="text-xs text-muted mb-1.5 block">
              Пароль
            </Label>
            <Input
              id="password"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>
          <Button type="submit" className="w-full" disabled={isLoading}>
            {isLoading ? "Вход..." : "Войти в систему"}
          </Button>
        </form>

        <small className="block text-[9px] text-muted/60 leading-relaxed mt-5">
          Доступ к CRM ограничен авторизованными сотрудниками клиники.
          Данные пациентов защищены в соответствии с законодательством РК.
        </small>
      </div>
    </div>
  )
}
