'use client'

import { useEffect, useRef, useState } from 'react'

export default function VideoFeed() {
  const videoRef = useRef<HTMLVideoElement>(null)
  const [active, setActive] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let stream: MediaStream | null = null

    async function start() {
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: 1280, height: 720, facingMode: 'user' },
        })
        if (videoRef.current) {
          videoRef.current.srcObject = stream
          await videoRef.current.play()
          setActive(true)
        }
      } catch (err) {
        setError('Camera access denied or unavailable')
      }
    }

    start()
    return () => {
      stream?.getTracks().forEach((t) => t.stop())
    }
  }, [])

  return (
    <div className="absolute inset-0 bg-slate-950">
      {active ? (
        <video
          ref={videoRef}
          className="w-full h-full object-cover opacity-60"
          playsInline
          muted
        />
      ) : (
        <div className="flex flex-col items-center justify-center w-full h-full gap-3 text-slate-600">
          <div className="w-16 h-16 border-2 border-slate-700 rounded-full flex items-center justify-center">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
              <path d="M23 7L16 12 23 17V7z"/>
              <rect x="1" y="5" width="15" height="14" rx="2" ry="2"/>
            </svg>
          </div>
          <p className="text-sm font-mono">{error ?? 'Starting camera…'}</p>
          {error && (
            <p className="text-xs text-slate-700">AR overlay running in synthetic mode</p>
          )}
        </div>
      )}
    </div>
  )
}
