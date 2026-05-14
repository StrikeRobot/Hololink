export interface Marker {
  id: number
  marker_id: number
  label: string
  action: string
  size_mm: number
  active: boolean
  created_at: string
}

export interface JointSnapshot {
  angles: number[]
  gripper: number
  latency_ms: number
  ts: number
}

export interface ARCommand {
  name: string
  source: 'manual' | 'gesture' | 'marker'
  issued_at: string
}

export interface ARSession {
  id: number
  name: string
  started_at: string
  ended_at: string | null
  frame_count: number
  command_count: number
}

export interface DetectedMarker {
  marker_id: number
  corners: [number, number][]
  center: [number, number]
  confidence: number
}

export interface VisionStatus {
  tracking: 'good' | 'poor' | 'lost'
  marker_count: number
  gesture_cmd: string | null
}

export interface CalibrationMatrix {
  matrix: number[][]
  updated_at: string | null
}

export type TrackingQuality = 'good' | 'poor' | 'lost'
