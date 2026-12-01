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

function ToothCrown({ kind, shade }: { kind: ToothKind; shade: string }) {
  const dimensions = kind === "molar" ? [1.2, 0.72, 1.08] : kind === "premolar" ? [0.9, 0.66, 0.88] : kind === "canine" ? [0.62, 0.7, 0.9] : [0.58, 0.68, 0.82]
  const cuspCount = kind === "molar" ? 4 : kind === "premolar" ? 2 : 0

  return (
    <group>
      <RoundedBox args={[1, 1, 1]} radius={0.28} smoothness={5} scale={dimensions as [number, number, number]} castShadow receiveShadow>
        <meshStandardMaterial color={shade} roughness={0.3} metalness={0.02} />
      </RoundedBox>
      {cuspCount > 0 && Array.from({ length: cuspCount }).map((_, cuspIndex) => {
        const x = cuspIndex % 2 === 0 ? -0.26 : 0.26
        const z = cuspIndex < 2 ? -0.22 : 0.22
        return <mesh key={cuspIndex} position={[x, 0.39, z]} scale={kind === "molar" ? [0.32, 0.12, 0.28] : [0.23, 0.1, 0.2]} castShadow>
          <sphereGeometry args={[1, 18, 12]} />
          <meshStandardMaterial color={shade} roughness={0.3} metalness={0.02} />
        </mesh>
      })}
      {kind === "canine" && <mesh position={[0, 0.43, 0]} rotation={[0, 0, Math.PI]} scale={[0.18, 0.28, 0.16]}>
        <coneGeometry args={[1, 1, 16]} />
        <meshStandardMaterial color={shade} roughness={0.3} metalness={0.02} />
      </mesh>}
    </group>
  )
}

function Tooth3D({ tooth, index, upperJaw, active, onToggle }: { tooth: string; index: number; upperJaw: boolean; active: boolean; onToggle: () => void }) {
  const [hovered, setHovered] = useState(false)
  const kind = kindFor(index)
  const t = -Math.PI / 2 + (index / 15) * Math.PI
  const x = Math.sin(t) * 6.2
  const z = Math.cos(t) * 2.35
  const shade = active ? "#18364B" : hovered ? "#d6ebed" : "#f7f4ee"

  return (
    <group position={[x, upperJaw ? 1.05 : -1.05, z]} rotation={[0, -t * 0.18, upperJaw ? 0 : Math.PI]} onClick={(event) => { event.stopPropagation(); onToggle() }} onPointerOver={(event) => { event.stopPropagation(); setHovered(true) }} onPointerOut={() => setHovered(false)}>
      <ToothCrown kind={kind} shade={shade} />
      <Html position={[0, upperJaw ? -0.95 : 0.95, 0]} center distanceFactor={11} style={{ pointerEvents: "none" }}><span className={`rounded-full px-1.5 py-0.5 text-[10px] font-semibold ${active ? "bg-navy text-white" : "bg-white/95 text-navy"}`}>{tooth}</span></Html>
    </group>
  )
}

export function PatientDental3D({ selected, onChange }: Props) {
  const selectedSet = useMemo(() => new Set(selected), [selected])
  const toggle = (tooth: string) => onChange(selectedSet.has(tooth) ? selected.filter((item) => item !== tooth) : [...selected, tooth])
  return <div className="relative h-[430px] w-full overflow-hidden rounded-lg bg-[#202426]" role="img" aria-label="Трёхмерная модель зубных дуг без дёсен">
    <div className="pointer-events-none absolute inset-x-0 top-4 z-10 text-center text-white"><p className="text-sm font-semibold tracking-wide">3D Dental Arch</p><p className="mt-1 text-xs text-white/60">Отдельные коронки · FDI-нумерация</p></div>
    <Canvas shadows camera={{ position: [0, 13.5, 0], fov: 35 }}>
      <color attach="background" args={["#202426"]} />
      <ambientLight intensity={1.8} />
      <directionalLight position={[4, 8, 8]} intensity={3.2} castShadow shadow-mapSize={[1024, 1024]} />
      <directionalLight position={[-5, 3, 2]} intensity={1.1} />
      {upper.map((tooth, index) => <Tooth3D key={tooth} tooth={tooth} index={index} upperJaw active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}
      {lower.map((tooth, index) => <Tooth3D key={tooth} tooth={tooth} index={index} upperJaw={false} active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}
      <OrbitControls enablePan={false} minDistance={10} maxDistance={19} minPolarAngle={Math.PI * 0.43} maxPolarAngle={Math.PI * 0.57} target={[0, 0, 0]} />
    </Canvas>
    <div className="pointer-events-none absolute inset-x-0 bottom-3 text-center text-[11px] text-white/55">Нажмите на зуб · перетащите для осмотра · колёсико для масштаба</div>
  </div>
}
