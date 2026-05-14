import type { ARSession, Marker, CalibrationMatrix } from '@/types/ar'

const BASE = process.env.NEXT_PUBLIC_API_BASE ?? 'http://localhost:8000'

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)
  if (res.status === 204) return undefined as T
  return res.json()
}

// Sessions
export const getSessions = () => req<ARSession[]>('/sessions/')
export const createSession = (name: string) =>
  req<ARSession>('/sessions/', { method: 'POST', body: JSON.stringify({ name }) })
export const endSession = (id: number) =>
  req<ARSession>(`/sessions/${id}/end`, { method: 'PATCH' })
export const deleteSession = (id: number) =>
  req<void>(`/sessions/${id}`, { method: 'DELETE' })

// Markers
export const getMarkers = (activeOnly = false) =>
  req<Marker[]>(`/markers/${activeOnly ? '?active_only=true' : ''}`)
export const createMarker = (data: Omit<Marker, 'id' | 'created_at'>) =>
  req<Marker>('/markers/', { method: 'POST', body: JSON.stringify(data) })
export const updateMarker = (markerId: number, data: Partial<Marker>) =>
  req<Marker>(`/markers/${markerId}`, { method: 'PATCH', body: JSON.stringify(data) })
export const deleteMarker = (markerId: number) =>
  req<void>(`/markers/${markerId}`, { method: 'DELETE' })

// Robot
export const getRobotState = () =>
  req<{ angles: number[]; gripper: number; latency_ms: number; ts: number }>('/robot/state')
export const getTelemetry = (n = 60) =>
  req<Array<{ ts: number; angles: number[]; gripper: number; latency_ms: number }>>(`/robot/telemetry?n=${n}`)

// Calibration
export const getCalibration = () => req<CalibrationMatrix>('/calibration/')
export const setCalibration = (matrix: number[][]) =>
  req<CalibrationMatrix>('/calibration/', { method: 'PUT', body: JSON.stringify({ matrix }) })
export const resetCalibration = () => req<void>('/calibration/', { method: 'DELETE' })
