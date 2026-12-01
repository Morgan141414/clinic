import { Outlet, Link } from "react-router-dom"
import { Phone, MapPin, ArrowUpRight, Menu, X } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useState } from "react"

function Logo() {
  return (
    <Link to="/" className="flex items-center gap-2.5 text-navy">
      <span className="text-2xl font-light">✦</span>
      <span className="text-[10px] leading-tight tracking-[0.17em]">
        DENTAL<br />
        <strong className="text-[13px] tracking-[0.25em]">ATELIER</strong>
      </span>
    </Link>
  )
}

export function PublicLayout() {
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <div className="min-h-screen bg-ivory">
      {/* Header */}
      <header className="h-20 md:h-[94px] flex items-center justify-between max-w-[1200px] mx-auto px-4 md:px-8">
        <Logo />

        {/* Desktop Nav */}
        <nav className="hidden md:flex gap-8 ml-16 text-xs text-muted">
          <Link to="/" className="hover:text-navy transition-colors">Главная</Link>
          <a href="#about" className="hover:text-navy transition-colors">О клинике</a>
          <a href="#services" className="hover:text-navy transition-colors">Услуги</a>
          <a href="#doctors" className="hover:text-navy transition-colors">Врачи</a>
          <a href="#contact" className="hover:text-navy transition-colors">Контакты</a>
        </nav>

        <div className="hidden md:flex items-center gap-6">
          <a href="tel:+77078513552" className="text-xs font-semibold text-navy">
            <Phone className="w-3.5 h-3.5 inline mr-1.5" />
            +7 707 851 35 52
          </a>
          <Button asChild size="sm">
            <Link to="/booking">
            Записаться
            <ArrowUpRight className="w-4 h-4" />
            </Link>
          </Button>
        </div>

        {/* Mobile menu toggle */}
        <button
          className="md:hidden text-navy"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label={menuOpen ? "Закрыть меню" : "Открыть меню"}
        >
          {menuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
        </button>

        {/* Mobile Nav */}
        {menuOpen && (
          <nav className="absolute top-[76px] left-4 right-4 bg-white z-50 p-5 shadow-elevated rounded-lg flex flex-col gap-4 md:hidden">
            <Link to="/" onClick={() => setMenuOpen(false)} className="text-sm text-navy">Главная</Link>
            <a href="#about" onClick={() => setMenuOpen(false)} className="text-sm text-muted">О клинике</a>
            <a href="#services" onClick={() => setMenuOpen(false)} className="text-sm text-muted">Услуги</a>
            <a href="#doctors" onClick={() => setMenuOpen(false)} className="text-sm text-muted">Врачи</a>
            <a href="#contact" onClick={() => setMenuOpen(false)} className="text-sm text-muted">Контакты</a>
            <Button asChild className="w-full mt-2" size="sm"><Link to="/booking">Записаться</Link></Button>
          </nav>
        )}
      </header>

      {/* Page Content */}
      <main>
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="border-t border-border mt-16">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 py-8 flex flex-col md:flex-row items-center justify-between gap-4 text-[10px] text-muted">
          <Logo />
          <div className="flex items-center gap-4">
            <a
              href="https://2gis.kz/astana/firm/70000001080437929"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 hover:text-navy transition-colors"
            >
              <MapPin className="w-3 h-3" />
              Астана · 2GIS
            </a>
            <a href="https://wa.me/77078513552" target="_blank" rel="noopener noreferrer" className="hover:text-navy transition-colors">
              WhatsApp
            </a>
          </div>
          <span>© {new Date().getFullYear()} Dental Atelier. Все права защищены.</span>
        </div>
      </footer>
    </div>
  )
}
