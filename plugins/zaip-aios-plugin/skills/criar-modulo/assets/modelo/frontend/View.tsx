import type { ViewState } from '../contracts/public.js'

export function View({ state }: { state: ViewState }) {
  if (state.status === 'denied') return <p role="alert">Acesso negado</p>
  if (state.status === 'error') return <p role="alert">Tente novamente</p>
  if (state.status !== 'ok' || !state.items.length) return <p>Sem itens</p>
  return <ul>{state.items.map(item => <li key={item.id}>{item.label}</li>)}</ul>
}
