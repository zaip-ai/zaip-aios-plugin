// Only a publishable key goes to the browser. Use an independently configured project for each build.
export function authClient(createClient, target, publishableKey, browserOrigin) {
  if (browserOrigin !== target.site_url || !publishableKey || publishableKey.startsWith('sb_secret_')) {
    throw new Error('Origem ou chave pública incompatível com o ambiente');
  }
  if (!publishableKey.startsWith('sb_publishable_')) {
    let role;
    try { role = JSON.parse(atob(publishableKey.split('.')[1].replaceAll('-', '+').replaceAll('_', '/'))); } catch {}
    if (role?.role !== 'anon' || role?.ref !== target.project_ref) throw new Error('Use uma chave pública deste projeto');
  }
  const client = createClient(target.url, publishableKey, {auth:{flowType:'pkce'}});
  return {
    login: (email,password) => client.auth.signInWithPassword({email,password}),
    recover: email => client.auth.resetPasswordForEmail(email, {redirectTo:target.site_url+'/auth/recovery'}),
    finishCallback: code => client.auth.exchangeCodeForSession(code),
    updatePassword: password => client.auth.updateUser({password})
  };
}

export async function listItems(target, publishableKey, sessionToken, transport=fetch) {
  const endpoint = new URL('/rest/v1/stack_example_items?select=id,account_id,title', target.url);
  const response = await transport(endpoint, {redirect:'error', headers:{apikey:publishableKey, Authorization:'Bearer '+sessionToken}});
  if (!response.ok) throw new Error('Consulta recusada: '+response.status);
  return response.json();
}
