import { create } from 'zustand'
import type { JointSnapshot, VisionStatus, ARSession, TrackingQuality } from '@/types/ar'

interface HololinkState {
  // Connection
  connected: boolean
  setConnected: (v: boolean) => void

  // Joint state (live)
  jointState: JointSnapshot
  setJointState: (s: JointSnapshot) => void

  // Telemetry history (rolling 120 points)
  telemetryHistory: JointSnapshot[]

  // Vision / tracking
  tracking: TrackingQuality
  setTracking: (q: TrackingQuality) => void
  lastGestureCmd: string | null
  setLastGestureCmd: (cmd: string | null) => void

  // Active session
  activeSession: ARSession | null
  setActiveSession: (s: ARSession | null) => void

  // UI
  showJointPanel: boolean
  toggleJointPanel: () => void
}

export const useStore = create<HololinkState>((set) => ({
  connected: false,
  setConnected: (connected) => set({ connected }),

  jointState: { angles: [0, -1.5707, 0, -1.5707, 0, 0], gripper: 0, latency_ms: 0, ts: 0 },
  setJointState: (s) =>
    set((state) => ({
      jointState: s,
      telemetryHistory: [...state.telemetryHistory.slice(-119), s],
    })),

  telemetryHistory: [],

  tracking: 'lost',
  setTracking: (tracking) => set({ tracking }),
  lastGestureCmd: null,
  setLastGestureCmd: (lastGestureCmd) => set({ lastGestureCmd }),

  activeSession: null,
  setActiveSession: (activeSession) => set({ activeSession }),

  showJointPanel: true,
  toggleJointPanel: () => set((s) => ({ showJointPanel: !s.showJointPanel })),
}))
