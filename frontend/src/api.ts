import { monthRange, weekRange } from './calendar.ts'

export type Day = { date: string; minutes: number }
type Weekly = { days: { weekday: number; minutes: number }[] }
export type Availability = {
  week: number[]
  exceptions: Day[]
  month: Day[]
  currentWeek: Day[]
}

async function request(path: string, options: RequestInit) {
  const response = await fetch('/availability' + path, options)
  if (response.status === 503) throw new Error('Banco indisponível. Tente novamente.')
  if (response.status === 422) throw new Error('Confira a data e os minutos informados.')
  if (response.status === 409) throw new Error('A rotina mudou. Recarregue a disponibilidade.')
  return response
}

function check(response: Response) {
  if (!response.ok) throw new Error('Não foi possível concluir a operação. Verifique se a API está ligada.')
}

async function period(range: { start: string; end: string }, signal: AbortSignal): Promise<Day[]> {
  const response = await request('?' + new URLSearchParams(range), { signal })
  check(response)
  return response.json()
}

export async function loadAvailability(month: string, today: string, signal: AbortSignal): Promise<Availability | null> {
  const weekly = await request('/weekly', { signal })
  if (weekly.status === 404) return null
  check(weekly)
  const { days }: Weekly = await weekly.json()
  const week = days.sort((a, b) => a.weekday - b.weekday).map(day => day.minutes)

  // A semana atual pode atravessar a virada do mês ou do ano.
  const [exceptions, dates, currentWeek] = await Promise.all([
    request('/exceptions', { signal }),
    period(monthRange(month), signal),
    period(weekRange(today), signal),
  ])
  check(exceptions)
  return { week, exceptions: await exceptions.json(), month: dates, currentWeek }
}

async function put(path: string, body: unknown) {
  const response = await request(path, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  check(response)
}

export function saveWeek(week: number[]) {
  return put('/weekly', { days: week.map((minutes, weekday) => ({ weekday, minutes })) })
}

export function saveException({ date, minutes }: Day) {
  return put('/exceptions/' + date, { minutes })
}

export async function removeException(date: string) {
  const response = await request('/exceptions/' + date, { method: 'DELETE' })
  // Uma exclusão em outra janela já restaurou a rotina.
  if (response.status !== 404) check(response)
}

export function errorMessage(error: unknown) {
  if (error instanceof Error && !(error instanceof TypeError || error instanceof SyntaxError)) return error.message
  return 'Sem resposta da API. Confira o servidor local e tente novamente.'
}
