import { Outlet, Link, useLocation, Navigate } from "react-router-dom"
import {
  LayoutDashboard, Calendar, Users, Stethoscope,
  ClipboardList, DollarSign, BarChart3, Image,
  Megaphone, Settings, Shield, History,
  LogOut, ChevronRight, Bell, Activity
} from "lucide-react"
import { cn } from "@/lib/utils"
import { useAuth } from "@/hooks/useAuth"

interface NavItem {
  label: string
  href: string
  icon: React.ReactNode
  group: string
}

const navItems: NavItem[] = [
  // WORKSPACE
  { label: "Dashboard", href: "/admin", icon: <LayoutDashboard className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Расписание", href: "/admin/schedule", icon: <Calendar className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Пациенты", href: "/admin/patients", icon: <Users className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Клиническая карта", href: "/admin/clinical-workspace", icon: <Activity className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Врачи", href: "/admin/doctors", icon: <Stethoscope className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Планы лечения", href: "/admin/treatment-plans", icon: <ClipboardList className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Финансы", href: "/admin/finances", icon: <DollarSign className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Аналитика", href: "/admin/analytics", icon: <BarChart3 className="w-4 h-4" />, group: "WORKSPACE" },
  { label: "Обращения", href: "/admin/requests", icon: <Bell className="w-4 h-4" />, group: "WORKSPACE" },
  // WEBSITE MANAGEMENT
  { label: "Медиатека", href: "/admin/media", icon: <Image className="w-4 h-4" />, group: "САЙТ" },
  { label: "Акции", href: "/admin/promotions", icon: <Megaphone className="w-4 h-4" />, group: "САЙТ" },
  { label: "Услуги и цены", href: "/admin/services", icon: <ClipboardList className="w-4 h-4" />, group: "САЙТ" },
  // SYSTEM
  { label: "Пользователи", href: "/admin/users", icon: <Shield className="w-4 h-4" />, group: "СИСТЕМА" },
  { label: "Журнал действий", href: "/admin/audit-log", icon: <History className="w-4 h-4" />, group: "СИСТЕМА" },
  { label: "Настройки", href: "/admin/settings", icon: <Settings className="w-4 h-4" />, group: "СИСТЕМА" },
]

function SidebarNav() {
  const location = useLocation()
  const groups = ["WORKSPACE", "САЙТ", "СИСТЕМА"]

  return (
    <nav className="flex-1 overflow-y-auto py-2">
      {groups.map((group) => (
        <div key={group} className="mb-6">
          <span className="px-4 text-[9px] tracking-[0.18em] text-muted/60 font-semibold uppercase">
            {group}
          </span>
          <div className="mt-2 flex flex-col gap-0.5 px-2">
            {navItems
              .filter((item) => item.group === group)
              .map((item) => {
                const isActive = location.pathname === item.href
                return (
                  <Link
                    key={item.href}
                    to={item.href}
                    className={cn(
                      "flex items-center gap-3 px-3 py-2.5 text-xs rounded-md transition-colors",
                      isActive
                        ? "bg-sidebar-accent text-sidebar-accent-foreground font-semibold"
                        : "text-muted hover:bg-gray-50 hover:text-navy"
                    )}
                  >
                    <span className={cn(isActive ? "text-primary" : "text-muted/70")}>
                      {item.icon}
                    </span>
                    {item.label}
                  </Link>
                )
              })}
          </div>
        </div>
      ))}
    </nav>
  )
}

export function AdminLayout() {
  const { user, isLoading, logout: handleLogout } = useAuth()

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-ivory">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-navy" />
      </div>
    )
  }

  if (!user) {
    return <Navigate to="/admin/login" replace />
  }

  return (
    <div className="flex min-h-screen bg-ivory">
      {/* Sidebar */}
      <aside className="hidden lg:flex w-[260px] flex-col bg-white border-r border-sidebar-border">
        {/* Logo */}
        <div className="px-5 pt-6 pb-8">
          <Link to="/admin" className="flex items-center gap-2.5 text-navy">
            <span className="text-xl font-light">✦</span>
            <span className="text-[9px] leading-tight tracking-[0.17em]">
              DENTAL ATELIER<br />
              <strong className="text-[11px] tracking-[0.2em]">CRM</strong>
            </span>
          </Link>
        </div>

        <SidebarNav />

        {/* User card */}
        <div className="border-t border-sidebar-border p-4 flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-soft-blue flex items-center justify-center text-xs text-navy font-semibold">
            {user.email?.charAt(0).toUpperCase() ?? "A"}
          </div>
          <div className="flex-1 min-w-0">
            <div className="text-xs font-medium text-navy truncate">{user.email}</div>
            <div className="text-[10px] text-muted">Администратор</div>
          </div>
          <button
            onClick={handleLogout}
            className="text-muted hover:text-navy transition-colors"
            title="Выйти"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 min-w-0 flex flex-col">
        {/* Top bar */}
        <header className="h-16 bg-white border-b border-border flex items-center justify-between px-6">
          <div className="flex items-center gap-2 text-xs text-muted">
            <Link to="/admin" className="hover:text-navy">CRM</Link>
            <ChevronRight className="w-3 h-3" />
            <span className="text-navy font-medium">Dashboard</span>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 text-xs text-muted">
              <span className="w-2 h-2 rounded-full bg-success" />
              <span>Система работает</span>
            </div>
            <button className="relative text-muted hover:text-navy transition-colors">
              <Bell className="w-4 h-4" />
            </button>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-6 md:p-8 max-w-[1500px]">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
