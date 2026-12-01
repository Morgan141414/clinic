import { Button } from "@/components/ui/button"
import { Link } from "react-router-dom"
import { ArrowUpRight, Microscope, Shield, Clock, Star, ChevronRight, Phone } from "lucide-react"

const services = [
  { number: "01", title: "Терапия", text: "Сохраняем естественную улыбку и возвращаем зубам здоровье.", icon: "✦" },
  { number: "02", title: "Имплантация", text: "Точные решения с опорой на цифровую диагностику.", icon: "◌" },
  { number: "03", title: "Ортодонтия", text: "Эстетика прикуса и уверенность в каждом движении.", icon: "⌁" },
  { number: "04", title: "Хирургия", text: "Безопасные хирургические вмешательства с применением современных методик.", icon: "✧" },
  { number: "05", title: "Профессиональная гигиена", text: "Профилактика и поддержание здоровья полости рта.", icon: "○" },
  { number: "06", title: "Эстетическая стоматология", text: "Виниры, отбеливание и реставрация для идеальной улыбки.", icon: "◇" },
]

const advantages = [
  { icon: <Microscope className="w-6 h-6" />, title: "Лечение под микроскопом", text: "Точность до микрона для сохранения здоровых тканей" },
  { icon: <Shield className="w-6 h-6" />, title: "Современное оборудование", text: "Оснащение европейского класса для безопасного лечения" },
  { icon: <Clock className="w-6 h-6" />, title: "Опытные врачи", text: "Специалисты с подтверждённой квалификацией" },
  { icon: <Star className="w-6 h-6" />, title: "Индивидуальный подход", text: "Персональный план лечения для каждого пациента" },
]

const steps = [
  { step: "01", title: "Консультация", text: "Осмотр, диагностика и составление плана лечения" },
  { step: "02", title: "План лечения", text: "Согласование процедур, сроков и стоимости" },
  { step: "03", title: "Лечение", text: "Выполнение процедур с использованием современных технологий" },
  { step: "04", title: "Наблюдение", text: "Контрольные осмотры и профилактика" },
]

const faq = [
  { q: "Как записаться на приём?", a: "Вы можете записаться через форму на сайте, по телефону или через WhatsApp." },
  { q: "Какие способы оплаты доступны?", a: "Наличные, банковские карты и безналичный расчёт." },
  { q: "Проводите ли вы лечение под микроскопом?", a: "Да, наша клиника оснащена стоматологическими микроскопами для максимально точного лечения." },
  { q: "Есть ли детский стоматолог?", a: "Информация уточняется. Пожалуйста, свяжитесь с нами для уточнения." },
]

export function HomePage() {
  return (
    <>
      {/* Hero */}
      <section className="max-w-[1200px] mx-auto px-4 md:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 min-h-[560px] items-center">
          <div>
            <div className="flex items-center gap-2.5 mb-6">
              <span className="w-6 h-px bg-muted/40" />
              <span className="text-[10px] tracking-[0.21em] font-bold text-muted">
                PREMIUM DENTAL CARE · ASTANA
              </span>
            </div>
            <h1 className="text-5xl md:text-6xl lg:text-7xl font-medium leading-[0.91] tracking-tight text-navy mb-7">
              Улыбка,<br />
              <em className="font-display text-[1.22em] font-medium not-italic">к которой</em><br />
              хочется возвращаться.
            </h1>
            <p className="text-sm text-muted leading-relaxed max-w-[350px] mb-7">
              Премиальная стоматология с вниманием к деталям, технологиям и вашему спокойствию.
            </p>
            <Button asChild size="lg" className="text-sm">
              <Link to="/booking">
              Записаться на консультацию
              <ArrowUpRight className="w-4 h-4 ml-4" />
              </Link>
            </Button>
            <div className="flex items-center gap-3 mt-10 text-[10px] text-muted">
              <div className="flex -space-x-2">
                <span className="w-8 h-8 rounded-full bg-soft-blue border-2 border-ivory flex items-center justify-center text-navy text-[10px] font-medium">А</span>
                <span className="w-8 h-8 rounded-full bg-warm-sand border-2 border-ivory flex items-center justify-center text-navy text-[10px] font-medium">Р</span>
                <span className="w-8 h-8 rounded-full bg-emerald-100 border-2 border-ivory flex items-center justify-center text-navy text-[10px] font-medium">Л</span>
              </div>
              <span>Более 2 000 пациентов<br /><strong className="text-navy">доверяют нам свои улыбки</strong></span>
            </div>
          </div>
          <div className="hidden lg:block h-[535px] relative overflow-hidden rounded bg-gradient-to-br from-soft-blue via-[#c5d8d8] to-warm-sand">
            <div className="absolute inset-20 border border-white/40 bg-gradient-to-br from-white/20 to-navy/10 flex flex-col items-center justify-center text-white text-center tracking-[0.22em] text-[10px]">
              <span>ATELIER<br />№ 01</span>
              <div className="text-[100px] font-serif font-extralight my-2">✧</div>
              <small className="text-[8px] tracking-[0.28em] text-white/60">careful precision · gentle care</small>
            </div>
          </div>
        </div>
      </section>

      {/* Trust strip */}
      <section className="bg-navy text-soft-blue">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 py-6 flex flex-wrap justify-between gap-4 text-[10px] tracking-wide">
          <span><strong className="text-white text-lg mr-2 font-medium">15+</strong> лет опыта</span>
          <span><strong className="text-white text-lg mr-2 font-medium">2 000+</strong> пациентов</span>
          <span><strong className="text-white text-lg mr-2 font-medium">98%</strong> рекомендуют</span>
          <span><strong className="text-white text-lg mr-2 font-medium">24/7</strong> онлайн-запись</span>
        </div>
      </section>

      {/* Advantages */}
      <section id="about" className="max-w-[1200px] mx-auto px-4 md:px-8 py-20 md:py-28">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-16">
          <div>
            <div className="flex items-center gap-2.5 mb-5">
              <span className="w-6 h-px bg-muted/40" />
              <span className="text-[10px] tracking-[0.21em] font-bold text-muted">О КЛИНИКЕ</span>
            </div>
            <h2 className="text-4xl md:text-5xl font-medium leading-[0.91] tracking-tight text-navy">
              Технологии<br />
              <em className="font-display text-[1.22em] font-medium not-italic">и забота</em><br />
              в каждой детали.
            </h2>
          </div>
          <div className="self-end max-w-[360px] text-sm text-muted leading-relaxed">
            <p>
              Dental Atelier — это клиника, где стоматология становится искусством.
              Мы используем микроскопы, цифровую диагностику и индивидуальный подход.
            </p>
            <a href="#services" className="inline-flex gap-6 mt-5 text-navy text-[11px] font-bold border-b border-muted/30 pb-2.5 hover:border-navy transition-colors">
              Подробнее об услугах <ChevronRight className="w-4 h-4" />
            </a>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mt-16">
          {advantages.map((item, i) => (
            <div key={i} className="bg-white border border-border rounded-lg p-6 hover:shadow-card transition-shadow">
              <div className="text-navy mb-4">{item.icon}</div>
              <h3 className="text-sm font-semibold text-navy mb-2">{item.title}</h3>
              <p className="text-xs text-muted leading-relaxed">{item.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Services */}
      <section id="services" className="max-w-[1200px] mx-auto px-4 md:px-8 pb-20 md:pb-28">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-12">
          <div>
            <div className="flex items-center gap-2.5 mb-5">
              <span className="w-6 h-px bg-muted/40" />
              <span className="text-[10px] tracking-[0.21em] font-bold text-muted">НАШИ УСЛУГИ</span>
            </div>
            <h2 className="text-4xl md:text-5xl font-medium leading-[0.91] tracking-tight text-navy">
              Полный спектр<br /><em className="font-display text-[1.22em] font-medium not-italic">стоматологических</em> услуг.
            </h2>
          </div>
          <p className="text-xs text-muted leading-relaxed max-w-[260px] mt-4 md:mt-0">
            Каждая услуга — это результат диагностики, планирования и точного исполнения.
          </p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {services.map((service) => (
            <div key={service.number} className="border-t border-muted/20 pt-5 pb-6 min-h-[220px]">
              <div className="flex justify-between text-[10px] text-muted/60 mb-8">
                <span>{service.number}</span>
                <span className="text-2xl font-light text-muted/30">{service.icon}</span>
              </div>
              <h3 className="font-display text-3xl font-medium text-navy mb-2">{service.title}</h3>
              <p className="text-xs text-muted leading-relaxed max-w-[250px]">{service.text}</p>
              <a href="#" className="inline-flex gap-5 text-[10px] font-bold text-navy mt-4 hover:gap-6 transition-all">
                Подробнее <ArrowUpRight className="w-3 h-3" />
              </a>
            </div>
          ))}
        </div>
      </section>

      {/* Doctors */}
      <section id="doctors" className="max-w-[1200px] mx-auto px-4 md:px-8 py-16 md:py-24">
        <div className="grid grid-cols-1 lg:grid-cols-[40%_60%] gap-8 items-center">
          <div>
            <div className="flex items-center gap-2.5 mb-5">
              <span className="w-6 h-px bg-muted/40" />
              <span className="text-[10px] tracking-[0.21em] font-bold text-muted">КОМАНДА</span>
            </div>
            <h2 className="text-4xl md:text-5xl font-medium leading-[0.91] tracking-tight text-navy">
              Наши<br /><em className="font-display text-[1.22em] font-medium not-italic">врачи</em>
            </h2>
            <p className="text-sm text-muted leading-relaxed max-w-[290px] mt-5">
              Специалисты с подтверждённым опытом и постоянным повышением квалификации.
            </p>
            <p className="text-xs text-muted/60 mt-4 bg-warm-sand/40 p-3 rounded">
              ⓘ Фотографии и информация о врачах будут добавлены через CRM после предоставления данных клиникой.
            </p>
          </div>
          <div className="h-[340px] bg-gradient-to-br from-soft-blue to-warm-sand rounded relative overflow-hidden lg:ml-16">
            <div className="absolute bottom-5 left-6 right-6 flex justify-between text-white text-[10px]">
              <span className="text-white/60">DENTAL ATELIER</span>
              <strong className="font-medium">Команда специалистов →</strong>
            </div>
          </div>
        </div>
      </section>

      {/* Treatment Steps */}
      <section className="max-w-[1200px] mx-auto px-4 md:px-8 pb-20">
        <div className="text-center mb-12">
          <div className="flex items-center justify-center gap-2.5 mb-5">
            <span className="w-6 h-px bg-muted/40" />
            <span className="text-[10px] tracking-[0.21em] font-bold text-muted">КАК ПРОХОДИТ ЛЕЧЕНИЕ</span>
            <span className="w-6 h-px bg-muted/40" />
          </div>
          <h2 className="text-4xl md:text-5xl font-medium leading-[0.91] tracking-tight text-navy">
            От консультации<br /><em className="font-display text-[1.22em] font-medium not-italic">до результата</em>
          </h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {steps.map((s) => (
            <div key={s.step} className="bg-white border border-border rounded-lg p-6">
              <span className="text-3xl font-light text-muted/20 block mb-4">{s.step}</span>
              <h3 className="text-sm font-semibold text-navy mb-2">{s.title}</h3>
              <p className="text-xs text-muted leading-relaxed">{s.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section className="max-w-[1200px] mx-auto px-4 md:px-8 pb-20">
        <h2 className="text-3xl font-medium tracking-tight text-navy mb-8">
          Частые <em className="font-display not-italic">вопросы</em>
        </h2>
        <div className="space-y-4">
          {faq.map((item, i) => (
            <details key={i} className="bg-white border border-border rounded-lg group">
              <summary className="p-5 text-sm font-medium text-navy cursor-pointer list-none flex justify-between items-center">
                {item.q}
                <ChevronRight className="w-4 h-4 text-muted group-open:rotate-90 transition-transform" />
              </summary>
              <div className="px-5 pb-5 text-xs text-muted leading-relaxed">{item.a}</div>
            </details>
          ))}
        </div>
      </section>

      {/* Contact Banner */}
      <section id="contact" className="max-w-[1200px] mx-auto px-4 md:px-8 pb-16">
        <div className="bg-navy text-white p-10 md:p-16 flex flex-col md:flex-row justify-between items-start md:items-end gap-8 rounded">
          <div>
            <div className="flex items-center gap-2.5 mb-4">
              <span className="w-6 h-px bg-white/30" />
              <span className="text-[10px] tracking-[0.21em] font-bold text-white/50">СВЯЖИТЕСЬ С НАМИ</span>
            </div>
            <h2 className="text-4xl md:text-5xl font-medium leading-[0.91] tracking-tight">
              Запишитесь<br /><em className="font-display text-[1.22em] font-medium not-italic">сегодня</em>
            </h2>
            <div className="mt-6 space-y-2 text-sm text-white/70">
              <a href="tel:+77078513552" className="flex items-center gap-2 hover:text-white transition-colors">
                <Phone className="w-4 h-4" /> +7 707 851 35 52
              </a>
              <a href="https://wa.me/77078513552" target="_blank" rel="noopener noreferrer" className="hover:text-white transition-colors">
                WhatsApp
              </a>
              <a
                href="https://2gis.kz/astana/firm/70000001080437929"
                target="_blank"
                rel="noopener noreferrer"
                className="hover:text-white transition-colors"
              >
                📍 Астана · Показать на карте 2GIS
              </a>
            </div>
          </div>
          <Button variant="secondary" size="lg" className="bg-white text-navy hover:bg-white/90 shadow-none">
            Записаться на приём <ArrowUpRight className="w-4 h-4 ml-2" />
          </Button>
        </div>
      </section>
    </>
  )
}
