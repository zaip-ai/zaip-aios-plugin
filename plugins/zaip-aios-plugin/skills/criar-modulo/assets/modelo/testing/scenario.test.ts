import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import type { ViewState } from '../index.js'
import { createApi } from '../backend/api.js'
import { View } from '../frontend/View.js'
import { fake } from './fake.js'

test('falha ao verificar permissão não consulta dados', async () => {
  let reads = 0
  const api = createApi({
    allowed: async () => { throw Error('falha simulada') },
    list: async () => { reads++; return [] }
  })
  const result = await api.request('/items')
  assert.equal(result.status, 503)
  assert.deepEqual(await result.json(), { status: 'error' })
  assert.equal(reads, 0)
})

for (const [mode, code, text] of [
  ['ok', 200, 'Item fictício'], ['empty', 200, 'Sem itens'],
  ['denied', 403, 'Acesso negado'], ['error', 503, 'Tente novamente']
] as const) {
  test(mode, async () => {
    const source = fake(mode)
    let calls = 0
    const api = createApi({ ...source, list: async () => { calls++; return source.list() } })
    const res = await api.request('/items')
    assert.equal(res.status, code)
    assert.equal(calls, mode === 'denied' ? 0 : 1)
    const state: ViewState = await res.json()
    if (mode === 'ok') assert.deepEqual(state, { status: 'ok', items: [{ id: 'a', label: 'Item fictício' }] })
    const html = renderToStaticMarkup(createElement(View, { state }))
    assert.ok(html.includes(text))
    assert.ok(!html.includes('falha simulada'))
  })
}
