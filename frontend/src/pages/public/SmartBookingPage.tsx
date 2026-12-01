import { useMemo, useState } from "react"
import { ArrowLeft, ArrowRight, CheckCircle2, PhoneCall, ShieldAlert } from "lucide-react"
import { Button } from "@/components/ui/button"
import { PatientToothSelector } from "@/components/booking/PatientToothSelector"
import { createSmartBooking } from "@/services/api"

type Reason = { id: string; title: string; text: string }
const reasons: Reason[] = [
  { id: "tooth_pain", title: "Болит зуб", text: "Боль, чувствительность или дискомфорт" },
  { id: "consultation", title: "Консультация", text: "Осмотр и оценка состояния зубов" },
  { id: "implantation", title: "Имплантация", text: "Отсутствует один или несколько зубов" },
  { id: "orthodontics", title: "Ортодонтия", text: "Брекеты, элайнеры или прикус" },
  { id: "aesthetics", title: "Эстетика улыбки", text: "Отбеливание, виниры или реставрация" },
  { id: "pediatric", title: "Детская стоматология", text: "Запись ребёнка к стоматологу" },
  { id: "emergency", title: "Срочная проблема", text: "Травма, отёк или сильная боль" },
  { id: "unknown_request", title: "Пока не знаю", text: "Помогите выбрать специалиста" },
]

const symptoms = ["Ноющая боль", "Острая / резкая боль", "Пульсирующая боль", "Боль при жевании", "Реакция на холодное", "Реакция на горячее", "Отёк десны", "Неприятный привкус"]

export function SmartBookingPage() {
  const [step, setStep] = useState(0)
  const [scenario, setScenario] = useState<string>("")
  const [teeth, setTeeth] = useState<string[]>([])
  const [chartMode, setChartMode] = useState<"3d" | "2d">("3d")
  const [area, setArea] = useState("")
  const [symptomList, setSymptomList] = useState<string[]>([])
  const [answers, setAnswers] = useState<Record<string, unknown>>({})
  const [contact, setContact] = useState({ name: "", phone: "", email: "" })
  const [medicalConsent, setMedicalConsent] = useState(false)
  const [marketingConsent, setMarketingConsent] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState("")
  const [success, setSuccess] = useState<string | null>(null)

  const selectedReason = useMemo(() => reasons.find((item) => item.id === scenario), [scenario])
  const needsTeeth = ["tooth_pain", "implantation", "aesthetics"].includes(scenario)
  const needsSymptoms = scenario === "tooth_pain" || scenario === "emergency"
  const totalSteps = needsTeeth && needsSymptoms ? 5 : 4

  const next = () => {
    setError("")
    if (step === 0 && !scenario) return setError("Выберите причину обращения")
    if (step === 1 && needsSymptoms && symptomList.length === 0) return setError("Выберите хотя бы один симптом или вернитесь назад")
    if (step === totalSteps - 2 && (!contact.name.trim() || !contact.phone.trim() || !medicalConsent)) return setError("Заполните имя, телефон и обязательное согласие")
    setStep((value) => Math.min(value + 1, totalSteps - 1))
  }

  const submit = async () => {
    setSubmitting(true)
    setError("")
    try {
      const result = await createSmartBooking({
        scenario,
        service_code: scenario,
        contact,
        answers: { ...answers, symptoms: symptomList, area, pain_intensity: Number(answers.pain_intensity ?? 0) },
        selected_teeth: teeth,
        consent_version: "smart-booking-v1",
        medical_consent: medicalConsent,
        marketing_consent: marketingConsent,
      })
      setSuccess(result.id)
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Не удалось отправить обращение")
    } finally {
      setSubmitting(false)
    }
  }

  if (success) {
    return <main className="min-h-[calc(100vh-160px)] bg-ivory px-4 py-16"><div className="mx-auto max-w-xl rounded-xl border border-border bg-white p-8 text-center shadow-card"><CheckCircle2 className="mx-auto mb-5 h-12 w-12 text-emerald-600" /><p className="mb-2 text-[10px] font-bold tracking-[0.2em] text-muted">ОБРАЩЕНИЕ ПРИНЯТО</p><h1 className="mb-4 font-display text-5xl text-navy">Мы получили вашу информацию</h1><p className="text-sm leading-relaxed text-muted">Администратор клиники свяжется с вами, чтобы уточнить детали и предложить доступное время. Это обращение не является диагнозом.</p><p className="mt-6 text-xs text-muted">Номер обращения: {success}</p></div></main>
  }

  const isEmergency = scenario === "emergency" || Object.entries(answers).some(([key, value]) => ["breathing_difficulty", "swallowing_difficulty", "rapid_swelling", "uncontrolled_bleeding"].includes(key) && value === true)

  return (
    <main className="min-h-[calc(100vh-160px)] bg-ivory px-4 py-8 md:px-8 md:py-14">
      <div className="mx-auto max-w-4xl">
        <div className="mb-8 flex items-center justify-between"><div><p className="text-[10px] font-bold tracking-[0.2em] text-muted">SMART BOOKING · ШАГ {step + 1} ИЗ {totalSteps}</p><h1 className="mt-2 font-display text-5xl text-navy md:text-6xl">Чем мы можем помочь?</h1></div><div className="hidden text-right text-xs text-muted md:block">Предварительная информация<br />не является диагнозом</div></div>
        <div className="mb-8 h-1 rounded-full bg-soft-blue"><div className="h-1 rounded-full bg-navy transition-all" style={{ width: `${((step + 1) / totalSteps) * 100}%` }} /></div>

        {isEmergency && <div className="mb-6 flex gap-3 rounded-lg border border-amber-300 bg-amber-50 p-4 text-sm text-amber-950"><ShieldAlert className="h-5 w-5 shrink-0" /><p>Если вам трудно дышать или глотать, быстро увеличивается отёк лица или шеи, либо кровотечение не останавливается — обратитесь за экстренной медицинской помощью и не ждите онлайн-записи.</p></div>}

        {step === 0 && <section className="grid gap-3 sm:grid-cols-2">{reasons.map((reason) => <button key={reason.id} type="button" onClick={() => { setScenario(reason.id); setStep(1) }} className={`rounded-xl border bg-white p-5 text-left transition hover:-translate-y-0.5 hover:shadow-card ${scenario === reason.id ? "border-navy ring-1 ring-navy" : "border-border"}`}><span className="text-lg text-navy">{reason.title}</span><span className="mt-2 block text-xs leading-relaxed text-muted">{reason.text}</span></button>)}</section>}

        {step === 1 && needsTeeth && <section><div className="mb-5 flex flex-wrap items-end justify-between gap-4"><div><h2 className="mb-2 text-2xl text-navy">Где вас беспокоит?</h2><p className="text-sm text-muted">Выберите зубы или область. Выбор помогает врачу подготовиться, но не определяет диагноз.</p></div><div className="flex rounded-full border border-border bg-white p-1" role="group" aria-label="Режим карты"><button type="button" aria-pressed={chartMode === "3d"} onClick={() => setChartMode("3d")} className={`rounded-full px-4 py-2 text-xs ${chartMode === "3d" ? "bg-navy text-white" : "text-muted"}`}>3D модель</button><button type="button" aria-pressed={chartMode === "2d"} onClick={() => setChartMode("2d")} className={`rounded-full px-4 py-2 text-xs ${chartMode === "2d" ? "bg-navy text-white" : "text-muted"}`}>2D схема</button></div></div><PatientToothSelector mode={chartMode} selected={teeth} onChange={setTeeth} onAreaChange={setArea} /></section>}

        {step === 1 && !needsTeeth && !needsSymptoms && <section className="rounded-xl border border-border bg-white p-6"><h2 className="mb-5 text-2xl text-navy">Расскажите немного о запросе</h2><textarea value={String(answers.note ?? "")} onChange={(event) => setAnswers({ ...answers, note: event.target.value })} placeholder="Что вы хотели бы узнать на консультации?" className="min-h-32 w-full rounded-md border border-border p-3 text-sm outline-none focus:border-navy" /><p className="mt-2 text-xs text-muted">Можно оставить поле пустым — администратор уточнит детали.</p></section>}

        {((step === 1 && !needsTeeth && needsSymptoms) || (step === 2 && needsSymptoms)) && <section><h2 className="mb-2 text-2xl text-navy">Что именно вас беспокоит?</h2><p className="mb-5 text-sm text-muted">Выберите подходящие ощущения. Это предварительная анкета для врача.</p><div className="grid gap-3 sm:grid-cols-2">{symptoms.map((symptom) => <button key={symptom} type="button" onClick={() => setSymptomList((current) => current.includes(symptom) ? current.filter((item) => item !== symptom) : [...current, symptom])} className={`rounded-lg border p-4 text-left text-sm ${symptomList.includes(symptom) ? "border-navy bg-soft-blue text-navy" : "border-border bg-white text-muted"}`}>{symptom}</button>)}</div><label className="mt-6 block text-sm text-navy">Интенсивность боли: <strong>{String(answers.pain_intensity ?? 0)}/10</strong><input type="range" min="0" max="10" value={Number(answers.pain_intensity ?? 0)} onChange={(event) => setAnswers({ ...answers, pain_intensity: event.target.value })} className="mt-3 w-full accent-navy" /></label></section>}

        {step === totalSteps - 2 && <section className="rounded-xl border border-border bg-white p-6"><h2 className="mb-5 text-2xl text-navy">Ваши контактные данные</h2><div className="grid gap-4 sm:grid-cols-2"><label className="text-xs text-muted">Имя и фамилия<input required value={contact.name} onChange={(event) => setContact({ ...contact, name: event.target.value })} className="mt-2 w-full rounded-md border border-border p-3 text-sm text-navy outline-none focus:border-navy" /></label><label className="text-xs text-muted">Телефон<input required type="tel" placeholder="+7 707 851 35 52" value={contact.phone} onChange={(event) => setContact({ ...contact, phone: event.target.value })} className="mt-2 w-full rounded-md border border-border p-3 text-sm text-navy outline-none focus:border-navy" /></label><label className="text-xs text-muted sm:col-span-2">Email, если удобно<input type="email" value={contact.email} onChange={(event) => setContact({ ...contact, email: event.target.value })} className="mt-2 w-full rounded-md border border-border p-3 text-sm text-navy outline-none focus:border-navy" /></label></div><label className="mt-6 flex gap-3 text-xs leading-relaxed text-muted"><input type="checkbox" checked={medicalConsent} onChange={(event) => setMedicalConsent(event.target.checked)} className="mt-0.5 accent-navy" />Я согласен(на) на обработку данных, которые отправляю в этой заявке, для связи по вопросу записи.</label><label className="mt-3 flex gap-3 text-xs leading-relaxed text-muted"><input type="checkbox" checked={marketingConsent} onChange={(event) => setMarketingConsent(event.target.checked)} className="mt-0.5 accent-navy" />Хочу получать новости и предложения клиники. Это необязательно.</label></section>}

        {step === totalSteps - 1 && <section className="rounded-xl border border-border bg-white p-6"><h2 className="mb-5 text-2xl text-navy">Проверьте обращение</h2><dl className="grid gap-3 text-sm sm:grid-cols-2"><div><dt className="text-xs text-muted">Причина</dt><dd className="mt-1 text-navy">{selectedReason?.title}</dd></div><div><dt className="text-xs text-muted">Зубы</dt><dd className="mt-1 text-navy">{teeth.length ? teeth.join(", ") : area || "Не указано"}</dd></div><div><dt className="text-xs text-muted">Симптомы</dt><dd className="mt-1 text-navy">{symptomList.length ? symptomList.join(", ") : "Будет уточнено администратором"}</dd></div><div><dt className="text-xs text-muted">Контакт</dt><dd className="mt-1 text-navy">{contact.name}, {contact.phone}</dd></div></dl><p className="mt-6 text-xs leading-relaxed text-muted">После отправки администратор свяжется с вами. Выбранная причина и симптомы не являются медицинским диагнозом.</p></section>}

        {error && <p className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <div className="mt-8 flex items-center justify-between"><Button type="button" variant="ghost" onClick={() => setStep((value) => Math.max(0, value - 1))} disabled={step === 0}><ArrowLeft className="h-4 w-4" />Назад</Button>{step === totalSteps - 1 ? <Button type="button" onClick={submit} disabled={submitting}><PhoneCall className="h-4 w-4" />{submitting ? "Отправляем…" : "Отправить обращение"}</Button> : <Button type="button" onClick={next}>Продолжить<ArrowRight className="h-4 w-4" /></Button>}</div>
      </div>
    </main>
  )
}
