'use client'

import { useEffect, useState } from 'react'
import { getSessions, createSession, endSession } from '@/lib/api'
import { useStore } from '@/lib/store'
import type { ARSession } from '@/types/ar'

export default function SessionList() {
  const [sessions, setSessions] = useState<ARSession[]>([])
  const { activeSession, setActiveSession } = useStore()

  async function load() {
    try {
      setSessions(await getSessions())
    } catch {}
  }

  useEffect(() => { load() }, [])

  async function handleNew() {
    const name = `Session ${new Date().toLocaleTimeString()}`
    try {
      const s = await createSession(name)
      setActiveSession(s)
      await load()
    } catch {}
  }

  async function handleEnd() {
    if (!activeSession) return
    try {
      await endSession(activeSession.id)
      setActiveSession(null)
      await load()
    } catch {}
  }

  return (
    <div className="panel p-3">
      <div className="flex items-center justify-between mb-2">
        <p className="text-xs text-slate-500 uppercase tracking-widest">Sessions</p>
        <div className="flex gap-1">
          {activeSession ? (
            <button onClick={handleEnd} className="px-2 py-0.5 text-xs border border-red-800 text-red-400 rounded hover:bg-red-950 transition-colors">
              End
            </button>
          ) : (
            <button onClick={handleNew} className="px-2 py-0.5 text-xs border border-cyan-800 text-cyan-400 rounded hover:bg-cyan-950 transition-colors">
              New
            </button>
          )}
        </div>
      </div>
      {activeSession && (
        <div className="mb-2 px-2 py-1 bg-cyan-950 border border-cyan-800 rounded text-xs font-mono text-cyan-300">
          ● {activeSession.name}
        </div>
      )}
      <div className="space-y-1 max-h-32 overflow-y-auto">
        {sessions.slice(0, 8).map((s) => (
          <div key={s.id} className="flex items-center justify-between text-xs text-slate-500">
            <span className="truncate">{s.name}</span>
            <span className={s.ended_at ? 'text-slate-700' : 'text-cyan-600'}>
              {s.ended_at ? 'done' : 'live'}
            </span>
          </div>
        ))}
        {sessions.length === 0 && (
          <p className="text-xs text-slate-700">No sessions yet</p>
        )}
      </div>
    </div>
  )
}
