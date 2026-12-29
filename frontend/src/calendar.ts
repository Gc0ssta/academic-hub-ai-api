export const weekdays = [
  'Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira',
  'Sexta-feira', 'Sábado', 'Domingo',
]

// Hoje segue o relógio local. Para fazer contas com datas sem horário,
// usamos UTC do início ao fim, sem converter a meia-noite para outro fuso.
export function localToday(now = new Date()) {
  return [now.getFullYear(), now.getMonth() + 1, now.getDate()]
    .map(n => String(n).padStart(2, '0')).join('-')
}

export function weekday(date: string) {
  return (new Date(date).getUTCDay() + 6) % 7
}

function addDays(date: string, amount: number) {
  const day = new Date(date)
  day.setUTCDate(day.getUTCDate() + amount)
  return day.toISOString().slice(0, 10)
}

export function moveMonth(month: string, amount: number) {
  const first = new Date(month + '-01')
  first.setUTCMonth(first.getUTCMonth() + amount)
  return first.toISOString().slice(0, 7)
}

export function monthRange(month: string) {
  const end = month === '9999-12' ? '9999-12-31' : addDays(moveMonth(month, 1) + '-01', -1)
  return { start: month + '-01', end }
}

export function weekRange(date: string) {
  const start = addDays(date, -weekday(date))
  return { start, end: addDays(start, 6) }
}

export function dateLabel(date: string, options: Intl.DateTimeFormatOptions) {
  return new Date(date).toLocaleDateString('pt-BR', { ...options, timeZone: 'UTC' })
}

export function duration(minutes: number) {
  const rounded = Math.round(minutes * 100) / 100
  const hours = Math.floor(rounded / 60)
  const rest = rounded % 60
  if (minutes > 0 && rounded === 0) return '<0,01 min'
  if (!hours) return rest.toLocaleString('pt-BR') + ' min'
  return hours + 'h' + (rest ? rest.toLocaleString('pt-BR', { minimumIntegerDigits: 2 }) : '')
}
