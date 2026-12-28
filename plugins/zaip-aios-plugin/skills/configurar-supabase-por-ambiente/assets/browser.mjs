import { createClient } from '@supabase/supabase-js';
import { authClient, listItems } from './client.mjs';
import { target, publishableKey } from './build-config.mjs';

if (location.origin !== target.site_url) throw new Error('Origem não autorizada para este ambiente.');
const form = document.querySelector('form');
const output = document.querySelector('output');
const client = createClient(target.url, publishableKey, {auth:{flowType:'pkce',detectSessionInUrl:false}});
const auth = authClient(() => client, target, publishableKey, location.origin);
let session;
const recovery = location.pathname === '/auth/recovery';
if (location.pathname === '/auth/callback' || recovery) {
  const code = new URL(location.href).searchParams.get('code');
  history.replaceState(null, '', location.pathname);
  if (code) {
    const result = await auth.finishCallback(code);
    session = result.data?.session;
    output.textContent = result.error ? 'O link expirou ou pertence a outro navegador.' :
      (recovery ? 'Informe sua nova senha.' : 'Sessão confirmada.');
  }
} else {
  session = (await client.auth.getSession()).data.session;
}
form.addEventListener('submit', async event => {
  event.preventDefault();
  const action = event.submitter?.value;
  try {
    let result;
    if (action === 'recover') result = await auth.recover(form.elements.email.value);
    else if (action === 'update') {
      if (!recovery || !session) throw new Error();
      result = await auth.updatePassword(form.elements.password.value);
    } else if (action === 'list') {
      if (!session) throw new Error();
      const rows = await listItems(target,publishableKey,session.access_token);
      output.textContent = rows.map(row => row.title).join('\n') || 'Nenhum item desta conta.';
      return;
    } else if (action === 'logout') {
      result = await client.auth.signOut();
      session = null;
    } else result = await auth.login(form.elements.email.value,form.elements.password.value);
    if (result.error) throw new Error();
    session = result.data?.session || session;
    output.textContent = action === 'recover' ? 'Confira o email no navegador que iniciou o pedido.' : 'Operação concluída.';
  } catch { output.textContent = 'Operação recusada ou serviço indisponível.'; }
});
