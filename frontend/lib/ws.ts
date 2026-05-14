'use client'

import { useEffect, useRef, useCallback } from 'react'
import { useStore } from './store'

const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE ?? 'ws://localhost:8000'
const RECONNECT_DELAY_MS = 2000

export function useWS() {
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const { setConnected, setJointState, setTracking, setLastGestureCmd } = useStore()

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return

    const ws = new WebSocket(`${WS_BASE}/ws/control`)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      // start sending synthetic frame ticks
    }

    ws.onclose = () => {
      setConnected(false)
      reconnectTimer.current = setTimeout(connect, RECONNECT_DELAY_MS)
    }

    ws.onerror = () => {
      ws.close()
    }

    ws.onmessage = (evt) => {
      try {
        const msg = JSON.parse(evt.data as string)
        if (msg.type === 'joint') {
          setJointState({
            angles: msg.angles,
            gripper: msg.gripper,
            latency_ms: msg.latency_ms,
            ts: msg.ts,
          })
        } else if (msg.type === 'status') {
          setTracking(msg.tracking)
          if (msg.gesture_cmd) setLastGestureCmd(msg.gesture_cmd)
        }
      } catch {}
    }
  }, [setConnected, setJointState, setTracking, setLastGestureCmd])

  useEffect(() => {
    connect()
    const frameInterval = setInterval(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'frame', ts: Date.now() / 1000 }))
      }
    }, 100)

    return () => {
      clearInterval(frameInterval)
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [connect])

  const send = useCallback((msg: Record<string, unknown>) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(msg))
    }
  }, [])

  return { send }
}
