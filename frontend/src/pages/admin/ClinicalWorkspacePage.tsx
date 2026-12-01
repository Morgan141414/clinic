import { useEffect, useMemo, useState } from "react"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { ArrowLeft, Check, ClipboardList, FileText, History, Save, UserRound, type LucideIcon } from "lucide-react"
import { Link, useParams } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { createMedicalRecord, fetchMedicalRecords, fetchPatient } from "@/services/api"
import { OdontogramShell, getSelectedTeeth, onStateChange, setToothAnatomy } from "react-advanced-odontogram"
import "react-advanced-odontogram/style.css"

const DEMO_PATIENT_ID = "11111111-1111-4111-8111-111111111111"
const conditions = [
  ["healthy", "Здоров"], ["caries", "Кариес"], ["filling", "Реставрация"],
  ["crown", "Коронка"], ["implant", "Имплантат"], ["missing", "Отсутствует"],
  ["needs_treatment", "Требует обследования"],
] as const
const surfaces = [["buccal", "Вестибулярная"], ["oral", "Оральная"], ["mesial", "Мезиальная"], ["distal", "Дистальная"], ["occlusal", "Окклюзионная"]] as const
const workspaceTabs: Array<[string, string, LucideIcon]> = [["odontogram", "Одонтограмма", ClipboardList], ["plan", "План лечения", ClipboardList], ["history", "История", History], ["documents", "Документы и снимки", FileText]]

type Patient = { display_name?: string; birth_date?: string; phone?: string; id?: string }
type RecordItem = { version: number; changed_at: string; change_reason: string; teeth: Array<{ tooth: string; condition: string; note?: string }> }

export function ClinicalWorkspacePage() {
  const { patientId = DEMO_PATIENT_ID } = useParams()
  const queryClient = useQueryClient()
  const patientQuery = useQuery({ queryKey: ["patient", patientId], queryFn: ({ signal }) => fetchPatient(patientId, signal) })
  const recordsQuery = useQuery({ queryKey: ["medical-records", patientId], queryFn: ({ signal }) => fetchMedicalRecords(patientId, signal) })
  const [selected, setSelected] = useState<string[]>([])
  const [condition, setCondition] = useState("needs_treatment")
  const [surface, setSurface] = useState("occlusal")
  const [note, setNote] = useState("")
  const [activeTab, setActiveTab] = useState("odontogram")
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    void setToothAnatomy("measured")
    const unsubscribe = onStateChange(() => setSelected(getSelectedTeeth().map(String)))
    setSelected(getSelectedTeeth().map(String))
    return unsubscribe
  }, [])

  const patient = (patientQuery.data ?? {}) as Patient
  const records = (recordsQuery.data ?? []) as RecordItem[]
  const selectedLabel = selected.length ? selected.join(", ") : "Не выбран"
  const latestRecord = records[0]
  const saveMutation = useMutation({
    mutationFn: () => createMedicalRecord(patientId, {
      change_reason: `Обновление одонтограммы: ${selectedLabel}`,
      diagnoses: [],
      teeth: selected.map((tooth) => ({ tooth, condition, note, surfaces: [{ surface, condition }] })),
    }),
    onSuccess: () => {
      setSaved(true)
      void queryClient.invalidateQueries({ queryKey: ["medical-records", patientId] })
    },
  })

  const age = useMemo(() => {
    if (!patient.birth_date) return "Возраст не указан"
    const birth = new Date(patient.birth_date)
    return `${new Date().getFullYear() - birth.getFullYear()} лет`
  }, [patient.birth_date])

  return <div className="clinical-workspace animate-fade-in">
    <div className="mb-5 flex flex-wrap items-center justify-between gap-4">
      <div className="flex items-center gap-3"><Link to="/admin" className="rounded-md border border-border p-2 text-muted hover:text-navy"><ArrowLeft className="h-4 w-4" /></Link><div><p className="text-[10px] font-semibold tracking-[0.18em] text-muted">CLINICAL WORKSPACE</p><h1 className="mt-1 text-2xl font-medium text-navy">Медицинская карта</h1></div></div>
      <div className="flex items-center gap-2"><span className={`text-xs ${saved ? "text-emerald-700" : "text-muted"}`}>{saved ? "Изменения сохранены" : "Есть несохранённые изменения"}</span><Button size="sm" onClick={() => saveMutation.mutate()} disabled={!selected.length || saveMutation.isPending}><Save className="h-4 w-4" />{saveMutation.isPending ? "Сохраняем…" : "Сохранить"}</Button></div>
    </div>

    <Card className="mb-5"><CardContent className="flex flex-wrap items-center gap-5 p-4"><div className="flex h-12 w-12 items-center justify-center rounded-full bg-soft-blue text-navy"><UserRound className="h-6 w-6" /></div><div className="min-w-[180px]"><p className="text-base font-semibold text-navy">{patient.display_name ?? "Пациент не выбран"}</p><p className="mt-1 text-xs text-muted">{age} · {patient.phone ?? "Телефон не указан"}</p></div><div className="hidden h-8 w-px bg-border md:block" /><div><p className="text-[10px] uppercase tracking-wide text-muted">Медицинская карта</p><p className="mt-1 text-sm text-navy">{patient.id ? patient.id.slice(0, 8).toUpperCase() : "—"}</p></div><div><p className="text-[10px] uppercase tracking-wide text-muted">Последнее изменение</p><p className="mt-1 text-sm text-navy">{latestRecord ? new Date(latestRecord.changed_at).toLocaleDateString("ru-RU") : "Нет записей"}</p></div></CardContent></Card>

    <div className="mb-5 flex flex-wrap gap-2 border-b border-border pb-2">{workspaceTabs.map(([id, label, Icon]) => <button key={id} type="button" onClick={() => setActiveTab(id)} className={`flex items-center gap-2 rounded-md px-3 py-2 text-xs ${activeTab === id ? "bg-navy text-white" : "text-muted hover:bg-white hover:text-navy"}`}><Icon className="h-4 w-4" />{label}</button>)}</div>

    {activeTab === "odontogram" && <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_330px]">
      <Card className="clinical-odontogram min-w-0 overflow-hidden"><CardHeader className="flex flex-row items-center justify-between border-b border-border pb-4"><div><CardTitle className="text-base">Одонтограмма</CardTitle><p className="mt-1 text-xs text-muted">Постоянный прикус · FDI · выберите зуб для работы</p></div><span className="rounded-full bg-soft-blue px-3 py-1 text-xs text-navy">{selected.length ? `Выбрано ${selected.length}` : "Нет выбора"}</span></CardHeader><CardContent className="p-3 md:p-5"><div className="clinical-odontogram-frame"><OdontogramShell language="ru" numberingSystem="FDI" darkMode={false} toothInfo={false} showStatusCard={false} showOrthoCard={false} selectionColor="#18364B" selectionBorderStyle="solid" /></div><div className="mt-4 flex flex-wrap gap-3 text-[11px] text-muted"><span><i className="mr-1 inline-block h-2.5 w-2.5 rounded-full bg-emerald-500" />Здоров</span><span><i className="mr-1 inline-block h-2.5 w-2.5 rounded-full bg-amber-500" />Требует обследования</span><span><i className="mr-1 inline-block h-2.5 w-2.5 rounded-full bg-blue-500" />Реставрация</span><span><i className="mr-1 inline-block h-2.5 w-2.5 rounded-full border border-dashed border-navy" />Запланировано</span></div></CardContent></Card>
      <div className="space-y-5"><Card><CardHeader><CardTitle className="text-sm">Выбранный зуб</CardTitle><p className="text-xs text-muted">{selectedLabel}</p></CardHeader><CardContent className="space-y-4"><div><label className="mb-2 block text-[10px] font-semibold uppercase tracking-wide text-muted">Общее состояние</label><div className="grid grid-cols-2 gap-2">{conditions.map(([value, label]) => <button type="button" key={value} onClick={() => { setCondition(value); setSaved(false) }} className={`rounded-md border px-2 py-2 text-left text-xs ${condition === value ? "border-navy bg-soft-blue text-navy" : "border-border text-muted hover:text-navy"}`}>{label}</button>)}</div></div><div><label className="mb-2 block text-[10px] font-semibold uppercase tracking-wide text-muted">Поверхность</label><div className="space-y-1">{surfaces.map(([value, label]) => <button type="button" key={value} onClick={() => setSurface(value)} className={`flex w-full items-center justify-between rounded-md px-3 py-2 text-xs ${surface === value ? "bg-navy text-white" : "border border-border text-muted hover:text-navy"}`}>{label}{surface === value && <Check className="h-3.5 w-3.5" />}</button>)}</div></div><div><label className="mb-2 block text-[10px] font-semibold uppercase tracking-wide text-muted">Заметка врача</label><textarea value={note} onChange={(event) => { setNote(event.target.value); setSaved(false) }} placeholder="Клиническое наблюдение…" className="min-h-24 w-full resize-y rounded-md border border-border p-3 text-xs text-navy outline-none focus:border-navy" /></div><p className="text-[11px] leading-relaxed text-muted">Медицинские изменения сохраняются новой версией и не перезаписывают историю пациента.</p></CardContent></Card><Card><CardHeader><CardTitle className="text-sm">Быстрые действия</CardTitle></CardHeader><CardContent className="grid gap-2"><Button variant="outline" size="sm" onClick={() => setActiveTab("plan")}><ClipboardList className="h-4 w-4" />Добавить в план лечения</Button><Button variant="outline" size="sm" onClick={() => setActiveTab("history")}><History className="h-4 w-4" />Открыть историю зуба</Button></CardContent></Card></div>
    </div>}

    {activeTab === "plan" && <Card><CardHeader><CardTitle className="text-base">План лечения</CardTitle></CardHeader><CardContent><div className="rounded-lg border border-dashed border-border p-8 text-center text-sm text-muted">План лечения будет связан с выбранными зубами в следующем модуле. Текущий снимок одонтограммы уже сохраняется в медицинскую историю.</div></CardContent></Card>}
    {activeTab === "history" && <Card><CardHeader><CardTitle className="text-base">История изменений</CardTitle></CardHeader><CardContent><div className="space-y-3">{records.length ? records.map((record) => <div key={record.version} className="rounded-lg border border-border p-4"><div className="flex justify-between text-sm text-navy"><span>Версия {record.version}</span><span className="text-xs text-muted">{new Date(record.changed_at).toLocaleString("ru-RU")}</span></div><p className="mt-2 text-xs text-muted">{record.change_reason}</p><p className="mt-2 text-xs text-navy">Зубов изменено: {record.teeth.length}</p></div>) : <p className="py-8 text-center text-sm text-muted">История появится после первого сохранения.</p>}</div></CardContent></Card>}
    {activeTab === "documents" && <Card><CardHeader><CardTitle className="text-base">Документы и снимки</CardTitle></CardHeader><CardContent><div className="rounded-lg border border-dashed border-border p-8 text-center text-sm text-muted">Приватное хранилище снимков подключается отдельным модулем. Публичные ссылки на медицинские файлы не используются.</div></CardContent></Card>}
  </div>
}
