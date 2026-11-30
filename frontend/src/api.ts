import type { Appointment, Doctor, Odontogram, Patient } from './types'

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

function apiBaseUrl(): string | null {
  const configuredUrl = import.meta.env.VITE_API_URL?.trim()
  if (!configuredUrl) return null

  const normalizedUrl = configuredUrl.replace(/\/$/, '')
  return normalizedUrl.endsWith('/api/v1') ? normalizedUrl : `${normalizedUrl}/api/v1`
}

async function get<T>(path: string): Promise<T> {
  const baseUrl = apiBaseUrl()
  if (!baseUrl) throw new Error('VITE_API_URL is not configured')

  const response = await fetch(`${baseUrl}${path}`, {
    headers: { Accept: 'application/json' },
  })

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`)
  }

  return response.json() as Promise<T>
}

async function withDemoFallback<T>(request: () => Promise<T>, fallback: T): Promise<T> {
  try {
    return await request()
  } catch {
    return fallback
  }
}

export function fetchPatients(): Promise<Patient[]> {
  return withDemoFallback(() => get<Patient[]>('/patients'), demoPatients)
}

export function fetchDoctors(): Promise<Doctor[]> {
  return withDemoFallback(() => get<Doctor[]>('/doctors'), demoDoctors)
}

export function fetchAppointments(): Promise<Appointment[]> {
  return withDemoFallback(() => get<Appointment[]>('/appointments'), demoAppointments)
}

export function fetchOdontogram(patientId: string): Promise<Odontogram> {
  const fallback = { ...demoOdontogram, patient_id: patientId }
  return withDemoFallback(() => get<Odontogram>(`/patients/${patientId}/odontogram`), fallback)
}
