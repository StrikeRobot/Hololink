'use client'

import { useStore } from '@/lib/store'

const RAD_TO_DEG = 180 / Math.PI
const JOINT_NAMES = ['θ₁ Base', 'θ₂ Shoulder', 'θ₃ Elbow', 'θ₄ Wrist 1', 'θ₅ Wrist 2', 'θ₆ Wrist 3']

function bar(value: number): number {
  return ((value + Math.PI) / (2 * Math.PI)) * 100
}

export default function JointPanel() {
  const { jointState } = useStore()
  const { angles, gripper } = jointState

  return (
    <div className="panel p-3">
      <p className="text-xs text-slate-500 mb-2 uppercase tracking-widest">Joint State</p>
      <div className="space-y-1.5">
        {angles.map((angle, i) => (
          <div key={i} className="flex items-center gap-2">
            <span className="w-20 text-xs text-slate-500 font-mono shrink-0">{JOINT_NAMES[i]}</span>
            <div className="flex-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
              <div
                className="h-full bg-cyan-500 rounded-full transition-all duration-100"
                style={{ width: `${bar(angle)}%` }}
              />
            </div>
            <span className="w-12 text-right text-xs font-mono text-slate-400">
              {(angle * RAD_TO_DEG).toFixed(0)}°
            </span>
          </div>
        ))}
        <div className="flex items-center gap-2 mt-2 pt-2 border-t border-slate-800">
          <span className="w-20 text-xs text-slate-500 font-mono shrink-0">Gripper</span>
          <div className="flex-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-emerald-500 rounded-full transition-all duration-150"
              style={{ width: `${gripper * 100}%` }}
            />
          </div>
          <span className="w-12 text-right text-xs font-mono text-slate-400">
            {(gripper * 100).toFixed(0)}%
          </span>
        </div>
      </div>
    </div>
  )
}
