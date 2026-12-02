import { PatientDental3D } from "./PatientDental3D"

type Props = {
  selected: string[]
  onChange: (teeth: string[]) => void
  onAreaChange?: (area: string) => void
  mode?: "3d" | "2d"
}

const upper = ["18", "17", "16", "15", "14", "13", "12", "11", "21", "22", "23", "24", "25", "26", "27", "28"]
const lower = ["48", "47", "46", "45", "44", "43", "42", "41", "31", "32", "33", "34", "35", "36", "37", "38"]

function toothKind(tooth: string) {
  const number = Number(tooth[1])
  if (number >= 6) return "molar"
  if (number >= 4) return "premolar"
  if (number === 3) return "canine"
  return "incisor"
}

function ToothGlyph({ tooth, active, onToggle }: { tooth: string; active: boolean; onToggle: () => void }) {
  const kind = toothKind(tooth)
  const paths = {
    incisor: "M18 5 C10 5 7 10 8 18 L10 39 C11 45 25 45 26 39 L28 18 C29 10 26 5 18 5Z",
    canine: "M18 4 C11 7 8 13 10 22 L12 40 C13 45 23 45 24 40 L26 22 C28 13 25 7 18 4Z",
    premolar: "M16 5 C9 6 7 12 9 20 L10 38 C12 45 24 45 26 38 L27 20 C29 12 25 6 18 5Z",
    molar: "M13 6 C6 8 5 14 7 21 L8 36 C10 44 26 44 28 36 L29 21 C31 14 27 8 21 6Z",
  }
  return <button type="button" aria-label={`Зуб ${tooth}`} aria-pressed={active} onClick={onToggle} className={`flex min-w-0 flex-1 flex-col items-center rounded-lg border p-1.5 transition ${active ? "border-navy bg-soft-blue shadow-sm" : "border-border bg-white hover:border-navy/40"}`}>
    <span className="mb-1 text-[10px] font-semibold text-muted">{tooth}</span>
    <svg viewBox="0 0 36 50" className={`h-12 w-9 ${active ? "text-navy" : "text-[#9baeb3]"}`} aria-hidden="true"><path d={paths[kind as keyof typeof paths]} fill="currentColor" stroke="currentColor" strokeWidth="1.5" /></svg>
  </button>
}

function Patient2DChart({ selected, onChange }: { selected: string[]; onChange: (teeth: string[]) => void }) {
  const selectedSet = new Set(selected)
  const toggle = (tooth: string) => onChange(selectedSet.has(tooth) ? selected.filter((item) => item !== tooth) : [...selected, tooth])
  return <div className="rounded-lg border border-border/70 bg-[#fbfcfc] p-4" aria-label="Двухмерная карта 32 постоянных зубов">
    <div className="mb-4 flex items-center justify-between"><p className="text-xs font-semibold text-navy">2D-карта зубов</p><span className="text-xs text-muted">Только постоянные зубы · выбор по клику</span></div>
    <div className="space-y-5 overflow-x-auto pb-1">
      <div className="min-w-[680px]"><p className="mb-2 text-[11px] font-medium text-muted">Верхняя челюсть</p><div className="flex gap-1.5">{upper.map((tooth) => <ToothGlyph key={tooth} tooth={tooth} active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}</div></div>
      <div className="min-w-[680px]"><p className="mb-2 text-[11px] font-medium text-muted">Нижняя челюсть</p><div className="flex gap-1.5">{lower.map((tooth) => <ToothGlyph key={tooth} tooth={tooth} active={selectedSet.has(tooth)} onToggle={() => toggle(tooth)} />)}</div></div>
    </div>
  </div>
}

export function PatientToothSelector({ selected, onChange, onAreaChange, mode = "2d" }: Props) {
  return <div className="patient-odontogram rounded-xl border border-border bg-white p-4 md:p-6">
    <div className="mb-4 flex flex-wrap items-center justify-between gap-2"><div><p className="text-xs font-semibold text-navy">Карта зубов</p><p className="mt-1 text-xs text-muted">Выбор области для предварительной записи, не диагноз</p></div><span className="rounded-full bg-soft-blue px-3 py-1 text-xs text-navy">Выбрано: {selected.length}</span></div>
    {mode === "3d" ? <PatientDental3D selected={selected} onChange={onChange} /> : <Patient2DChart selected={selected} onChange={onChange} />}
    <div className="mt-4 flex flex-wrap items-center gap-2"><button type="button" onClick={() => onChange([])} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Сбросить</button><button type="button" onClick={() => onAreaChange?.("upper")} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Верхняя область</button><button type="button" onClick={() => onAreaChange?.("lower")} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Нижняя область</button></div>
    {selected.length > 0 && <div className="mt-4 rounded-lg bg-[#f7f8fa] p-4"><p className="text-xs font-semibold text-navy">Выбранные зубы</p><div className="mt-2 flex flex-wrap gap-2">{selected.map((tooth) => <span key={tooth} className="rounded-full border border-navy/20 bg-white px-3 py-1.5 text-xs text-navy">Зуб {tooth}</span>)}</div></div>}
    <p className="mt-3 text-xs leading-relaxed text-muted">Можно выбрать несколько зубов обычным кликом или тапом. Если номер неизвестен, выберите область — врач уточнит её на приёме.</p>
  </div>
}
