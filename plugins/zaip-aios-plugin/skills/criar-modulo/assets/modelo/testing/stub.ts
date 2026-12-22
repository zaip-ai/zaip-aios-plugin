// Substituto para ensaiar a interface sem implementar o backend do produto.
import { Hono } from 'hono'
import type { Source } from '../contracts/public.js'

export function createApi(source: Source) {
  return new Hono().get('/items', async c => {
    try {
      if (!await source.allowed()) return c.json({ status: 'denied' }, 403)
      const items = await source.list()
      return c.json({ status: 'ok', items: items.slice(0, 1) })
    } catch {
      return c.json({ status: 'error' }, 503)
    }
  })
}
