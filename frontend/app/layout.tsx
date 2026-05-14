import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Hololink — AR Robot Control',
  description: 'AR-gesture control surface for a 6-DOF robotic arm',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-slate-950 text-slate-100 antialiased">
        {children}
      </body>
    </html>
  )
}
