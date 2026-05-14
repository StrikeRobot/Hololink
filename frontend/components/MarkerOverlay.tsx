'use client'

import { useEffect, useRef } from 'react'
import { useStore } from '@/lib/store'

const COLORS = {
  good: '#06b6d4',
  poor: '#f59e0b',
  lost: '#ef4444',
}

export default function MarkerOverlay() {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const { tracking } = useStore()

  // Synthetic animated markers for the demo
  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    let rafId: number
    let t = 0

    function draw() {
      if (!canvas || !ctx) return
      canvas.width = canvas.offsetWidth
      canvas.height = canvas.offsetHeight

      ctx.clearRect(0, 0, canvas.width, canvas.height)
      const color = COLORS[tracking]

      if (tracking === 'lost') {
        rafId = requestAnimationFrame(() => { t += 0.016; draw() })
        return
      }

      // Draw 2–3 synthetic ArUco marker outlines
      const markers = [
        { cx: canvas.width * 0.25 + 30 * Math.sin(t * 0.4), cy: canvas.height * 0.35 + 20 * Math.cos(t * 0.3), size: 48 },
        { cx: canvas.width * 0.65 + 20 * Math.cos(t * 0.5), cy: canvas.height * 0.55 + 15 * Math.sin(t * 0.4), size: 44 },
      ]

      markers.forEach((m, idx) => {
        const half = m.size / 2
        ctx.save()
        ctx.strokeStyle = color
        ctx.lineWidth = 2
        ctx.shadowColor = color
        ctx.shadowBlur = 8
        ctx.strokeRect(m.cx - half, m.cy - half, m.size, m.size)

        // Corner brackets
        const bLen = 10
        ;[[[-1,-1],[1,-1]],[[-1,1],[1,1]]].forEach(([sign1, sign2]) => {
          const [sx, sy] = sign1
          ctx.beginPath()
          ctx.moveTo(m.cx + sx * half, m.cy + sy * half)
          ctx.lineTo(m.cx + sx * half + sign2[0] * bLen, m.cy + sy * half)
          ctx.moveTo(m.cx + sx * half, m.cy + sy * half)
          ctx.lineTo(m.cx + sx * half, m.cy + sy * half + sign2[1] * bLen)
          ctx.stroke()
        })

        ctx.fillStyle = color
        ctx.font = '10px monospace'
        ctx.fillText(`ID:${idx}`, m.cx - half, m.cy - half - 4)
        ctx.restore()
      })

      // Crosshair at center
      ctx.save()
      ctx.strokeStyle = `${color}66`
      ctx.lineWidth = 1
      const cx = canvas.width / 2, cy = canvas.height / 2
      ctx.beginPath()
      ctx.moveTo(cx - 20, cy); ctx.lineTo(cx + 20, cy)
      ctx.moveTo(cx, cy - 20); ctx.lineTo(cx, cy + 20)
      ctx.stroke()
      ctx.restore()

      t += 0.016
      rafId = requestAnimationFrame(draw)
    }

    draw()
    return () => cancelAnimationFrame(rafId)
  }, [tracking])

  return (
    <canvas
      ref={canvasRef}
      className="absolute inset-0 w-full h-full pointer-events-none"
    />
  )
}
