import { useState } from 'react'
import { ArrowRight, ChevronLeft, ChevronRight, Clock3, Pencil, Plus, Repeat2, Trash2 } from 'lucide-react'
import type { Availability, Day } from './api'
import type { Edit } from './Editor'
import { dateLabel, duration, moveMonth, weekday, weekdays } from './calendar'

type Props = {
  data: Availability
  month: string
  today: string
  goTo: (month: string) => void
  edit: (edit: Edit) => void
}

function total(days: Day[]) {
  return duration(days.reduce((sum, day) => sum + day.minutes, 0))
}

export function Calendar({ data, month, today, goTo, edit }: Props) {
  const exceptions = new Set(data.exceptions.map(day => day.date))
  const current = today.slice(0, 7)
  return <section className="panel" aria-label="Calendário de disponibilidade">
    <div className="landscape">
      <h2>{dateLabel(month + '-01', { month: 'long', year: 'numeric' })}</h2>
      <div className="row"><Clock3 /><strong>{total(data.currentWeek)}</strong> nesta semana</div>
    </div>
    <div className="calendar-body">
      <div className="row between tools">
        <div className="row">
          <button aria-label="Mês anterior" disabled={month === '0001-01'} onClick={() => goTo(moveMonth(month, -1))}><ChevronLeft /></button>
          <button aria-label="Próximo mês" disabled={month === '9999-12'} onClick={() => goTo(moveMonth(month, 1))}><ChevronRight /></button>
          {current !== month && <button onClick={() => goTo(current)}>Hoje</button>}
        </div>
        <div className="row legend"><span>Hoje</span><span>Exceção</span></div>
      </div>
      <div className="calendar">
        {weekdays.map(name => <span key={name}>{name.slice(0, 3)}</span>)}
        {data.month.map(({ date, minutes }, i) => {
          const adjusted = exceptions.has(date)
          const details = dateLabel(date, { dateStyle: 'full' }) + ', ' + duration(minutes)
          return <button key={date} style={i === 0 ? { gridColumnStart: weekday(date) + 1 } : undefined}
            aria-label={details + (adjusted ? ', exceção' : '')} aria-current={date === today ? 'date' : undefined}
            className={adjusted ? 'adjusted' : minutes === 0 ? 'rest' : ''}
            onClick={() => edit({ kind: 'date', date })}>
            <span>{Number(date.slice(-2))}</span>
            <small>{duration(minutes)}</small>
          </button>
        })}
      </div>
      <div className="month-total">{total(data.month)} no mês</div>
    </div>
  </section>
}

export function Settings({ data, month, today, edit }: Props) {
  const [all, setAll] = useState(false)
  const { exceptions, week } = data
  const suggested = month === today.slice(0, 7) ? today : month + '-01'
  const defaultDate = exceptions.some(item => item.date === suggested) ? '' : suggested
  const days = week.filter(n => n > 0).length
  return <aside>
    <section className="panel padded">
      <div className="row between">
        <h2 className="row">Exceções <span className="count">{exceptions.length}</span></h2>
        {exceptions.length > 2 && <button onClick={() => setAll(!all)}>{all ? 'Mostrar menos' : 'Ver todas'}</button>}
      </div>
      {!exceptions.length && <p>A rotina vale para todas as datas.</p>}
      {(all ? exceptions : exceptions.slice(0, 2)).map(({ date, minutes }) => {
        const index = weekday(date)
        return <div className="row exception" key={date}>
          <time dateTime={date}>{date.slice(-2)}<small>{dateLabel(date, { month: 'short' }).replace('.', '')}</small></time>
          <div className="details">
            <strong>{weekdays[index]}{date.slice(0, 4) !== today.slice(0, 4) && ' · ' + date.slice(0, 4)}</strong>
            <div className="row">{duration(week[index])}<ArrowRight /><b>{minutes ? duration(minutes) : 'Sem estudo'}</b></div>
          </div>
          <button aria-label={'Editar exceção de ' + date} onClick={() => edit({ kind: 'date', date })}><Pencil /></button>
          <button aria-label={'Remover exceção de ' + date} onClick={() => edit({ kind: 'remove', date })}><Trash2 /></button>
        </div>
      })}
      <button className="outline" onClick={() => edit({ kind: 'date', date: defaultDate })}><Plus />Nova exceção</button>
    </section>
    <section className="panel padded">
      <h2 className="row"><Repeat2 />Rotina semanal</h2>
      <p className="summary"><strong>{duration(week.reduce((sum, n) => sum + n, 0))}</strong> por semana · {days} {days === 1 ? 'dia' : 'dias'}</p>
      <button className="outline" onClick={() => edit({ kind: 'week' })}><Pencil />Editar rotina</button>
    </section>
  </aside>
}
