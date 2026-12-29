import { useEffect, useState } from 'react'
import { Clock3, LayoutDashboard, Menu, Moon, Plus, Sun } from 'lucide-react'
import { Calendar, Settings } from './Availability'
import { Editor, type Edit } from './Editor'
import { errorMessage, loadAvailability, type Availability } from './api'
import { dateLabel, duration, localToday } from './calendar'

export function App() {
  const [today, setToday] = useState(localToday)
  const [month, setMonth] = useState(today.slice(0, 7))
  const [page, setPage] = useState<'today' | 'availability'>('availability')
  const [mobile, setMobile] = useState(() => window.innerWidth < 1000)
  const [open, setOpen] = useState(!mobile)
  const [dark, setDark] = useState(() => matchMedia('(prefers-color-scheme: dark)').matches)
  const [data, setData] = useState<Availability | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [revision, setRevision] = useState(0)
  const [edit, setEdit] = useState<Edit | null>(null)
  const [notice, setNotice] = useState('')

  useEffect(() => {
    const timer = setInterval(() => setToday(localToday()), 60_000)
    const screen = matchMedia('(max-width: 999px)')
    const resize = () => {
      setMobile(screen.matches)
      setOpen(!screen.matches)
    }
    screen.addEventListener('change', resize)
    return () => {
      clearInterval(timer)
      screen.removeEventListener('change', resize)
    }
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setError('')
    loadAvailability(month, today, controller.signal)
      .then(result => { if (!controller.signal.aborted) setData(result) })
      .catch(reason => { if (!controller.signal.aborted) setError(errorMessage(reason)) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [month, today, revision])

  useEffect(() => {
    if (!notice) return
    const timer = setTimeout(() => setNotice(''), 3500)
    return () => clearTimeout(timer)
  }, [notice])

  function saved(message: string, date?: string) {
    setEdit(null)
    setNotice(message)
    if (date) setMonth(date.slice(0, 7))
    setRevision(n => n + 1)
  }

  function navigate(next: typeof page) {
    setPage(next)
    if (mobile) setOpen(false)
  }

  const availability = page === 'availability'
  const day = data?.currentWeek.find(item => item.date === today)
  const props = { month, today, goTo: setMonth, edit: setEdit }

  return <div className={'app' + (open ? ' open' : '')} data-theme={dark ? 'dark' : 'light'}
    onKeyDown={e => { if (e.key === 'Escape' && !edit) setOpen(false) }}>
    <header className="row">
      <button aria-label={open ? 'Fechar menu' : 'Abrir menu'} aria-expanded={open}
        aria-controls="nav" onClick={() => setOpen(!open)}><Menu /></button>
      <strong className="brand"><img src="/marca.svg" width="34" height="34" alt="" />Academic Hub <b>AI</b></strong>
      <button aria-label="Alternar tema" onClick={() => setDark(!dark)}>{dark ? <Sun /> : <Moon />}</button>
    </header>
    <div className="body">
      {open && <div className="shade" onClick={() => setOpen(false)} />}
      <nav id="nav" aria-label="Meus estudos" inert={!open}>
        <strong>Meus estudos</strong>
        <button aria-current={!availability ? 'page' : undefined} onClick={() => navigate('today')}><LayoutDashboard />Hoje</button>
        <button aria-current={availability ? 'page' : undefined} onClick={() => navigate('availability')}><Clock3 />Disponibilidade</button>
      </nav>
      <main inert={mobile && open}>
        <div className="content">
          <h1>{availability ? 'Disponibilidade' : 'Hoje'}</h1>
          <p>{availability ? 'Organize sua rotina de estudos e ajuste datas específicas.' : dateLabel(today, { dateStyle: 'full' })}</p>
          {loading ? <p role="status">Carregando disponibilidade…</p>
            : error ? <section className="panel padded">
                <p role="alert">{error}</p><button className="outline" onClick={() => setRevision(n => n + 1)}>Tentar novamente</button>
              </section>
            : !data ? <section className="landscape first">
                <h2>Quanto tempo você tem para estudar?</h2>
                <p>Defina sua semana típica. Depois, ajuste datas específicas no calendário.</p>
                <button className="primary" onClick={() => setEdit({ kind: 'week' })}><Plus />Cadastrar rotina</button>
              </section>
            : availability ? <div className="layout">
                <Calendar {...props} data={data} />
                <Settings {...props} data={data} />
              </div>
            : day && <section className="panel daily">
                <div className="landscape"><h2>{duration(day.minutes)} disponíveis hoje</h2></div>
                <div className="padded"><button className="outline" onClick={() => setEdit({ kind: 'date', date: today })}><Clock3 />Ajustar só hoje</button></div>
              </section>}
          {notice && <div role="status" className="notice">{notice}</div>}
        </div>
      </main>
    </div>
    {edit && <Editor data={data} edit={edit} onClose={() => setEdit(null)} onSaved={saved} />}
  </div>
}
