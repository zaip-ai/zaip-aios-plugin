import type { Source } from '../contracts/public.js'

export type Mode = 'ok' | 'empty' | 'denied' | 'error'
export function fake(mode: Mode): Source {
  return {
    allowed: async () => mode !== 'denied',
    list: async () => {
      if (mode === 'error') throw new Error('falha simulada')
      if (mode === 'empty') return []
      return [{ id: 'a', label: 'Item fictício' }, { id: 'b', label: '' }]
    }
  }
}
