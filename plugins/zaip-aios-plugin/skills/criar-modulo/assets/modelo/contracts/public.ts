export type Item = Readonly<{ id: string; label: string }>
export type ViewState = { status: 'ok'; items: Item[] } | { status: 'denied' | 'error' }
export type Source = {
  // O adaptador interno obtém conta e identidade no servidor, antes de consultar dados.
  allowed(): Promise<boolean>
  list(): Promise<Item[]>
}
