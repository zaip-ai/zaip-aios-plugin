function help(){
 const {body}=popup(t('Central de ajuda','Help center'),t('Documentação local · ZAIP-AIOS','Local documentation · ZAIP-AIOS'))
 const docs=[
 [t('Primeiros passos','Getting started'),t('Abra o arquivo ZAIP-AIOS Dashboard.html na raiz. Peça ao Codex para registrar uma tarefa com um resultado esperado. Em Tarefas, acompanhe o cartão no Kanban ou na lista.','Open ZAIP-AIOS Dashboard.html at the project root. Ask Codex to record a task with an expected outcome. In Tasks, follow the card on the Kanban board or in the list.'),t('O navegador verifica os arquivos locais a cada 10 segundos. Para documentos alterados à mão, execute na raiz do projeto','The browser checks local files every 10 seconds. For manual document edits run this in the project root'),'python -B .agents/tools/dashboard.py'],
 [t('Metas e receita','Goals and revenue'),t('Defina indicador, valor, prazo, fonte e responsável no Codex. O painel destaca uma meta vigente de receita reconhecida. Se houver várias campanhas, escolha uma para evitar contar vendas em duplicidade.','Define a metric, target, deadline, source and owner in Codex. The panel highlights an active recognized revenue goal. Select one campaign to avoid counting sales twice.'),t('Na visão geral, selecione o título do gráfico para alternar entre entregas e receita ou entre memórias, canais e produtos. Clique na legenda, na fatia ou na barra para abrir os registros. A meta vale para o ciclo inteiro. O realizado considera o último fechamento validado de cada dia no período. Um traço indica que não há valor disponível. Uma cotação manual altera somente a visualização.','Use chart titles to switch between deliveries and revenue or between records, channels and products. Click a legend, slice or bar for details. The goal covers the full cycle. Actuals use the latest validated closing per day in the period. A dash indicates missing data. A manual exchange rate changes only the display.')],
 [t('Tarefas e rastreabilidade','Tasks and traceability'),t('PRD descreve o objetivo, SPEC detalha o plano e uma tarefa registra a execução. Clique no cartão para abrir os documentos vinculados. As seis etapas distinguem registros, verificações e provas.','A PRD describes the goal, a spec details the plan and a task records execution. Open a card to navigate linked documents. The six stages separate records, checks and evidence.'),t('Os filtros usam a última movimentação de cada tarefa e a modificação de cada documento. Ao abrir um cartão, você sempre vê o histórico completo registrado, inclusive fora do período.','Filters use the last task transition and document modification. A card always shows the recorded history, even outside the selected dates.')],
 [t('Memórias e conversas','Records and conversations'),t('O painel reúne resumos de decisões, entregas e análises. Cada conversa mostra o assunto registrado e os vínculos explícitos. Use Copiar caminho para localizar o arquivo no projeto.','The panel gathers decision, delivery and analysis summaries. Conversations show their recorded subject and explicit links. Copy a path to find the source in the project.'),'.agents/zaip-aios/guide/conversations.md'],
 [t('Contexto','Context'),t('Escolha uma área e abra as pastas. Busque pelo nome ou caminho e filtre pela última edição. Clique no arquivo para abrir o original ou copie o caminho.','Choose an area and expand its folders. Search by name or path and filter by last edit. Click a file to open the original or copy its path.'),'.agents/context/'],
 [t('Agentes e rotinas','Agents and routines'),t('Os agentes são especialistas disponíveis. Um evento registrado não confirma que alguém esteja trabalhando agora. O painel mostra os eventos recentes e as configurações de rotina. Confira o agendamento no Codex.','Agents are available specialists. A recorded event does not mean someone is currently working. The panel shows recent events and routine settings. Check schedules in Codex.'),'.agents/zaip-aios/guide/routines.md'],
 [t('Pausas e segurança','Pauses and safety'),t('Escolha o escopo em Governança. Confira a empresa e baixe o pedido. No ambiente protegido, execute python -I owner.py intervene, confira a revisão e assine. Transfira a nova leitura pelo canal autorizado e peça para atualizar o painel.','Choose the scope in Governance. Check the business and download the request. In the protected environment run python -I owner.py intervene, review the revision and sign. Transfer the new status over the authorized channel and refresh the dashboard.'),t('Uma leitura vencida bloqueia novos pedidos. Guarde a chave privada fora do projeto e do navegador. Não publique a pasta .agents/dashboard.','Expired status blocks new requests. Keep the private key outside the browser and project. Never publish .agents/dashboard.')],
 [t('Configurar projeto','Project setup'),t('Escolha o perfil e a delegação. Balanced equilibra esforço e complexidade, Economic reduz esforço e Uniform usa o mesmo padrão para os agentes. Exporte a proposta e peça ao Codex para aplicá-la após a revisão.','Choose a profile and delegation. Balanced matches effort to complexity, Economic reduces effort and Uniform uses the same profile across agents. Export the proposal and ask Codex to apply it after review.'),'.agents/zaip-aios/guide/agent-effort.md']
 ]
 const wrap=box(body,'help'),side=box(wrap,'listing'),right=box(wrap,'stack')
 let selected=0,raw=false
 function show(){
  side.replaceChildren();right.replaceChildren()
  docs.forEach(([title],i)=>btn(side,title,()=>{selected=i;show()},i===selected?'active':''))
  const [title,...paragraphs]=docs[selected],top=box(right,'row spread')
  el(top,'h2','',title)
  seg(top,{read:t('Leitura','Read'),md:'Markdown'},raw?'md':'read',k=>{raw=k==='md';show()})
  if(raw)el(right,'pre','','# '+title+'\n\n'+paragraphs.join('\n\n'))
  else for(const p of paragraphs)text(right,p,'card reading')
 }
 show()
}
function rates(){
 const {body,m}=popup(t('Câmbio de exibição','Display exchange rates'),t('Preferências deste navegador','Browser preferences'),'compact')
 text(body,t('Informe o valor de uma unidade da moeda do projeto. Use a cotação da sua fonte. Deixe em branco para exibir o valor original.','Enter the value of one project currency unit using your own rate. Leave blank to show the original amount.'))
 const fields={}
 for(const c of ['BRL','USD','EUR'].filter(x=>x!==d.currency)){
  const x=field(body,'1 '+d.currency+' → '+c,pref.rates?.[d.currency+c]);x.placeholder=t('Não definida','Not set');x.inputMode='decimal';fields[c]=x
 }
 const error=text(body,'','muted')
 btn(body,t('Salvar cotações','Save rates'),()=>{
  const r={...pref.rates}
  for(const [c,x] of Object.entries(fields)){
   const n=x.value.trim().replace(',','.')
   if(n&&(!/^\d*\.?\d+$/.test(n)||!Number.isFinite(+n)||+n<=0)){error.textContent=t('Informe uma cotação positiva.','Enter a positive rate.');return}
   if(n)r[d.currency+c]=+n;else delete r[d.currency+c]
  }
  pref.rates=r;pref.asOf=new Date().toISOString();save();m.close();render()
 },'primary')
}
function installationScore(stats,cfg){
 const c=d.checkup
 const valid=c&&c.version===cfg.version&&c.fingerprint===cfg.fingerprint&&Number.isInteger(c.score)&&
  c.score>=0&&c.score<=100&&Number.isFinite(Date.parse(c.at))
 const check=box(stats,'stat checkScore')
 const ok=valid&&c.score===100
 check.dataset.state=!valid?'empty':ok?'ok':c.failed?'failed':'pending'
 const ring=box(check,'checkRing')
 ring.style.setProperty('--fill',(valid?c.score:0)+'%')
 icon(ring,ok?'decision':'guard',20)
 const scoreLabel=box(check,'checkLabel')
 el(scoreLabel,'span','tiny',t('Check-up da instalação','Installation check'))
 const number=el(scoreLabel,'strong','',valid?c.score:'—')
 el(number,'span','','/100')
 const status=!valid?t('Ainda sem nota','Not checked yet'):ok?t('Verificada','Verified'):
  c.failed?t('Com falhas','Failed checks'):t('Parcial','Partial')
 small(scoreLabel,valid?status+' · '+dt(c.at):status)
 check.title=valid?dt(c.at,true)+' · '+c.run:t('Peça ao Codex um check-up da instalação com a nota no painel.','Ask Codex to run an installation check and save the score here.')
}

function componentReport(body,cfg){
 const c=d.checkup
 const valid=c&&c.version===cfg.version&&c.fingerprint===cfg.fingerprint
 const details=valid&&c.components
 const panel=el(body,'details','card componentReport')
 const title=t('Versões e componentes','Versions and components')
 el(panel,'summary','',title+' · Dashboard v'+publicTeam.version)
 if(publicTeam.version!==cfg.version){
  text(panel,t('A página aberta e o projeto têm versões diferentes. Reabra o atalho após atualizar.','The open page and the project have different versions. Reopen the shortcut after updating.'))
 }
 if(!details){
  text(panel,t('Peça um check-up local com a nota no painel.','Request a local installation check with the score saved to the dashboard.'),'muted')
  return
 }
 panel.open=!!c.failed
 text(panel,t('Última conferência local','Last local check')+' · '+dt(c.at,true),'muted')
 const line=(label,value)=>{const row=box(panel,'row');el(row,'strong','',label);el(row,'span','',value)}
 const version=x=>x?'v'+x:'—'
 line(t('Projeto','Project'),version(cfg.version))
 line(t('Verificador','Checker'),version(c.version))
 line(t('Catálogo de skills','Skill catalog'),version(details.catalog))
 line(t('Orquestração','Orchestration'),version(details.orchestration))
 const b=details.brain
 if(b){
  line('Brain',version(b.version)+' · '+(b.matches?t('JS e CSS conferidos','JS and CSS verified'):t('Interface divergente','Interface mismatch')))
  if(b.custom)text(panel,t('HTML personalizado preservado.','Custom HTML preserved.'),'muted')
  for(const name of ['js','css']){
   const item=b[name]
   line(name.toUpperCase(),(item.actual||'—')+(item.actual===item.expected?'':' · '+t('esperado','expected')+' '+item.expected))
   if(item.installed!==item.expected)line(name.toUpperCase()+' · dist',item.installed)
  }
  if(!b.matches)text(panel,t('Revise a página do Brain e reaplique o instalador. Preserve as personalizações.','Review the Brain page and rerun the installer. Preserve customizations.'))
 }else text(panel,t('Brain não verificado.','Brain was not checked.'))
}

function setup(){
 const cfg=P.settings
 const {body,h}=popup(t('Configuração do projeto','Project settings'),'','projectSetup')
 const info=box(h.firstElementChild,'row projectName')
 el(info,'span','',P.repo||P.folder)
 if(cfg.version)el(info,'span','versionBadge','v'+cfg.version)
 el(info,'span','mono','.agents/zaip-aios/setup.json')
 const stats=box(body,'stats')
 const localViews=box(body,'row')
 for(const name of ['Brain','Mundi']){
  const link=el(localViews,'a','',name)
  link.href='../'+name.toLowerCase()+'/index.html'
  link.target='_blank';link.rel='noopener noreferrer'
 }
 workSettings610(body,P.work610)
 installationScore(stats,cfg)
 componentReport(body,cfg)
 auditData(body)
 stat(stats,t('Agentes','Agents'),d.agents.length);stat(stats,'Squads',Object.keys(d.squads).length)
 stat(stats,t('Skills do pacote','Packaged skills'),d.skills);stat(stats,t('Python do painel','Dashboard Python'),cfg.python)
 const a=card(body,'ZAIP-AIOS',t('Revise as alterações antes de aplicar no projeto. As metas e as permissões permanecem protegidas.','Review changes before applying to the project. Goals and permissions remain protected.'))
 const f=box(a,'fields sep')
 const enabled=field(f,t('Framework ativo','Framework enabled'),d.projectEnabled,'checkbox')
 const fast=field(f,t('Permitir Fast pelo chat (não ativa)','Allow Fast via chat (does not activate it)'),cfg['allow-fast-mode-via-chat']===true,'checkbox')
 const routeLabel=el(f,'label','',t('Orquestração','Orchestration'))
 const route=pick(routeLabel,{Direct:'Direct',Executive:'Executive',Hierarchical:'Hierarchical'},cfg.orchestration||'Executive',()=>{},t('Orquestração','Orchestration'))
 const delegate=field(f,t('Delegação permitida','Allow delegation'),cfg.delegate,'checkbox')
 const label=el(f,'label','',t('Perfil','Profile'))
 const profile=pick(label,{Balanced:'Balanced',Economic:'Economic',Uniform:'Uniform'},cfg.profile,()=>{},t('Perfil','Profile'))
 const names={
  'strategy.md':t('Estratégia de marketing','Marketing strategy'),
  'playbook.md':t('Manual de vendas','Sales playbook'),
  'brandbook.md':t('Identidade da marca','Brand guidelines'),
  'software-architecture.md':t('Arquitetura do sistema','System architecture'),
  'goals.json':t('Metas aprovadas','Approved goals'),
  'project-plugins.md':t('Plugins da equipe','Team plugins'),
  'autonomy-policy.json':t('Permissões da operação','Operation permissions'),
  'ceo-mandate.md':t('Mandato do CEO','CEO mandate'),
  'README.md':t('Guia do projeto','Project guide'),
  'stack.md':t('Guia de tecnologias','Technology guide')
 }
 const files=Object.entries(P.documents||{}),foundCount=files.filter(([,found])=>found).length
 const docs=card(body,t('Arquivos do projeto','Project files'),foundCount+' / '+files.length+t(' localizados nos caminhos padrão. Ausências podem ser opcionais.',' found at default paths. Missing files may be optional.'))
 const list=box(docs,'fileList sep')
 for(const [name,found] of files.sort((a,b)=>Number(b[1])-Number(a[1]))){
  const row=box(list,'fileRow')
  icon(row,'book',17)
  const info=box(row,'')
  el(info,'b','',names[name.split('/').pop()]||name)
  el(info,'div','mono','.agents/'+name)
  badge(row,found?t('Encontrado','Found'):t('Ausente','Missing'),found?'#41d7ad':'#9aaec7')
 }
 const versions=card(body,t('Versões declaradas no projeto','Declared project versions'))
 const g=box(versions,'row sep')
 for(const [name,ver] of Object.entries(cfg.versions))badge(g,name+' · '+ver)
 if(!g.children.length)text(g,t('Sem versões nos arquivos consultados. Você pode registrar as tecnologias abaixo.','No versions in the checked files. Add technologies below.'),'muted')
 const stack=card(body,t('Stack e linguagens','Technology stack'),t('Registre as tecnologias usadas pela equipe. Não inclua credenciais.','Record your team’s technologies. Do not enter credentials.'))
 const lines=box(stack,'stack sep')
 function addRow(values){
  const row=box(lines,'fields')
  ;[t('Função','Role'),t('Tecnologia','Technology'),t('Versão','Version'),t('Pacote ou serviço','Package or service')].forEach((k,i)=>field(row,k,values[i]).maxLength=140)
  btn(row,t('Remover','Remove'),()=>row.remove())
 }
 for(const row of cfg.stack||[])addRow(row)
 btn(stack,t('Adicionar tecnologia','Add technology'),()=>addRow([]))
 const saveBar=box(body,'card saveBar'),status=text(saveBar,t('Salve uma proposta e peça ao Codex para aplicá-la nesta pasta. O instalador valida os campos e recusa propostas desatualizadas.','Save a proposal, then ask Codex to apply it in this folder. The installer validates inputs and rejects stale proposals.'),'muted')
 const b=btn(saveBar,t('Salvar proposta de configuração','Save configuration proposal'),()=>{
  const rows=[...lines.children].map(x=>[...x.querySelectorAll('input')].map(i=>i.value.trim()))
  if(rows.length>32||rows.some(([k,v])=>!k||!v)){status.textContent=t('Preencha função e tecnologia em até 32 linhas.','Enter a role and technology for up to 32 rows.');return}
  jsonFile('zaip-setup.json',{fingerprint:cfg.fingerprint,enabled:enabled.checked,delegate:delegate.checked,'allow-fast-mode-via-chat':fast.checked,orchestration:route.value,profile:profile.value,stack:rows})
  status.textContent=t('Proposta gerada. Revise o arquivo e peça “Aplique o zaip-setup.json no projeto”. Nada foi alterado ainda.','Proposal generated. Review the file and ask “Apply zaip-setup.json to this project”. Nothing has changed yet.')
 },'primary','download')
 if(!cfg.profile||cfg.stack===null){b.disabled=true;status.textContent=t('Confira a configuração local antes de exportar.','Review local settings before exporting.')}
}
function menu(kind){
 const container=$('menu')
 const hide=()=>{container.hidden=true;container.dataset.kind='';container.replaceChildren()}
 if(container.dataset.kind===kind){hide();return}
 hide();container.hidden=false;container.dataset.kind=kind
 const p=box(container,'pop'+(kind==='filter'?' wide':''))
 if(kind==='language'){
  for(const [lang,label] of [['pt-BR','Português do Brasil'],['en-US','English']]){
   const b=btn(p,label,()=>{pref.lang=lang;save();hide();render()},locale()===lang?'active':'')
   flag(b,lang);if(locale()===lang)icon(b,'decision')
  }
 }else if(kind==='settings'){
  const l=el(p,'label','',t('Moeda','Currency'))
  pick(l,{BRL:t('BRL · Real brasileiro','BRL · Brazilian real'),USD:t('USD · Dólar americano','USD · US dollar'),EUR:'EUR · Euro'},currency(),x=>{pref.currency=x;save();hide();render();if(!rate())rates()},t('Moeda','Currency'))
  btn(p,t('Configurar câmbio','Exchange rates'),()=>{hide();rates()},'','money')
  btn(p,t('Reconstruir dados locais','Rebuild local data'),()=>{
   hide()
   const {body}=popup(t('Dados locais','Local data'),'','compact')
   recoveryScreen(body)
  },'','refresh')
  btn(p,t('Central de ajuda','Help center'),()=>{hide();help()},'','book')
  btn(p,t('Configurar projeto','Project settings'),()=>{hide();setup()},'','settings')
 }else{
  el(p,'h2','',t('Filtrar dashboard','Filter dashboard'))
  const g=box(p,'fields')
  const {start,end,period}=periodFields(g)
  const error=small(p,t('Aplicado a registros datados e fechamentos. As metas e os estados atuais permanecem visíveis.','Filters dated records and closings. Goals and current statuses stay visible.'))
  const controls=box(p,'row spread')
  btn(controls,t('Limpar filtros','Clear filters'),()=>{Object.assign(state,{period:'all',start:'',end:'',q:'',type:'',stage:'',area:'',mem:'',folder:'',campaign:'',goal:''});hide();render()})
  btn(controls,t('Aplicar filtros','Apply filters'),()=>{
   const message=periodError(period.value,start.value,end.value)
   if(message){error.textContent=message;return}
   Object.assign(state,{period:period.value,start:start.value,end:end.value});hide();render()
  },'primary')
 }
}
