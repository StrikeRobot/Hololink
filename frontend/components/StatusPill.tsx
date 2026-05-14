'use client'

import { useStore } from '@/lib/store'

const QUALITY_COLORS = {
  good: 'bg-emerald-500',
  poor: 'bg-amber-500',
  lost: 'bg-red-600',
}

export default function StatusPill() {
  const { connected, tracking, jointState } = useStore()

  return (
    <div className="flex items-center gap-2 text-xs font-mono">
      <span className={`w-2 h-2 rounded-full ${connected ? 'bg-cyan-400 shadow-[0_0_6px_#06b6d4]' : 'bg-slate-600'}`} />
      <span className={connected ? 'text-cyan-400' : 'text-slate-500'}>
        {connected ? 'CONNECTED' : 'OFFLINE'}
      </span>
      {connected && (
        <>
          <span className="text-slate-700">|</span>
          <span className={`w-2 h-2 rounded-full ${QUALITY_COLORS[tracking]}`} />
          <span className="text-slate-400 uppercase">{tracking}</span>
          <span className="text-slate-700">|</span>
          <span className="text-slate-500">{jointState.latency_ms.toFixed(1)}ms</span>
        </>
      )}
    </div>
  )
}
