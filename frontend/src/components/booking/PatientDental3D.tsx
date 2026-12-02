import { Canvas } from "@react-three/fiber"
import { Html, OrbitControls } from "@react-three/drei"
import { Shape } from "three"
import { useMemo, useState } from "react"

type Props = { selected: string[]; onChange: (teeth: string[]) => void }
type ToothKind = "molar" | "premolar" | "canine" | "incisor"

const upper = ["18", "17", "16", "15", "14", "13", "12", "11", "21", "22", "23", "24", "25", "26", "27", "28"]
const lower = ["48", "47", "46", "45", "44", "43", "42", "41", "31", "32", "33", "34", "35", "36", "37", "38"]

function kindFor(index: number): ToothKind {
  if (index <= 2 || index >= 13) return "molar"
  if (index === 3 || index === 4 || index === 11 || index === 12) return "premolar"
  if (index === 5 || index === 10) return "canine"
  return "incisor"
}

function crownShape(kind: ToothKind) {
  const shape = new Shape()
  const profiles: Record<ToothKind, [number, number][]> = {
    incisor: [[-0.34, -0.42], [-0.43, -0.2], [-0.4, 0.24], [-0.28, 0.42], [0.28, 0.42], [0.4, 0.24], [0.43, -0.2], [0.34, -0.42], [0, -0.48]],
    canine: [[-0.3, -0.4], [-0.42, -0.08], [-0.3, 0.28], [0, 0.52], [0.3, 0.28], [0.42, -0.08], [0.3, -0.4], [0, -0.47]],
    premolar: [[-0.4, -0.34], [-0.48, 0.04], [-0.3, 0.39], [0, 0.48], [0.3, 0.39], [0.48, 0.04], [0.4, -0.34], [0, -0.46]],
    molar: [[-0.46, -0.36], [-0.55, -0.08], [-0.48, 0.3], [-0.2, 0.48], [0.18, 0.45], [0.5, 0.28], [0.55, -0.08], [0.45, -0.38], [0, -0.5]],
  }
  const points = profiles[kind]
  const first = points[0]
  if (!first) return shape
  shape.moveTo(first[0], first[1])
  points.slice(1).forEach(([x, y]) => shape.lineTo(x, y))
  shape.closePath()
  return shape
}

function Crown({ kind, active, hovered }: { kind: ToothKind; active: boolean; hovered: boolean }) {
  const shape = useMemo(() => crownShape(kind), [kind])
  const scale = kind === "molar" ? [1.06, 0.88, 1.02] : kind === "premolar" ? [0.9, 0.82, 0.96] : kind === "canine" ? [0.82, 0.9, 1.04] : [0.82, 0.86, 1]
  const shade = hovered ? "#d9eef0" : "#f4f0e8"
  return (
    <group rotation={[Math.PI / 2, 0, 0]}>
      {active && <mesh scale={[1.12, 1.12, 1.12]} position={[0, 0, -0.03]}>
        <extrudeGeometry args={[shape, { depth: 0.3, bevelEnabled: true, bevelSegments: 2, bevelSize: 0.07, bevelThickness: 0.06, curveSegments: 8 }]} />
        <meshStandardMaterial color="#86cbd0" roughness={0.34} />
      </mesh>}
      <mesh scale={scale as [number, number, number]} castShadow receiveShadow>
        <extrudeGeometry args={[shape, { depth: 0.28, bevelEnabled: true, bevelSegments: 3, bevelSize: 0.07, bevelThickness: 0.06, curveSegments: 8 }]} />
        <meshStandardMaterial color={shade} roughness={0.27} metalness={0.01} />
      </mesh>
    </group>
  )
}

function Tooth3D({ tooth, index, upperJaw, active, onToggle }: { tooth: string; index: number; upperJaw: boolean; active: boolean; onToggle: () => void }) {
  const [hovered, setHovered] = useState(false)
  const t = -Math.PI / 2 + (index / 15) * Math.PI
  const x = Math.sin(t) * 5.8
  const z = upperJaw ? 1.72 + Math.cos(t) * 1.42 : -1.72 - Math.cos(t) * 1.42
  const kind = kindFor(index)

  return (
    <group position={[x, 0, z]} rotation={[0, -t * 0.18 + (upperJaw ? 0 : Math.PI), 0]} onClick={(event) => { event.stopPropagation(); onToggle() }} onPointerOver={(event) => { event.stopPropagation(); setHovered(true) }} onPointerOut={() => setHovered(false)}>
      <Crown kind={kind} active={active} hovered={hovered} />
      {(active || hovered) && <Html position={[0, 0.55, 0]} center distanceFactor={12} style={{ pointerEvents: "none" }}><span className="rounded-full bg-white px-2 py-1 text-[10px] font-semibold text-navy shadow-sm">{tooth}</span></Html>}
    </group>
  )
}

export function PatientDental3D({ selected, onChange }: Props) {
  const selectedSet = useMemo(() => new Set(selected), [selected])
  const toggle = (tooth: string) => onChange(selectedSet.has(tooth) ? selected.filter((item) => item !== tooth) : [...selected, tooth])

  return <div className="relative h-[560px] w-full overflow-hidden rounded-lg bg-[#242729]" role="img" aria-label="Трёхмерная модель верхней и нижней зубных дуг без дёсен">
    <div className="pointer-events-none absolute inset-x-0 top-5 z-10 text-center text-white"><p className="text-sm font-semibold tracking-wide">3D Dental Arch</p><p className="mt-1 text-xs text-white/60">Верхняя и нижняя дуга · без дёсен · FDI</p></div>
    <Canvas orthographic shadows camera={{ position: [0, 14, 0], zoom: 48, near: 0.1, far: 100 }}>
      <color attach="background" args={["#242729"]} />
      <ambientLight intensity={1.75} />
      <directionalLight position={[4, 10, 5]} intensity={2.9} castShadow shadow-mapSize={[1024, 1024]} />
      <directionalLight position={[-5, 6, -4]} intensity={1.15} />
      <group name="upper-arch">{upper.map((tooth, index) => <Tooth3D key={tooth} tooth={tooth} index={index} upperJaw active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}</group>
      <group name="lower-arch">{lower.map((tooth, index) => <Tooth3D key={tooth} tooth={tooth} index={index} upperJaw={false} active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}</group>
      <OrbitControls enablePan={false} minZoom={42} maxZoom={58} minPolarAngle={Math.PI * 0.47} maxPolarAngle={Math.PI * 0.53} target={[0, 0, 0]} />
    </Canvas>
    <div className="pointer-events-none absolute inset-x-0 bottom-4 text-center text-[11px] text-white/55">Нажмите на зуб, чтобы выбрать несколько · перетяните для осмотра</div>
  </div>
}
