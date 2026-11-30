export type PatientStatus = 'demo'

export interface Patient {
  id: string
  display_name: string
  birth_date: string | null
  phone: string | null
  status: PatientStatus
}

export interface Doctor {
  id: string
  display_name: string
  specialty: string
  status: 'demo'
}

export type AppointmentStatus = 'new' | 'confirmed' | 'completed' | 'cancelled' | 'no_show'

export interface Appointment {
  id: string
  patient_id: string
  doctor_id: string
  starts_at: string
  duration_minutes: number
  status: AppointmentStatus
}

export type ToothCondition =
  | 'healthy'
  | 'caries'
  | 'pulpitis'
  | 'filling'
  | 'crown'
  | 'missing'
  | 'needs_treatment'

export type ToothSurface = 'occlusal' | 'mesial' | 'distal' | 'vestibular' | 'oral'

export interface ToothState {
  tooth: string
  condition: ToothCondition
  surfaces: Partial<Record<ToothSurface, ToothCondition>>
  note: string | null
}

export interface Odontogram {
  patient_id: string
  notation: 'FDI'
  teeth: ToothState[]
  version: number
}
