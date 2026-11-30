import { useEffect, useState } from 'react'
import { AuthBoundary } from './app/auth/AuthBoundary'
import { useCrmData } from './features/crm/hooks/useCrmData'
import { AsyncState } from './shared/ui/AsyncState'

type Mode = 'public' | 'crm'

const services = [
  { number: '01', title: 'Терапия', text: 'Сохраняем естественную улыбку и возвращаем зубам здоровье.', icon: '✦' },
  { number: '02', title: 'Имплантация', text: 'Точные решения с опорой на цифровую диагностику.', icon: '◌' },
  { number: '03', title: 'Ортодонтия', text: 'Эстетика прикуса и уверенность в каждом движении.', icon: '⌁' },
]

const appointments = [
  { time: '09:30', name: 'Александра М.', service: 'Профилактический осмотр', doctor: 'А. Садыкова', tone: 'blue' },
  { time: '11:00', name: 'Данияр К.', service: 'Лечение кариеса', doctor: 'Р. Ахметов', tone: 'sand' },
  { time: '13:30', name: 'Мария Т.', service: 'Консультация ортодонта', doctor: 'А. Садыкова', tone: 'green' },
  { time: '16:00', name: 'Ерлан Н.', service: 'Профессиональная гигиена', doctor: 'Л. Исаева', tone: 'lavender' },
]

function App() {
  const [mode, setMode] = useState<Mode>(() => window.location.pathname.startsWith('/crm') ? 'crm' : 'public')
  const [menuOpen, setMenuOpen] = useState(false)
  const [bookingOpen, setBookingOpen] = useState(false)

  useEffect(() => {
    const onPopState = () => setMode(window.location.pathname.startsWith('/crm') ? 'crm' : 'public')
    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  }, [])

  const navigate = (nextMode: Mode) => {
    const path = nextMode === 'crm' ? '/crm' : '/'
    window.history.pushState({}, '', path)
    setMode(nextMode)
  }

  return (
    <div className="app-shell">
      <div className="mode-switcher" aria-label="Режим приложения">
        <button className={mode === 'public' ? 'active' : ''} onClick={() => navigate('public')}>Публичный сайт</button>
        <button className={mode === 'crm' ? 'active' : ''} onClick={() => navigate('crm')}>CRM кабинет</button>
      </div>
      {mode === 'public' ? <PublicSite onBook={() => setBookingOpen(true)} menuOpen={menuOpen} setMenuOpen={setMenuOpen} /> : <AuthBoundary><CrmShell /></AuthBoundary>}
      {bookingOpen && <BookingModal close={() => setBookingOpen(false)} />}
    </div>
  )
}

function Brand() { return <a className="brand" href="#top"><span className="brand-mark">✦</span><span>DENTAL<br /><strong>ATELIER</strong></span></a> }

function PublicSite({ onBook, menuOpen, setMenuOpen }: { onBook: () => void; menuOpen: boolean; setMenuOpen: (open: boolean) => void }) {
  return <main id="top" className="public-site">
    <header className="public-header container">
      <Brand />
      <nav className={menuOpen ? 'mobile-open' : ''}>
        <a href="#about" onClick={() => setMenuOpen(false)}>О клинике</a><a href="#services" onClick={() => setMenuOpen(false)}>Услуги</a><a href="#doctors" onClick={() => setMenuOpen(false)}>Врачи</a><a href="#contact" onClick={() => setMenuOpen(false)}>Контакты</a>
      </nav>
      <div className="header-actions"><a className="phone" href="tel:+77172707070">+7 7172 70 70 70</a><button className="button small" onClick={onBook}>Записаться</button></div>
      <button className="menu-toggle" aria-label="Открыть меню" onClick={() => setMenuOpen(!menuOpen)}>{menuOpen ? '×' : '☰'}</button>
    </header>
    <section className="hero container">
      <div className="hero-copy"><div className="eyebrow"><span /> PREMIUM DENTAL CARE · ASTANA</div><h1>Улыбка,<br /><em>к которой</em><br />хочется возвращаться.</h1><p>Премиальная стоматология с вниманием к деталям, технологиям и вашему спокойствию.</p><button className="button" onClick={onBook}>Записаться на консультацию <span>↗</span></button><div className="hero-note"><span className="avatars"><i>А</i><i>Р</i><i>Л</i></span><span>Более 2 000 пациентов<br /><b>доверяют нам свои улыбки</b></span></div></div>
      <div className="hero-visual"><div className="visual-orb orb-one" /><div className="visual-orb orb-two" /><div className="hero-card"><span>ATELIER<br />№ 01</span><div className="line-art">✧</div><small>carefully crafted<br />dental experience</small></div><div className="visual-caption"><span>01</span><span>Лечение под микроскопом<br />с 2012 года</span></div></div>
    </section>
    <section className="trust-strip"><div className="container trust-items"><span><b>12+</b> лет заботы о пациентах</span><span><b>4.9</b> средняя оценка <i>★★★★★</i></span><span><b>100%</b> цифровая диагностика</span></div></section>
    <section id="about" className="intro container"><div><div className="eyebrow"><span /> НАШ ПОДХОД</div><h2>Медицина,<br /><em>созданная</em> с заботой.</h2></div><div className="intro-text"><p>Мы верим, что стоматология может быть другой. Тихой, точной и по-настоящему человеческой.</p><a className="text-link" href="#services">Узнать больше <span>↗</span></a></div></section>
    <section id="services" className="services container"><div className="section-heading"><div><div className="eyebrow"><span /> НАПРАВЛЕНИЯ</div><h2>Забота на каждом<br /><em>этапе.</em></h2></div><p>От первого знакомства до результата,<br />которым хочется поделиться.</p></div><div className="service-grid">{services.map((service) => <article className="service-card" key={service.number}><div className="service-top"><span>{service.number}</span><b>{service.icon}</b></div><h3>{service.title}</h3><p>{service.text}</p><a href="#contact">Подробнее <span>↗</span></a></article>)}</div></section>
    <section id="doctors" className="doctors container"><div className="eyebrow"><span /> КОМАНДА</div><div className="doctors-grid"><div><h2>Люди,<br /><em>которым</em> можно доверять.</h2><p>Наши врачи — специалисты, которые сочетают опыт, деликатность и любовь к своему делу.</p><a className="text-link" href="#contact">Познакомиться с командой <span>↗</span></a></div><div className="doctor-placeholder"><div className="portrait portrait-one" /><div className="portrait portrait-two" /><div className="doctor-label"><span>01 / 04</span><strong>Команда Dental Atelier</strong></div></div></div></section>
    <section id="contact" className="contact-banner container"><div><div className="eyebrow light"><span /> БУДЕМ РАДЫ ВСТРЕЧЕ</div><h2>Начнём с<br /><em>разговора?</em></h2></div><button className="button light-button" onClick={onBook}>Записаться <span>↗</span></button></section>
    <footer className="footer container"><Brand /><span>© 2024 Dental Atelier</span><span>Астана · Сыганак 17</span><a href="tel:+77172707070">+7 7172 70 70 70</a></footer>
  </main>
}

function CrmShell() {
  const { patients, doctors, appointments: apiAppointments, loading, error, reload } = useCrmData()

  const displayedAppointments = apiAppointments.length > 0
    ? apiAppointments.map((item, index) => ({
      time: new Date(item.starts_at).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' }),
      name: patients.find((patient) => patient.id === item.patient_id)?.display_name ?? 'Пациент demo',
      service: item.status === 'completed' ? 'Завершённый приём' : 'Запланированный приём',
      doctor: doctors.find((doctor) => doctor.id === item.doctor_id)?.display_name ?? 'Врач demo',
      tone: ['blue', 'sand', 'green', 'lavender'][index % 4],
    }))
    : appointments

  return <main className="crm"><aside className="sidebar"><Brand /><div className="workspace-label">WORKSPACE</div><div className="side-nav"><a className="selected" href="#crm"><span>◈</span> Обзор</a><a href="#crm"><span>▦</span> Расписание <b>{displayedAppointments.length}</b></a><a href="#crm"><span>♙</span> Пациенты <b>{patients.length || 6}</b></a><a href="#crm"><span>♧</span> Врачи <b>{doctors.length || 4}</b></a><a href="#crm"><span>◒</span> Планы лечения</a><a href="#crm"><span>₸</span> Финансы</a></div><div className="workspace-label">УПРАВЛЕНИЕ САЙТОМ</div><div className="side-nav muted"><a href="#crm"><span>▧</span> Услуги и цены</a><a href="#crm"><span>◫</span> Акции</a><a href="#crm"><span>◌</span> Медиатека</a></div><div className="user-card"><div className="user-avatar">АМ</div><div><b>Аманат</b><span>Администратор</span></div><span>•••</span></div></aside><section className="crm-content"><header className="crm-header"><button className="crumb">⌂ / Обзор</button><div className="crm-header-actions"><span className="status-dot" /> Клиника открыта <button className="icon-button" aria-label="Поиск">⌕</button><button className="icon-button notification" aria-label="Уведомления">♢<i /></button></div></header><div className="crm-body"><div className="crm-title"><div><div className="eyebrow"><span /> ПОНЕДЕЛЬНИК, 18 НОЯБРЯ 2024</div><h1>Добрый день, Аманат <span>✦</span></h1><p>Вот что происходит в Dental Atelier сегодня.</p></div><button className="button">+ Новая запись</button></div><AsyncState loading={loading} error={error} onRetry={() => void reload()}><div className="metric-grid"><Metric value="18" label="Записи сегодня" change="+12%" icon="◷" /><Metric value={String(patients.length || 6).padStart(2, '0')} label="Новые пациенты" change="+8%" icon="♙" /><Metric value="₸ 842 500" label="Выручка за день" change="+18%" icon="₸" /><Metric value="92%" label="Загрузка врачей" change="+4%" icon="◌" /></div><div className="dashboard-grid"><section className="panel appointments"><div className="panel-head"><div><h2>Ближайшие записи</h2><p>Сегодня · данные API/demo</p></div><a href="#crm">Все записи ↗</a></div><div className="appointment-list">{displayedAppointments.map((item) => <div className="appointment" key={item.time + item.name}><time>{item.time}</time><div className={`appointment-avatar ${item.tone}`}>{item.name.slice(0, 1)}</div><div className="appointment-info"><b>{item.name}</b><span>{item.service}</span></div><div className="appointment-doctor"><span>Врач</span><b>{item.doctor}</b></div><span className="more">•••</span></div>)}</div></section><section className="panel occupancy"><div className="panel-head"><div><h2>Загрузка врачей</h2><p>{doctors.length || 4} специалистов в системе</p></div><button className="dots">•••</button></div><div className="donut"><div><strong>78%</strong><span>средняя</span></div></div><div className="legend"><span><i className="navy" /> Приём пациентов <b>64%</b></span><span><i className="sand" /> Свободные окна <b>22%</b></span><span><i className="pale" /> Перерывы <b>14%</b></span></div></section></div></AsyncState></div></section></main>
}

function Metric({ value, label, change, icon }: { value: string; label: string; change: string; icon: string }) { return <div className="metric"><div className="metric-icon">{icon}</div><span>{label}</span><strong>{value}</strong><small>{change} <em>к прошлой неделе</em></small></div> }

function BookingModal({ close }: { close: () => void }) { return <div className="modal-backdrop" role="presentation" onClick={close}><div className="booking-modal" role="dialog" aria-modal="true" aria-labelledby="booking-title" onClick={(e) => e.stopPropagation()}><button className="close" aria-label="Закрыть форму" onClick={close}>×</button><div className="eyebrow"><span /> ОНЛАЙН-ЗАПИСЬ</div><h2 id="booking-title">Начнём с<br /><em>вашего запроса.</em></h2><p>Оставьте контакты — администратор свяжется с вами в течение 15 минут.</p><label>Ваше имя<input aria-label="Ваше имя" placeholder="Как к вам обращаться?" /></label><label>Номер телефона<input aria-label="Номер телефона" inputMode="tel" placeholder="+7 (___) ___-__-__" /></label><button className="button" onClick={close}>Отправить заявку <span>↗</span></button><small>Нажимая кнопку, вы соглашаетесь на обработку персональных данных.</small></div></div> }

export default App
