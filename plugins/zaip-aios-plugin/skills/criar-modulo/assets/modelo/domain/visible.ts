import type { Item } from '../contracts/public.js'

export function visible(items: Item[]): Item[] {
  return items.filter(item => item.label.trim().length > 0)
}
