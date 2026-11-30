import { useCallback, useEffect, useState } from 'react'
import { fetchAppointments, fetchDoctors, fetchPatients } from '../../../api'
import type { Appointment, Doctor, Patient } from '../../../types'

export type CrmData = { patients: Patient[]; doctors: Doctor[]; appointments: Appointment[] }

export function useCrmData() {
  const [data, setData] = useState<CrmData>({ patients: [], doctors: [], appointments: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [patients, doctors, appointments] = await Promise.all([fetchPatients(), fetchDoctors(), fetchAppointments()])
      setData({ patients, doctors, appointments })
    } catch (cause) {
      setError(cause instanceof Error ? cause : new Error('Unknown API error'))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { void load() }, [load])
  return { ...data, loading, error, reload: load }
}

