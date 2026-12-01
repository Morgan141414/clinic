import { Canvas } from "@react-three/fiber"
import { Html, OrbitControls, RoundedBox } from "@react-three/drei"
import { useMemo, useState } from "react"

type Props = { selected: string[]; onChange: (teeth: string[]) => void }

const upper = ["18", "17", "16", "15", "14", "13", "12", "11", "21", "22", "23", "24", "25", "26", "27", "28"]
const lower = ["48", "47", "46", "45", "44", "43", "42", "41", "31", "32", "33", "34", "35", "36", "37", "38"]

type ToothKind = "molar" | "premolar" | "canine" | "incisor"

function kindFor(index: number): ToothKind {
  if (index <= 2 || index >= 13) return "molar"
  if (index === 3 || index === 4 || index === 11 || index === 12) return "premolar"
  if (index === 5 || index === 10) return "canine"
  return "incisor"
}

function Tooth3D({ tooth, index, upperJaw, active, onToggle }: { tooth: string; index: number; upperJaw: boolean; active: boolean; onToggle: () => void }) {
  const [hovered, setHovered] = useState(false)
  const kind = kindFor(index)
  const t = -Math.PI / 2 + (index / 15) * Math.PI
  const radiusX = 6.4
  const radiusZ = 2.4
  const x = Math.sin(t) * radiusX
  const z = Math.cos(t) * radiusZ
  const crownScale = kind === "molar" ? [0.72, 0.88, 0.62] : kind === "premolar" ? [0.52, 0.82, 0.48] : kind === "canine" ? [0.38, 0.95, 0.38] : [0.34, 0.78, 0.3]
  const rootCount = kind === "molar" ? 3 : kind === "premolar" ? 2 : 1
  const shade = active ? "#18364B" : hovered ? "#c6dfe3" : "#f4f0e9"
  const rootY = upperJaw ? 1.0 : -1.0

  return (
    <group position={[x, upperJaw ? 0.8 : -0.8, z]} rotation={[0, -t * 0.22, upperJaw ? 0 : Math.PI]} onClick={(event) => { event.stopPropagation(); onToggle() }} onPointerOver={(event) => { event.stopPropagation(); setHovered(true) }} onPointerOut={() => setHovered(false)}>
      <RoundedBox args={[1, 1, 1]} radius={0.22} smoothness={4} scale={crownScale as [number, number, number]} castShadow receiveShadow>
        <meshStandardMaterial color={shade} roughness={0.34} metalness={0.02} />
      </RoundedBox>
      {Array.from({ length: rootCount }).map((_, rootIndex) => <mesh key={rootIndex} position={[(rootIndex - (rootCount - 1) / 2) * 0.23, rootY * 0.48, 0]} scale={[0.16, 0.62, 0.16]} castShadow>
        <coneGeometry args={[0.72, 1.4, 12]} />
        <meshStandardMaterial color={active ? "#244d64" : "#e7e0d6"} roughness={0.42} />
      </mesh>)}
      <Html position={[0, upperJaw ? -1.1 : 1.1, 0]} center distanceFactor={11} style={{ pointerEvents: "none" }}><span className={`rounded-full px-1.5 py-0.5 text-[10px] font-semibold ${active ? "bg-navy text-white" : "bg-white/90 text-navy"}`}>{tooth}</span></Html>
    </group>
  )
}

export function PatientDental3D({ selected, onChange }: Props) {
  const selectedSet = useMemo(() => new Set(selected), [selected])
  const toggle = (tooth: string) => onChange(selectedSet.has(tooth) ? selected.filter((item) => item !== tooth) : [...selected, tooth])
  return <div className="h-[430px] w-full overflow-hidden rounded-lg bg-[#f4f7f7]" role="img" aria-label="Трёхмерная модель зубных дуг без дёсен">
    <Canvas shadows camera={{ position: [0, 7.4, 14], fov: 34 }}>
      <color attach="background" args={["#f4f7f7"]} />
      <ambientLight intensity={1.8} />
      <directionalLight position={[4, 8, 8]} intensity={3.2} castShadow shadow-mapSize={[1024, 1024]} />
      <directionalLight position={[-5, 3, 2]} intensity={1.1} />
      {upper.map((tooth, index) => <Tooth3D key={tooth} tooth={tooth} index={index} upperJaw active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}
      {lower.map((tooth, index) => <Tooth3D key={tooth} tooth={tooth} index={index} upperJaw={false} active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}
      <OrbitControls enablePan={false} minDistance={9} maxDistance={20} minPolarAngle={Math.PI * 0.24} maxPolarAngle={Math.PI * 0.62} />
    </Canvas>
    <div className="pointer-events-none -mt-12 px-4 text-[11px] text-muted">Перетащите для вращения · колёсико для масштаба</div>
  </div>
}
