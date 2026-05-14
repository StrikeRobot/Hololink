'use client'

import { Canvas } from '@react-three/fiber'
import { OrbitControls, Grid, Environment } from '@react-three/drei'
import { Suspense } from 'react'
import RobotArm from './RobotArm'

function SceneLights() {
  return (
    <>
      <ambientLight intensity={0.4} />
      <directionalLight position={[2, 4, 3]} intensity={1.2} color="#06b6d4" castShadow />
      <pointLight position={[0, 2, 1]} intensity={0.8} color="#06b6d4" />
    </>
  )
}

function Floor() {
  return (
    <Grid
      args={[4, 4]}
      cellSize={0.1}
      cellThickness={0.5}
      cellColor="#0e4f5c"
      sectionSize={0.5}
      sectionThickness={1}
      sectionColor="#06b6d4"
      fadeDistance={3}
      fadeStrength={1}
      position={[0, -0.01, 0]}
    />
  )
}

export default function ARScene() {
  return (
    <div className="w-full h-full">
      <Canvas
        camera={{ position: [0.8, 0.8, 1.2], fov: 50 }}
        gl={{ alpha: true, antialias: true }}
        style={{ background: 'transparent' }}
        shadows
      >
        <SceneLights />
        <Floor />
        <Suspense fallback={null}>
          <RobotArm />
        </Suspense>
        <OrbitControls
          enablePan={false}
          minDistance={0.5}
          maxDistance={3}
          minPolarAngle={0}
          maxPolarAngle={Math.PI / 2}
        />
      </Canvas>
    </div>
  )
}
