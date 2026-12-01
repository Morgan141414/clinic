// API client for Dental Atelier
// All requests go through /api/v1/

const API_BASE = import.meta.env.VITE_API_URL ?? "/api/v1"

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public detail?: string
  ) {
    super(message)
    this.name = "ApiError"
  }
}

interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}

const TOKEN_KEY = "dental_atelier_tokens"

function readTokens(): AuthTokens | null {
  try {
    const raw = localStorage.getItem(TOKEN_KEY)
    return raw ? (JSON.parse(raw) as AuthTokens) : null
  } catch {
    return null
  }
}

function writeTokens(tokens: AuthTokens): void {
  localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens))
}

export function clearTokens(): void {
  localStorage.removeItem(TOKEN_KEY)
}

export function hasTokens(): boolean {
  return readTokens() !== null
}

let refreshPromise: Promise<AuthTokens | null> | null = null

async function rawRequest<T>(
  path: string,
  init: RequestInit = {}
): Promise<T> {
  const headers = new Headers(init.headers)
  if (!headers.has("Accept")) headers.set("Accept", "application/json")

  const response = await fetch(`${API_BASE}${path}`, { ...init, headers })

  if (!response.ok) {
    let detail = `API error: ${response.status}`
    try {
      const payload = (await response.json()) as { detail?: string }
      if (payload.detail) detail = payload.detail
    } catch {
      // keep HTTP status as error
    }
    throw new ApiError(detail, response.status, detail)
  }

  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

async function refreshAccessToken(): Promise<AuthTokens | null> {
  if (!refreshPromise) {
    const current = readTokens()
    if (!current) return null
    refreshPromise = rawRequest<AuthTokens>("/auth/refresh", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: current.refresh_token }),
    })
      .then((tokens) => {
        writeTokens(tokens)
        return tokens
      })
      .catch(() => {
        clearTokens()
        return null
      })
      .finally(() => {
        refreshPromise = null
      })
  }
  return refreshPromise
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
  retry = true
): Promise<T> {
  const tokens = readTokens()
  const headers = new Headers(init.headers)
  if (!headers.has("Accept")) headers.set("Accept", "application/json")
  if (tokens?.access_token) {
    headers.set("Authorization", `Bearer ${tokens.access_token}`)
  }

  try {
    return await rawRequest<T>(path, { ...init, headers })
  } catch (error) {
    if (
      retry &&
      error instanceof ApiError &&
      error.status === 401 &&
      tokens
    ) {
      const refreshed = await refreshAccessToken()
      if (refreshed) return apiRequest<T>(path, init, false)
    }
    throw error
  }
}

// Auth API
export async function login(
  email: string,
  password: string
): Promise<AuthTokens> {
  const tokens = await rawRequest<AuthTokens>("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  })
  writeTokens(tokens)
  return tokens
}

export async function logout(): Promise<void> {
  const tokens = readTokens()
  try {
    if (tokens?.refresh_token) {
      await rawRequest<void>("/auth/logout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: tokens.refresh_token }),
      })
    }
  } finally {
    clearTokens()
  }
}

export interface CurrentUser {
  id: string
  email?: string
  permissions: string[]
  clinic_id: string | null
}

export function fetchCurrentUser(): Promise<CurrentUser> {
  return apiRequest<CurrentUser>("/auth/me")
}

// Domain API
export function fetchPatients(signal?: AbortSignal) {
  return apiRequest<unknown[]>("/patients", { signal })
}

export function fetchPatient(patientId: string, signal?: AbortSignal) {
  return apiRequest<unknown>(`/patients/${patientId}`, { signal })
}

export function fetchMedicalRecords(patientId: string, signal?: AbortSignal) {
  return apiRequest<unknown[]>(`/patients/${patientId}/medical-records`, { signal })
}

export function createMedicalRecord(patientId: string, payload: unknown) {
  return apiRequest<unknown>(`/patients/${patientId}/medical-records`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  })
}

export function fetchDoctors(signal?: AbortSignal) {
  return apiRequest<unknown[]>("/doctors", { signal })
}

export function fetchAppointments(signal?: AbortSignal) {
  return apiRequest<unknown[]>("/appointments", { signal })
}

export interface SmartBookingPayload {
  scenario: string
  service_code?: string
  contact: { name: string; phone: string; email?: string }
  preferred_at?: string
  answers: Record<string, unknown>
  selected_teeth: string[]
  consent_version: string
  medical_consent: boolean
  marketing_consent: boolean
}

export interface SmartBookingResponse {
  id: string
  scenario: string
  status: string
  priority: string
  created_at: string
}

export function createSmartBooking(payload: SmartBookingPayload) {
  return rawRequest<SmartBookingResponse>("/booking/requests", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  })
}

export function fetchSmartBookings(signal?: AbortSignal) {
  return apiRequest<unknown[]>("/booking/requests", { signal })
}
