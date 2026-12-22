import { Hono } from 'hono'
import type { Source } from '../contracts/public.js'
import { visible } from '../domain/visible.js'

export function createApi(source: Source) {
  return new Hono().get('/items', async c => {
    try {
      if (!await source.allowed()) return c.json({ status: 'denied' }, 403)
      return c.json({ status: 'ok', items: visible(await source.list()) })
    } catch {
      return c.json({ status: 'error' }, 503)
    }
  })
}
