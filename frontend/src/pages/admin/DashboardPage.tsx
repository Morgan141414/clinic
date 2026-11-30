import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import {
  Calendar, Users, CheckCircle,
  DollarSign, ArrowUpRight
} from "lucide-react"

interface MetricCardProps {
  icon: React.ReactNode
  label: string
  value: string
  change?: string
  changeType?: "positive" | "negative" | "neutral"
}

function MetricCard({ icon, label, value, change, changeType = "neutral" }: MetricCardProps) {
  return (
    <Card className="relative">
      <CardContent className="p-5">
        <div className="absolute right-4 top-4 text-muted/40">
          {icon}
        </div>
        <span className="text-[10px] text-muted block mb-4">{label}</span>
        <strong className="text-2xl font-medium tracking-tight block">{value}</strong>
        {change && (
          <small className={`text-[10px] mt-2 block ${
            changeType === "positive" ? "text-success" :
            changeType === "negative" ? "text-destructive" :
            "text-muted"
          }`}>
            {change}
          </small>
        )}
      </CardContent>
    </Card>
  )
}

const todayAppointments = [
  { time: "09:30", name: "Александра М.", service: "Профилактический осмотр", doctor: "А. Садыкова", color: "bg-soft-blue" },
  { time: "11:00", name: "Данияр К.", service: "Лечение кариеса", doctor: "Р. Ахметов", color: "bg-warm-sand" },
  { time: "13:30", name: "Мария Т.", service: "Консультация ортодонта", doctor: "А. Садыкова", color: "bg-emerald-100" },
  { time: "16:00", name: "Ерлан Н.", service: "Профессиональная гигиена", doctor: "Л. Исаева", color: "bg-purple-100" },
]

export function DashboardPage() {
  return (
    <div className="animate-fade-in">
      {/* Title */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-8 gap-4">
        <div>
          <span className="text-[10px] tracking-[0.18em] text-muted font-semibold uppercase">
            Обзор
          </span>
          <h1 className="text-2xl md:text-3xl font-medium tracking-tight text-navy mt-2">
            Dashboard <span className="text-warm-sand text-xl">✦</span>
          </h1>
          <p className="text-xs text-muted mt-1">
            Данные за сегодня, {new Date().toLocaleDateString("ru-RU", { day: "numeric", month: "long", year: "numeric" })}
          </p>
        </div>
        <Button size="sm">
          Новая запись <ArrowUpRight className="w-3.5 h-3.5 ml-1" />
        </Button>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
        <MetricCard
          icon={<Calendar className="w-5 h-5" />}
          label="Записи сегодня"
          value="12"
          change="+3 по сравнению со вчера"
          changeType="positive"
        />
        <MetricCard
          icon={<Users className="w-5 h-5" />}
          label="Новые пациенты"
          value="4"
          change="За эту неделю"
          changeType="neutral"
        />
        <MetricCard
          icon={<CheckCircle className="w-5 h-5" />}
          label="Завершённые"
          value="8"
          change="66.7% от записей"
          changeType="positive"
        />
        <MetricCard
          icon={<DollarSign className="w-5 h-5" />}
          label="Выручка"
          value="485 000 ₸"
          change="+12% к прошлой неделе"
          changeType="positive"
        />
      </div>

      {/* Grid: Appointments + Occupancy */}
      <div className="grid grid-cols-1 lg:grid-cols-[1.7fr_1fr] gap-5">
        {/* Today's appointments */}
        <Card>
          <CardHeader className="pb-2">
            <div className="flex justify-between items-start">
              <div>
                <CardTitle className="text-sm font-semibold">Записи на сегодня</CardTitle>
                <p className="text-[10px] text-muted mt-1">Ближайшие приёмы</p>
              </div>
              <a href="#" className="text-[10px] text-primary hover:underline">Все записи →</a>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-0">
              {todayAppointments.map((apt, i) => (
                <div key={i} className="grid grid-cols-[48px_34px_1fr_100px_16px] items-center gap-2.5 border-t border-border py-3 first:border-t-0">
                  <time className="text-[11px] text-muted">{apt.time}</time>
                  <div className={`w-8 h-8 rounded-full ${apt.color} flex items-center justify-center text-[10px] text-navy font-medium`}>
                    {apt.name.charAt(0)}
                  </div>
                  <div className="min-w-0">
                    <div className="text-[11px] font-semibold text-navy truncate">{apt.name}</div>
                    <div className="text-[9px] text-muted truncate">{apt.service}</div>
                  </div>
                  <div className="hidden md:block">
                    <div className="text-[11px] font-semibold text-navy">{apt.doctor}</div>
                    <div className="text-[9px] text-muted">Стоматолог</div>
                  </div>
                  <button className="text-muted/40 text-xs">⋯</button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Occupancy */}
        <Card>
          <CardHeader className="pb-2">
            <div className="flex justify-between items-start">
              <div>
                <CardTitle className="text-sm font-semibold">Загруженность</CardTitle>
                <p className="text-[10px] text-muted mt-1">Сегодня</p>
              </div>
              <button className="text-muted/40 text-xs">⋯</button>
            </div>
          </CardHeader>
          <CardContent>
            {/* Simple donut visualization */}
            <div className="flex justify-center my-4">
              <div
                className="w-36 h-36 rounded-full flex items-center justify-center relative"
                style={{
                  background: "conic-gradient(#18364B 0% 64%, #c8d7d7 64% 86%, #e8e3d8 86%)",
                }}
              >
                <div className="absolute inset-4 rounded-full bg-white flex flex-col items-center justify-center">
                  <strong className="text-xl font-medium text-navy">64%</strong>
                  <span className="text-[9px] text-muted mt-0.5">загрузка</span>
                </div>
              </div>
            </div>
            <div className="border-t border-border pt-4 space-y-3">
              <div className="flex items-center gap-2 text-[10px] text-muted">
                <span className="w-2 h-2 rounded-full bg-navy" />
                <span>Занято</span>
                <strong className="ml-auto text-navy">64%</strong>
              </div>
              <div className="flex items-center gap-2 text-[10px] text-muted">
                <span className="w-2 h-2 rounded-full bg-[#c8d7d7]" />
                <span>Доступно</span>
                <strong className="ml-auto text-navy">22%</strong>
              </div>
              <div className="flex items-center gap-2 text-[10px] text-muted">
                <span className="w-2 h-2 rounded-full bg-warm-sand" />
                <span>Перерыв</span>
                <strong className="ml-auto text-navy">14%</strong>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Demo notice */}
      <div className="mt-6 bg-warm-sand/30 border border-warm-sand/50 rounded-lg p-4 text-xs text-muted">
        <strong className="text-navy">ⓘ Демонстрационные данные.</strong> Показатели Dashboard будут рассчитываться из реальных данных PostgreSQL после завершения настройки системы.
        Числа выше — примеры интерфейса.
      </div>
    </div>
  )
}
