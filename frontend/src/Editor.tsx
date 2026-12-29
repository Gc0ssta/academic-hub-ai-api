import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Check, Copy, Minus, Plus, X } from 'lucide-react'
import { errorMessage, removeException, saveException, saveWeek, type Availability } from './api'
import { dateLabel, duration, weekday, weekdays } from './calendar'

export type Edit = { kind: 'week' } | { kind: 'date' | 'remove'; date: string }
type Props = {
  edit: Edit
  data: Availability | null
  onClose: () => void
  onSaved: (message: string, date?: string) => void
}

function valid(value: string) {
  return value !== '' && Number(value) >= 0 && Number(value) <= 1440
}

function Minutes({ label, value, change }: { label: string; value: string; change: (value: string) => void }) {
  function step(amount: number) {
    change(String(Math.min(1440, Math.max(0, Number(value) + amount))))
  }
  return <div className="minutes">
    <button type="button" aria-label={'Reduzir 15 minutos de ' + label} onClick={() => step(-15)}><Minus /></button>
    <input type="number" inputMode="decimal" min="0" max="1440" step="any" required
      aria-label={'Minutos de ' + label} value={value} onChange={event => change(event.target.value)} />
    <span>min</span>
    <button type="button" aria-label={'Aumentar 15 minutos de ' + label} onClick={() => step(15)}><Plus /></button>
  </div>
}

export function Editor({ edit, data, onClose, onSaved }: Props) {
  const dialog = useRef<HTMLDialogElement>(null)
  const week = data?.week ?? weekdays.map(() => 0)
  const [draft, setDraft] = useState(() => week.map(String))
  const [previous, setPrevious] = useState(() => week.map(n => String(n || 60)))
  const [source, setSource] = useState<number | null>(null)
  const [targets, setTargets] = useState<number[]>([])
  const [date, setDate] = useState(edit.kind === 'week' ? '' : edit.date)
  const [removing, setRemoving] = useState(edit.kind === 'remove')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const exception = data?.exceptions.find(day => day.date === date)
  const [minutes, setMinutes] = useState(() => String(exception?.minutes ?? week[weekday(date)] ?? 0))
  const title = edit.kind === 'week' ? (data ? 'Editar rotina semanal' : 'Cadastrar rotina semanal')
    : removing ? 'Remover exceção?' : exception ? 'Editar exceção' : 'Nova exceção'

  useEffect(() => {
    const element = dialog.current!
    element.showModal()
    return () => element.close()
  }, [])

  function updateDay(index: number, value: string) {
    setDraft(draft.map((item, i) => i === index ? value : item))
    if (Number(value) > 0) setPrevious(previous.map((item, i) => i === index ? value : item))
  }

  function copyTime() {
    if (source === null) return
    const next = draft.map((item, i) => targets.includes(i) ? draft[source] : item)
    setDraft(next)
    setPrevious(next.map((item, i) => Number(item) > 0 ? item : previous[i]))
    setSource(null)
  }

  function changeDate(next: string) {
    setDate(next)
    const saved = data?.exceptions.find(day => day.date === next)
    setMinutes(String(saved?.minutes ?? week[weekday(next)] ?? 0))
  }

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (busy) return
    if (source !== null) return copyTime()
    setError('')
    setBusy(true)
    try {
      if (edit.kind === 'week') {
        await saveWeek(draft.map(Number))
        onSaved('Rotina salva.')
      } else if (removing) {
        await removeException(date)
        onSaved('Exceção removida. A rotina voltou a valer.', date)
      } else {
        await saveException({ date, minutes: Number(minutes) })
        onSaved('Exceção salva.', date)
      }
    } catch (err) {
      setError(errorMessage(err))
      setBusy(false)
    }
  }

  function cancel() {
    if (busy) return
    if (source !== null) setSource(null)
    else onClose()
  }

  return <dialog ref={dialog} aria-labelledby="editor-title"
    onCancel={event => { event.preventDefault(); cancel() }}
    onClick={event => { if (event.target === dialog.current) cancel() }}>
    <form onSubmit={submit}>
      <div className="row between">
        <h2 id="editor-title">{source === null ? title : 'Copiar tempo de estudo'}</h2>
        <button aria-label="Fechar" type="button" onClick={cancel}><X /></button>
      </div>
      <fieldset disabled={busy}>
        {source !== null ? <>
          <p>Aplicar {duration(Number(draft[source]))} aos dias selecionados.</p>
          <div className="row quick">
            <button type="button" onClick={() => setTargets([0, 1, 2, 3, 4])}>Dias úteis</button>
            <button type="button" onClick={() => setTargets(weekdays.map((_, i) => i))}>Todos os dias</button>
          </div>
          {weekdays.map((name, i) => i !== source && <label className="copy-target" key={name}>
            <input type="checkbox" checked={targets.includes(i)}
              onChange={e => setTargets(e.target.checked ? [...targets, i] : targets.filter(n => n !== i))} />{name}
          </label>)}
        </> : edit.kind === 'week' ? <>
          <div className="row between meta">
            <strong>{draft.every(valid) ? duration(draft.reduce((sum, n) => sum + Number(n), 0)) + ' por semana' : 'Informe de 0 a 1.440 min.'}</strong>
            {draft.some((n, i) => n !== String(week[i])) &&
              <button type="button" onClick={() => {
                setDraft(week.map(String))
                setPrevious(week.map(n => String(n || 60)))
              }}>Desfazer alterações</button>}
          </div>
          {weekdays.map((name, i) => <div className="day-row row" key={name}>
            <label><input type="checkbox" role="switch" checked={Number(draft[i]) > 0}
              onChange={e => updateDay(i, e.target.checked ? previous[i] : '0')} />{name}</label>
            <Minutes value={draft[i]} label={name} change={value => updateDay(i, value)} />
            <button type="button" disabled={!valid(draft[i])} aria-label={'Copiar tempo de ' + name}
              onClick={() => { setSource(i); setTargets([]) }}><Copy /></button>
          </div>)}
        </> : removing ? <p>Em {dateLabel(date, { dateStyle: 'long' })}, o tempo voltará a ser de {duration(week[weekday(date)])}.</p> : <>
          <label className="date-label">Data
            <input type="date" value={date} min="0001-01-01" max="9999-12-31" required
              readOnly={data?.exceptions.some(day => day.date === edit.date)}
              onChange={e => changeDate(e.target.value)} />
          </label>
          <p>Tempo disponível nesta data</p>
          <Minutes label="exceção" value={minutes} change={setMinutes} />
          <div className="row quick">
            {[0, 30, 60, 120].map(n => <button key={n} type="button" aria-pressed={minutes !== '' && Number(minutes) === n}
              onClick={() => setMinutes(String(n))}>{n ? duration(n) : 'Sem estudo'}</button>)}
          </div>
          {date && <p className="note">{weekdays[weekday(date)]} · Rotina de {duration(week[weekday(date)])}
            {exception && ' · Ajuste atual de ' + duration(exception.minutes)}</p>}
        </>}
        {error && <p role="alert">{error}</p>}
        <div className="actions row">
          {edit.kind === 'date' && exception && !removing &&
            <button type="button" className="danger-link" onClick={() => setRemoving(true)}>Remover</button>}
          <button type="button" onClick={cancel}>Cancelar</button>
          <button className={removing ? 'danger' : 'primary'} type="submit"
            disabled={source !== null && !targets.some(i => i !== source)}>
            {!removing && <Check />}
            {busy ? 'Aguarde…' : source !== null ? 'Aplicar' : removing ? 'Remover exceção' :
              edit.kind === 'week' ? 'Salvar rotina' : 'Salvar exceção'}
          </button>
        </div>
      </fieldset>
    </form>
  </dialog>
}
