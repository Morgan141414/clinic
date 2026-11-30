import type { Appointment, Doctor, Odontogram, Patient } from './types'

export type AuthTokens = { access_token: string; refresh_token: string }
export type AuthCredentials = { email: string; password: string }

const AUTH_STORAGE_KEY = 'clinic.auth.session'

const DEMO_PATIENT_ID = '11111111-1111-4111-8111-111111111111'
const DEMO_DOCTOR_ID = '22222222-2222-4222-8222-222222222222'

const demoPatients: Patient[] = [
  {
    id: DEMO_PATIENT_ID,
    display_name: 'Demo Patient',
    birth_date: '1990-01-01',
    phone: '+7 700 000 00 00',
    status: 'demo',
  },
]

const demoDoctors: Doctor[] = [
  {
    id: DEMO_DOCTOR_ID,
    display_name: 'Dr. Demo',
    specialty: 'General dentistry',
    status: 'demo',
  },
]

const demoAppointments: Appointment[] = []

const demoOdontogram: Odontogram = {
  patient_id: DEMO_PATIENT_ID,
  notation: 'FDI',
  teeth: [
    {
      tooth: '16',
      condition: 'needs_treatment',
      surfaces: { occlusal: 'caries' },
      note: null,
    },
  ],
  version: 1,
}

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export function apiBaseUrl(): string | null {
  const configuredUrl = import.meta.env.VITE_API_URL?.trim()
  if (!configuredUrl) return null

  const normalizedUrl = configuredUrl.replace(/\/$/, '')
  return normalizedUrl.endsWith('/api/v1') ? normalizedUrl : `${normalizedUrl}/api/v1`
}

export function isDemoMode(): boolean {
  return apiBaseUrl() === null
}

function readTokens(): AuthTokens | null {
  try {
    const raw = window.sessionStorage.getItem(AUTH_STORAGE_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw) as Partial<AuthTokens>
    return parsed.access_token && parsed.refresh_token
      ? { access_token: parsed.access_token, refresh_token: parsed.refresh_token }
      : null
  } catch {
    return null
  }
}

function writeTokens(tokens: AuthTokens): void {
  window.sessionStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(tokens))
}

function clearTokens(): void {
  window.sessionStorage.removeItem(AUTH_STORAGE_KEY)
}

export function hasAuthSession(): boolean {
  return readTokens() !== null
}

let refreshPromise: Promise<AuthTokens | null> | null = null

async function rawRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const baseUrl = apiBaseUrl()
  if (!baseUrl) throw new Error('VITE_API_URL is not configured')

  const headers = new Headers(init.headers)
  headers.set('Accept', 'application/json')
  const response = await fetch(`${baseUrl}${path}`, {
    ...init,
    headers,
  })

  if (!response.ok) {
    let detail = `API request failed: ${response.status}`
    try {
      const payload = await response.json() as { detail?: string }
      if (payload.detail) detail = payload.detail
    } catch {
      // Keep the HTTP status as the useful error when the response is not JSON.
    }
    throw new ApiError(detail, response.status)
  }

  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

async function refreshAccessToken(): Promise<AuthTokens | null> {
  if (!refreshPromise) {
    const current = readTokens()
    if (!current) return null
    refreshPromise = rawRequest<AuthTokens>('/auth/refresh', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: current.refresh_token }),
    }).then((tokens) => {
      writeTokens(tokens)
      return tokens
    }).catch(() => {
      clearTokens()
      return null
    }).finally(() => {
      refreshPromise = null
    })
  }
  return refreshPromise
}

export async function apiRequest<T>(path: string, init: RequestInit = {}, retry = true): Promise<T> {
  const tokens = readTokens()
  const headers = new Headers(init.headers)
  headers.set('Accept', 'application/json')
  if (tokens?.access_token) headers.set('Authorization', `Bearer ${tokens.access_token}`)

  try {
    return await rawRequest<T>(path, { ...init, headers })
  } catch (error) {
    if (retry && error instanceof ApiError && error.status === 401 && tokens) {
      const refreshed = await refreshAccessToken()
      if (refreshed) return apiRequest<T>(path, init, false)
    }
    throw error
  }
}

export function login(credentials: AuthCredentials): Promise<AuthTokens> {
  return rawRequest<AuthTokens>('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(credentials),
  }).then((tokens) => {
    writeTokens(tokens)
    return tokens
  })
}

export async function logout(): Promise<void> {
  const tokens = readTokens()
  try {
    if (tokens?.refresh_token && !isDemoMode()) {
      await rawRequest<void>('/auth/logout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: tokens.refresh_token }),
      })
    }
  } finally {
    clearTokens()
  }
}

export function getCurrentUser<T = unknown>(): Promise<T> {
  return apiRequest<T>('/auth/me')
}

async function withDemoFallback<T>(request: () => Promise<T>, fallback: T): Promise<T> {
  if (isDemoMode()) return fallback
  return request()
}

export function fetchPatients(signal?: AbortSignal): Promise<Patient[]> {
  return withDemoFallback(() => apiRequest<Patient[]>('/patients', { signal }), demoPatients)
}

export function fetchDoctors(signal?: AbortSignal): Promise<Doctor[]> {
  return withDemoFallback(() => apiRequest<Doctor[]>('/doctors', { signal }), demoDoctors)
}

export function fetchAppointments(signal?: AbortSignal): Promise<Appointment[]> {
  return withDemoFallback(() => apiRequest<Appointment[]>('/appointments', { signal }), demoAppointments)
}

export function fetchOdontogram(patientId: string): Promise<Odontogram> {
  const fallback = { ...demoOdontogram, patient_id: patientId }
  return withDemoFallback(() => apiRequest<Odontogram>(`/patients/${patientId}/odontogram`), fallback)
}
