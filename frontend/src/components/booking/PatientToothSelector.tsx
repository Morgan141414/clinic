import { useMemo } from "react"

type Props = {
  selected: string[]
  onChange: (teeth: string[]) => void
  onAreaChange?: (area: string) => void
}

const upper = ["18", "17", "16", "15", "14", "13", "12", "11", "21", "22", "23", "24", "25", "26", "27", "28"]
const lower = ["48", "47", "46", "45", "44", "43", "42", "41", "31", "32", "33", "34", "35", "36", "37", "38"]

function toothPath(x: number, y: number, index: number, upperJaw: boolean) {
  const width = index === 0 || index === 15 ? 22 : index < 3 || index > 12 ? 26 : 24
  const height = index % 4 === 0 ? 35 : 31
  const root = upperJaw ? `M${x + width * 0.32} ${y + height} l${width * 0.14} 15 l${width * 0.14} -15` : `M${x + width * 0.32} ${y} l${width * 0.14} -15 l${width * 0.14} 15`
  return `${root} M${x + 3} ${y + (upperJaw ? 4 : -4)} Q${x + width / 2} ${y - (upperJaw ? 4 : -4)} ${x + width - 3} ${y + (upperJaw ? 4 : -4)} Q${x + width} ${y + height / 2} ${x + width - 4} ${y + height - (upperJaw ? 3 : -3)} Q${x + width / 2} ${y + height + (upperJaw ? 2 : -2)} ${x + 4} ${y + height - (upperJaw ? 3 : -3)} Q${x} ${y + height / 2} ${x + 3} ${y + (upperJaw ? 4 : -4)} Z`
}

export function PatientToothSelector({ selected, onChange, onAreaChange }: Props) {
  const selectedSet = useMemo(() => new Set(selected), [selected])
  const toggle = (tooth: string) => {
    const next = selectedSet.has(tooth) ? selected.filter((value) => value !== tooth) : [...selected, tooth]
    onChange(next)
  }

  const renderJaw = (teeth: string[], upperJaw: boolean) => teeth.map((tooth, index) => {
    const x = 18 + index * 30 + (index > 7 ? 10 : 0)
    const y = upperJaw ? 34 : 128
    const active = selectedSet.has(tooth)
    return (
      <g key={tooth} role="button" tabIndex={0} aria-label={`Зуб ${tooth}`} onClick={() => toggle(tooth)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") toggle(tooth) }} className="cursor-pointer outline-none">
        <path d={toothPath(x, y, index, upperJaw)} fill={active ? "#18364B" : "#F7F8FA"} stroke={active ? "#18364B" : "#9AAAB0"} strokeWidth="1.5" />
        <text x={x + 12} y={upperJaw ? 24 : 180} textAnchor="middle" fontSize="9" fill={active ? "#18364B" : "#75838A"}>{tooth}</text>
      </g>
    )
  })

  return (
    <div className="rounded-xl border border-border bg-white p-4 md:p-6">
      <div className="mb-4 flex items-center justify-between text-xs text-muted">
        <span>Верхняя челюсть</span><span>Нижняя челюсть</span>
      </div>
      <svg viewBox="0 0 540 210" className="mx-auto w-full max-w-[620px]" role="img" aria-label="Интерактивная схема зубов FDI">
        <path d="M16 61 Q270 6 524 61" fill="none" stroke="#DCE9EC" strokeWidth="2" />
        <path d="M16 150 Q270 205 524 150" fill="none" stroke="#DCE9EC" strokeWidth="2" />
        {renderJaw(upper, true)}
        {renderJaw(lower, false)}
      </svg>
      <div className="mt-4 flex flex-wrap items-center gap-2">
        <button type="button" onClick={() => onChange([])} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Сбросить</button>
        <button type="button" onClick={() => onAreaChange?.("upper") } className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Верхняя область</button>
        <button type="button" onClick={() => onAreaChange?.("lower") } className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Нижняя область</button>
        <span className="ml-auto text-xs text-muted">Выбрано: {selected.length}</span>
      </div>
      <p className="mt-3 text-xs leading-relaxed text-muted">Можно выбрать несколько зубов. Если вы не знаете номер, выберите область — врач уточнит её на приёме.</p>
    </div>
  )
}
