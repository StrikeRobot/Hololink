'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'

const COMMANDS = [
  { name: 'home',    label: 'Home',    icon: '⌂', desc: 'Return to zero pose' },
  { name: 'extend',  label: 'Extend',  icon: '↑', desc: 'Full reach forward' },
  { name: 'retract', label: 'Retract', icon: '↓', desc: 'Compact position' },
  { name: 'tuck',    label: 'Tuck',    icon: '⇤', desc: 'Side-safe tuck' },
  { name: 'grip',    label: 'Grip',    icon: '✊', desc: 'Close gripper' },
  { name: 'release', label: 'Release', icon: '✋', desc: 'Open gripper' },
  { name: 'wave',    label: 'Wave',    icon: '👋', desc: 'Wave sequence' },
]

interface Props {
  onCommand: (name: string) => void
}

export default function CommandPalette({ onCommand }: Props) {
  const [last, setLast] = useState<string | null>(null)

  function handleCmd(name: string) {
    setLast(name)
    onCommand(name)
    setTimeout(() => setLast(null), 600)
  }

  return (
    <div className="panel p-3">
      <p className="text-xs text-slate-500 mb-2 uppercase tracking-widest">Commands</p>
      <div className="grid grid-cols-2 gap-1.5">
        {COMMANDS.map((cmd) => (
          <motion.button
            key={cmd.name}
            onClick={() => handleCmd(cmd.name)}
            whileTap={{ scale: 0.92 }}
            title={cmd.desc}
            className={`flex items-center gap-1.5 px-2 py-1.5 rounded text-xs font-mono border transition-colors
              ${last === cmd.name
                ? 'border-cyan-400 bg-cyan-950 text-cyan-300'
                : 'border-slate-700 hover:border-cyan-700 hover:bg-slate-800 text-slate-300'
              }`}
          >
            <span className="text-base leading-none">{cmd.icon}</span>
            <span>{cmd.label}</span>
          </motion.button>
        ))}
      </div>
    </div>
  )
}
