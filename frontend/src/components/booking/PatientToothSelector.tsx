import { useEffect } from "react"
import {
  OdontogramChartSurface,
  OdontogramProvider,
  clearSelection,
  destroyOdontogram,
  getSelectedTeeth,
  onStateChange,
  setToothAnatomy,
} from "react-advanced-odontogram"
import "react-advanced-odontogram/style.css"
import { PatientDental3D } from "./PatientDental3D"

type Props = {
  selected: string[]
  onChange: (teeth: string[]) => void
  onAreaChange?: (area: string) => void
  mode?: "3d" | "2d"
}

/** Patient-facing wrapper around the measured SVG anatomy. 3D remains available in code for a later iteration. */
export function PatientToothSelector({ selected, onChange, onAreaChange, mode = "2d" }: Props) {
  useEffect(() => {
    if (mode !== "2d") return
    void setToothAnatomy("measured")
    const syncSelection = () => onChange(getSelectedTeeth().map(String))
    const unsubscribe = onStateChange(syncSelection)
    syncSelection()
    return () => {
      unsubscribe()
      destroyOdontogram()
    }
  }, [mode, onChange])

  return (
    <div className="patient-odontogram rounded-xl border border-border bg-white p-4 md:p-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="text-xs font-semibold text-navy">Карта зубов</p>
          <p className="mt-1 text-xs text-muted">Анатомические SVG-модели с FDI-нумерацией</p>
        </div>
        <span className="rounded-full bg-soft-blue px-3 py-1 text-xs text-navy">Выбрано: {selected.length}</span>
      </div>

      {mode === "3d" ? <PatientDental3D selected={selected} onChange={onChange} /> : <div className="overflow-x-auto rounded-lg border border-border/70 bg-[#fbfcfc] p-2">
        <div className="min-w-[620px]">
          <OdontogramProvider
            language="ru"
            numberingSystem="FDI"
            darkMode={false}
            readOnly={false}
            toothInfo={false}
            showStatusCard={false}
            showOrthoCard={false}
            selectionColor="#18364B"
            selectionBorderStyle="solid"
          >
            <OdontogramChartSurface />
          </OdontogramProvider>
        </div>
      </div>}

      <div className="mt-4 flex flex-wrap items-center gap-2">
        <button type="button" onClick={() => { clearSelection(); onChange([]) }} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Сбросить</button>
        <button type="button" onClick={() => onAreaChange?.("upper")} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Верхняя область</button>
        <button type="button" onClick={() => onAreaChange?.("lower")} className="rounded-md border border-border px-3 py-2 text-xs text-muted hover:text-navy">Нижняя область</button>
      </div>
      {selected.length > 0 && (
        <div className="mt-4 rounded-lg bg-[#f7f8fa] p-4">
          <p className="text-xs font-semibold text-navy">Выбранные зубы</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {selected.map((tooth) => (
              <span key={tooth} className="rounded-full border border-navy/20 bg-white px-3 py-1.5 text-xs text-navy">Зуб {tooth} · для обсуждения с врачом</span>
            ))}
          </div>
        </div>
      )}
      <p className="mt-3 text-xs leading-relaxed text-muted">Можно выбрать несколько зубов. Если вы не знаете номер, выберите область — врач уточнит её на приёме. Выбор не является диагнозом.</p>
    </div>
  )
}
