// src/api/conversations.test.js
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { setAccessToken, setUnauthorizedHandler } from './client'
import { sendTurn } from './conversations'

const reply = (status, body) => ({
  ok: status >= 200 && status < 300,
  status,
  json: vi.fn(() => Promise.resolve(body)),
})

beforeEach(() => {
  setAccessToken(null)
  setUnauthorizedHandler(null)
  vi.stubGlobal('document', { cookie: '' })
})

afterEach(() => {
  vi.unstubAllGlobals()
})

async function sentBody(source, history, level) {
  const fetchMock = vi.fn().mockResolvedValueOnce(reply(200, {}))
  vi.stubGlobal('fetch', fetchMock)
  await sendTurn(source, history, level)
  const [url, init] = fetchMock.mock.calls[0]
  expect(String(url).endsWith('/conversations/turn')).toBe(true)
  expect(init.method).toBe('POST')
  return JSON.parse(init.body)
}

describe('sendTurn', () => {
  it('sends scenario_id and no custom key for a catalogue scenario', async () => {
    const body = await sentBody({ scenarioId: 'cafe_waiter' }, [], 'B1')
    expect(body).toEqual({ scenario_id: 'cafe_waiter', history: [], level: 'B1' })
    expect('custom' in body).toBe(false)
  })

  it('sends custom and no scenario_id key for a custom conversation', async () => {
    const custom = { situation: 'Shopping', formality: 'du', partner_role: null, user_role: null }
    const body = await sentBody({ custom }, [], 'C1')
    expect(body).toEqual({ custom, history: [], level: 'C1' })
    expect('scenario_id' in body).toBe(false)
  })

  it('sends the history as given', async () => {
    const history = [{ role: 'user', text: 'Hallo' }]
    const body = await sentBody({ scenarioId: 'cafe_waiter' }, history, 'B1')
    expect(body.history).toEqual(history)
  })

  it('sends no level key when none is given, so the server default applies', async () => {
    const body = await sentBody({ scenarioId: 'cafe_waiter' }, [])
    expect('level' in body).toBe(false)
  })

  it('returns the parsed JSON from the server', async () => {
    const payload = { partner_reply: 'Hallo', correction: null, chips: [] }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValueOnce(reply(200, payload)))
    expect(await sendTurn({ scenarioId: 'cafe_waiter' }, [], 'B1')).toEqual(payload)
  })
})
