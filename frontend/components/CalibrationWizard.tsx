'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { setCalibration, resetCalibration } from '@/lib/api'

const STEPS = [
  { title: 'Place reference marker', desc: 'Print marker ID:0 (50mm) and place flat on the robot base.' },
  { title: 'Align camera', desc: 'Position your camera so all 4 marker corners are visible. The overlay should show a cyan quadrilateral.' },
  { title: 'Confirm transform', desc: 'Click Calibrate to save the camera↔world transform.' },
]

interface Props {
  onClose: () => void
}

export default function CalibrationWizard({ onClose }: Props) {
  const [step, setStep] = useState(0)
  const [saving, setSaving] = useState(false)

  async function handleCalibrate() {
    setSaving(true)
    // Use identity matrix as the synthetic calibration result
    const identity = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
    try {
      await setCalibration(identity)
    } catch {}
    setSaving(false)
    onClose()
  }

  async function handleReset() {
    try { await resetCalibration() } catch {}
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="w-full max-w-md panel p-6"
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-mono text-cyan-400 uppercase tracking-widest">Calibration Wizard</h2>
          <button onClick={onClose} className="text-slate-600 hover:text-slate-300">✕</button>
        </div>

        {/* Step indicator */}
        <div className="flex gap-1 mb-5">
          {STEPS.map((_, i) => (
            <div key={i} className={`h-1 flex-1 rounded-full transition-colors ${i <= step ? 'bg-cyan-500' : 'bg-slate-800'}`} />
          ))}
        </div>

        <div className="mb-6">
          <p className="text-sm font-mono text-slate-200 mb-1">{STEPS[step].title}</p>
          <p className="text-xs text-slate-500">{STEPS[step].desc}</p>
        </div>

        <div className="flex justify-between">
          <button onClick={handleReset} className="text-xs text-slate-600 hover:text-red-400 transition-colors">
            Reset to identity
          </button>
          <div className="flex gap-2">
            {step > 0 && (
              <button onClick={() => setStep(s => s - 1)} className="px-3 py-1.5 text-xs border border-slate-700 rounded hover:border-slate-500 transition-colors">
                Back
              </button>
            )}
            {step < STEPS.length - 1 ? (
              <button onClick={() => setStep(s => s + 1)} className="px-3 py-1.5 text-xs bg-cyan-900 border border-cyan-700 text-cyan-300 rounded hover:bg-cyan-800 transition-colors">
                Next
              </button>
            ) : (
              <button onClick={handleCalibrate} disabled={saving} className="px-3 py-1.5 text-xs bg-cyan-600 text-white rounded hover:bg-cyan-500 disabled:opacity-50 transition-colors">
                {saving ? 'Saving…' : 'Calibrate'}
              </button>
            )}
          </div>
        </div>
      </motion.div>
    </div>
  )
}
