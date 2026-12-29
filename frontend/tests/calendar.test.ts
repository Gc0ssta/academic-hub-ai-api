import assert from 'node:assert/strict'
import test from 'node:test'
import { duration, localToday, monthRange, moveMonth, weekday, weekRange } from '../src/calendar.ts'

test('usa a data local mesmo perto da meia-noite', () => {
  assert.equal(localToday(new Date(2026, 11, 31, 23, 59)), '2026-12-31')
})

test('segunda é 0 e um mês que começa no domingo usa a última coluna', () => {
  assert.equal(weekday('2026-11-01'), 6)
  assert.equal(weekday('2026-11-02'), 0)
})

test('a semana inclui o domingo e pode atravessar o ano', () => {
  assert.deepEqual(weekRange('2027-01-03'), { start: '2026-12-28', end: '2027-01-03' })
})

test('o calendário respeita ano bissexto e navegação entre anos', () => {
  assert.deepEqual(monthRange('2028-02'), { start: '2028-02-01', end: '2028-02-29' })
  assert.equal(monthRange('2027-02').end, '2027-02-28')
  assert.equal(moveMonth('2026-12', 1), '2027-01')
  assert.equal(moveMonth('2027-01', -1), '2026-12')
})

test('formata zero, minutos fracionários e horas com minutos', () => {
  assert.equal(duration(0), '0 min')
  assert.equal(duration(15.5), '15,5 min')
  assert.equal(duration(65), '1h05')
  assert.equal(duration(1440), '24h')
})
