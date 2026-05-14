'use client'

import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import { useStore } from '@/lib/store'

const LINK_LENGTHS = [0.1625, 0.4250, 0.3922, 0.1333, 0.0997, 0.0996]
const LINK_RADIUS = 0.025
const JOINT_RADIUS = 0.038

interface LinkProps {
  length: number
  angle: number
  axis: THREE.Vector3
  children?: React.ReactNode
}

function Joint() {
  return (
    <mesh>
      <sphereGeometry args={[JOINT_RADIUS, 12, 12]} />
      <meshStandardMaterial color="#22d3ee" metalness={0.9} roughness={0.1} emissive="#06b6d4" emissiveIntensity={0.5} />
    </mesh>
  )
}

function Link({ length }: { length: number }) {
  return (
    <mesh position={[0, length / 2, 0]}>
      <cylinderGeometry args={[LINK_RADIUS * 0.8, LINK_RADIUS, length, 8]} />
      <meshStandardMaterial color="#06b6d4" metalness={0.7} roughness={0.2} emissive="#0e4f5c" emissiveIntensity={0.2} />
    </mesh>
  )
}

export default function RobotArm() {
  const { jointState } = useStore()
  const { angles } = jointState

  // Build arm as nested groups — each group rotates by its joint angle
  // Joint order: base rotation (Y), shoulder (Z), elbow (Z), wrist1 (Z), wrist2 (Y), wrist3 (Z)
  const rotAxes = [
    new THREE.Euler(0, angles[0], 0),
    new THREE.Euler(0, 0, angles[1]),
    new THREE.Euler(0, 0, angles[2]),
    new THREE.Euler(0, 0, angles[3]),
    new THREE.Euler(0, angles[4], 0),
    new THREE.Euler(0, 0, angles[5]),
  ]

  return (
    <group position={[0, 0, 0]}>
      {/* Base platform */}
      <mesh position={[0, -0.02, 0]}>
        <cylinderGeometry args={[0.08, 0.10, 0.04, 16]} />
        <meshStandardMaterial color="#0f172a" metalness={0.8} roughness={0.3} />
      </mesh>

      <group rotation={rotAxes[0]}>
        <Joint />
        <Link length={LINK_LENGTHS[0]} />
        <group position={[0, LINK_LENGTHS[0], 0]} rotation={rotAxes[1]}>
          <Joint />
          <Link length={LINK_LENGTHS[1]} />
          <group position={[0, LINK_LENGTHS[1], 0]} rotation={rotAxes[2]}>
            <Joint />
            <Link length={LINK_LENGTHS[2]} />
            <group position={[0, LINK_LENGTHS[2], 0]} rotation={rotAxes[3]}>
              <Joint />
              <Link length={LINK_LENGTHS[3]} />
              <group position={[0, LINK_LENGTHS[3], 0]} rotation={rotAxes[4]}>
                <Joint />
                <Link length={LINK_LENGTHS[4]} />
                <group position={[0, LINK_LENGTHS[4], 0]} rotation={rotAxes[5]}>
                  <Joint />
                  {/* End-effector gripper */}
                  <Gripper gripper={jointState.gripper} />
                </group>
              </group>
            </group>
          </group>
        </group>
      </group>
    </group>
  )
}

function Gripper({ gripper }: { gripper: number }) {
  const open = gripper < 0.5
  const spread = open ? 0.04 : 0.01
  return (
    <group position={[0, 0.04, 0]}>
      <mesh position={[-spread, 0.02, 0]}>
        <boxGeometry args={[0.01, 0.05, 0.01]} />
        <meshStandardMaterial color="#22d3ee" metalness={0.8} roughness={0.2} />
      </mesh>
      <mesh position={[spread, 0.02, 0]}>
        <boxGeometry args={[0.01, 0.05, 0.01]} />
        <meshStandardMaterial color="#22d3ee" metalness={0.8} roughness={0.2} />
      </mesh>
    </group>
  )
}
