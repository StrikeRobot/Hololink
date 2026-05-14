import * as THREE from 'three'

export function createGridHelper(size = 2, divisions = 20): THREE.GridHelper {
  const grid = new THREE.GridHelper(size, divisions, 0x0e7490, 0x1e293b)
  grid.position.y = -0.01
  return grid
}

export function createAmbientLight(intensity = 0.4): THREE.AmbientLight {
  return new THREE.AmbientLight(0xffffff, intensity)
}

export function createDirectionalLight(): THREE.DirectionalLight {
  const light = new THREE.DirectionalLight(0x06b6d4, 1.2)
  light.position.set(2, 4, 3)
  light.castShadow = true
  return light
}

export function createPointLight(color = 0x06b6d4, intensity = 0.8): THREE.PointLight {
  const light = new THREE.PointLight(color, intensity, 5)
  light.position.set(0, 2, 1)
  return light
}

export const ARM_MATERIAL = new THREE.MeshStandardMaterial({
  color: 0x06b6d4,
  metalness: 0.7,
  roughness: 0.2,
  emissive: 0x0e4f5c,
  emissiveIntensity: 0.2,
})

export const JOINT_MATERIAL = new THREE.MeshStandardMaterial({
  color: 0x22d3ee,
  metalness: 0.9,
  roughness: 0.1,
  emissive: 0x06b6d4,
  emissiveIntensity: 0.4,
})

export const GHOST_MATERIAL = new THREE.MeshStandardMaterial({
  color: 0x06b6d4,
  transparent: true,
  opacity: 0.15,
  metalness: 0.3,
  roughness: 0.5,
})
