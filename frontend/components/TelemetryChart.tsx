'use client'

import { useStore } from '@/lib/store'

const COLORS = ['#06b6d4', '#22d3ee', '#67e8f9', '#a5f3fc', '#f59e0b', '#34d399']
const W = 240
const H = 48

function sparkline(values: number[], color: string): string {
  if (values.length < 2) return ''
  const min = Math.min(...values)
  const max = Math.max(...values)
  const range = max - min || 1
  const step = W / (values.length - 1)
  const points = values.map((v, i) => {
    const x = i * step
    const y = H - ((v - min) / range) * (H - 4) - 2
    return `${x},${y}`
  })
  return `M${points.join(' L')}`
}

export default function TelemetryChart() {
  const { telemetryHistory } = useStore()

  const series = Array.from({ length: 6 }, (_, i) =>
    telemetryHistory.map((s) => s.angles[i] ?? 0)
  )

  return (
    <div className="panel p-3">
      <p className="text-xs text-slate-500 mb-2 uppercase tracking-widest">
        Joint Velocity — last {telemetryHistory.length} ticks
      </p>
      <svg width="100%" viewBox={`0 0 ${W} ${H}`} className="overflow-visible">
        {series.map((vals, i) => (
          <path
            key={i}
            d={sparkline(vals, COLORS[i])}
            stroke={COLORS[i]}
            strokeWidth={1.2}
            fill="none"
            opacity={0.8}
          />
        ))}
      </svg>
      <div className="flex flex-wrap gap-x-2 gap-y-0.5 mt-1">
        {COLORS.map((c, i) => (
          <span key={i} className="flex items-center gap-0.5 text-xs font-mono" style={{ color: c }}>
            <span style={{ background: c }} className="w-2 h-0.5 inline-block rounded" />
            θ{i + 1}
          </span>
        ))}
      </div>
    </div>
  )
}
