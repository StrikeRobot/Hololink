'use client'

import dynamic from 'next/dynamic'
import { useEffect, useState } from 'react'
import { useStore } from '@/lib/store'
import { useWS } from '@/lib/ws'
import StatusPill from '@/components/StatusPill'
import CommandPalette from '@/components/CommandPalette'
import JointPanel from '@/components/JointPanel'
import TelemetryChart from '@/components/TelemetryChart'
import SessionList from '@/components/SessionList'
import CalibrationWizard from '@/components/CalibrationWizard'

// SSR-disabled: three.js / getUserMedia require browser
const ARScene = dynamic(() => import('@/components/ARScene'), { ssr: false })
const VideoFeed = dynamic(() => import('@/components/VideoFeed'), { ssr: false })
const MarkerOverlay = dynamic(() => import('@/components/MarkerOverlay'), { ssr: false })

export default function Home() {
  const { tracking, connected } = useStore()
  const { send } = useWS()
  const [showCalibration, setShowCalibration] = useState(false)

  return (
    <main className="flex flex-col h-screen overflow-hidden bg-slate-950">
      {/* Top bar */}
      <header className="flex items-center justify-between px-4 py-2 border-b border-slate-800 shrink-0">
        <div className="flex items-center gap-3">
          <span className="font-mono text-cyan-400 text-lg font-bold tracking-widest">
            HOLOLINK
          </span>
          <span className="text-slate-600 text-xs">AR ROBOT CONTROL</span>
        </div>
        <div className="flex items-center gap-2">
          <StatusPill />
          <button
            onClick={() => setShowCalibration(true)}
            className="px-3 py-1 text-xs border border-slate-700 rounded hover:border-cyan-600 hover:text-cyan-400 transition-colors"
          >
            Calibrate
          </button>
        </div>
      </header>

      {/* Main layout */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left column: video + AR overlay */}
        <div className="flex-1 relative min-w-0">
          <div className="relative w-full h-full">
            <VideoFeed />
            <MarkerOverlay />
            <div className="absolute inset-0 pointer-events-none">
              <ARScene />
            </div>
          </div>
        </div>

        {/* Right sidebar */}
        <aside className="w-72 flex flex-col gap-3 p-3 border-l border-slate-800 overflow-y-auto shrink-0">
          <CommandPalette onCommand={(name) => send({ type: 'cmd', name })} />
          <JointPanel />
          <TelemetryChart />
          <SessionList />
        </aside>
      </div>

      {showCalibration && (
        <CalibrationWizard onClose={() => setShowCalibration(false)} />
      )}
    </main>
  )
}
