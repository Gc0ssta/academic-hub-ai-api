import assert from 'node:assert/strict'
import test from 'node:test'
import { loadAvailability, removeException, saveException, saveWeek } from '../src/api.ts'

const signal = new AbortController().signal

test('404 da rotina abre cadastro e 503 sinaliza erro de banco', async t => {
  const request = t.mock.method(globalThis, 'fetch', async () => new Response(null, { status: 404 }))
  assert.equal(await loadAvailability('2026-12', '2026-12-29', signal), null)
  assert.equal(request.mock.callCount(), 1)
  request.mock.mockImplementation(async () => new Response(null, { status: 503 }))
  await assert.rejects(loadAvailability('2026-12', '2026-12-29', signal), /Banco indisponível/)
})

test('sete zeros são uma rotina válida e os períodos são consultados no servidor', async t => {
  const urls: string[] = []
  t.mock.method(globalThis, 'fetch', async (url: string) => {
    urls.push(url)
    if (url.endsWith('/weekly')) {
      return Response.json({ days: Array.from({ length: 7 }, (_, weekday) => ({ weekday, minutes: 0 })) })
    }
    return Response.json([{ date: '2026-12-29', minutes: 45 }])
  })
  const result = await loadAvailability('2026-12', '2026-12-29', signal)
  assert.deepEqual(result?.week, [0, 0, 0, 0, 0, 0, 0])
  assert.equal(result?.currentWeek[0].minutes, 45)
  assert.ok(urls.includes('/availability?start=2026-12-01&end=2026-12-31'))
  assert.ok(urls.includes('/availability?start=2026-12-28&end=2027-01-03'))
})

test('envia os sete dias juntos e distingue salvar zero de excluir a exceção', async t => {
  const calls: unknown[] = []
  t.mock.method(globalThis, 'fetch', async (url: string, options: RequestInit) => {
    calls.push([url, options.method, options.body ? JSON.parse(String(options.body)) : null])
    return new Response(null, { status: options.method === 'DELETE' ? 204 : 200 })
  })
  const week = [90, 0, 120, 0, 15.5, 0, 60]
  await saveWeek(week)
  await saveException({ date: '2026-12-28', minutes: 0 })
  await removeException('2026-12-28')
  assert.deepEqual(calls, [
    ['/availability/weekly', 'PUT', { days: week.map((minutes, weekday) => ({ weekday, minutes })) }],
    ['/availability/exceptions/2026-12-28', 'PUT', { minutes: 0 }],
    ['/availability/exceptions/2026-12-28', 'DELETE', null],
  ])
})
