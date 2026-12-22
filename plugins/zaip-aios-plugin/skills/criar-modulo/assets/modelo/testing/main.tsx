import { createRoot } from 'react-dom/client'
import { useEffect, useState } from 'react'
import type { ViewState } from '../index.js'
import { createApi } from '../backend/api.js'
import { View } from '../frontend/View.js'
import { fake, type Mode } from './fake.js'

function Demo() {
  const [mode, choose] = useState<Mode>('ok')
  const [state, show] = useState<ViewState>()
  useEffect(() => {
    let current = true
    async function load() {
      const res = await createApi(fake(mode)).request('/items')
      const data: ViewState = await res.json()
      if (current) show(data)
    }
    show(undefined)
    load().catch(() => { if (current) show({ status: 'error' }) })
    return () => { current = false }
  }, [mode])
  return <main>
    <h1>Ensaio local de __FEATURE__</h1>
    <label>Cenário <select value={mode} onChange={e => choose(e.target.value as Mode)}>
      <option value="ok">Sucesso</option><option value="empty">Vazio</option>
      <option value="denied">Sem acesso</option><option value="error">Falha</option>
    </select></label>
    {state ? <View state={state} /> : <p>Carregando…</p>}
  </main>
}

createRoot(document.getElementById('root')!).render(<Demo />)
