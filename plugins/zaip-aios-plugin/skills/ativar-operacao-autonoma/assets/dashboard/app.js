const pages=()=>t(['Visão Geral','Tarefas','Rastreabilidade','Memórias','Agentes','Rotinas','Ações','Decisões','Metas','Campanhas','Financeiro','Governança','Contexto','Desempenho','Pendências'],
 ['Overview','Tasks','Traceability','Records','Agents','Routines','Actions','Decisions','Goals','Campaigns','Finance','Governance','Context','Performance','Pending'])
const glyphs=['overview','board','trace','brain','people','clock','actions','decision','goal','campaign','money','guard','folder','bars','pending']
// Local SVG flags render on Windows even when the emoji font has no country flags.
function flag(parent,lang){
 const us=lang==='en-US'
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
 svg.setAttribute('viewBox','0 0 30 22');svg.setAttribute('aria-hidden','true');svg.setAttribute('class','flag')
 function shape(tag,fill,attrs){
  const part=document.createElementNS(svg.namespaceURI,tag)
  part.setAttribute('fill',fill)
  for(const [k,v] of Object.entries(attrs))part.setAttribute(k,v)
  svg.append(part)
 }
 const rect=(fill,width,height,y=0)=>shape('rect',fill,{width,height,y})
 rect(us?'#fff':'#13964b',30,22)
 if(us){
  for(let i=0;i<13;i+=2)rect('#c82d42',30,22/13,i*22/13)
  rect('#244582',14,7*22/13)
  for(let y=0;y<5;y++)for(let x=0;x<5;x++)shape('circle','#fff',{cx:1.5+2.6*x+y%2,cy:1.4+y*2.25,r:.61})
 }else{
  shape('path','#ffdc36',{d:'M2 11 15 2 28 11 15 20Z'})
  shape('circle','#18499d',{cx:15,cy:11,r:5.4})
  shape('path','white',{d:'M9.7 10Q15 9 20 13L19.5 14Q15 10.4 9.6 11Z'})
 }
 parent.prepend(svg)
}
const narrow=matchMedia('(max-width: 820px)')
let drawer=false
function sidebar(){
 const rail=$('rail'),closed=narrow.matches?!drawer:!!pref.compact
 document.body.classList.toggle('collapsed',closed)
 rail.setAttribute('aria-expanded',String(!closed))
 rail.title=rail.ariaLabel=closed?t('Expandir menu','Expand menu'):t('Recolher menu','Collapse menu')
}
icon($('rail'),'sidebar',15)
$('rail').onclick=()=>{
 if(narrow.matches)drawer=!drawer
 else{pref.compact=!pref.compact;save()}
 sidebar()
}
narrow.addEventListener('change',()=>{drawer=false;sidebar()})
function go(i,scope=''){
 drawer=false
 Object.assign(state,{tab:i,scope,q:'',stage:'',type:'',mem:'',folder:''})
 render()
 const active=document.querySelector('nav button[aria-current]')
 active.scrollIntoView({block:'nearest',inline:'nearest'})
 window.scrollTo(0,0)
}
function header(keepDates=false){
 document.documentElement.lang=locale();sidebar()
 const repo=$('repo');repo.replaceChildren()
 const repoBadge=el(repo,P.repo?'a':'span')
 if(P.repo){repoBadge.href='https://github.com/'+P.repo;repoBadge.target='_blank';repoBadge.rel='noopener noreferrer';icon(repoBadge,'github',14)}
 el(repoBadge,'b','',P.repo||P.folder)
 $('stamp').textContent=t('Última atualização ','Last update ')+stamp()
 const bar=$('toolbar');bar.replaceChildren()
 const find=btn(bar,'',globalSearch,'','search')
 find.title=find.ariaLabel=t('Busca global','Global search')+' (Ctrl+K)'
 const refresh=btn(bar,'',()=>{saveState();location.reload()},'','refresh')
 refresh.title=refresh.ariaLabel=t('Atualizar','Refresh')
 btn(bar,t('Filtros','Filters'),()=>menu('filter'),state.period==='all'?'':'active','filter')
 const lang=btn(bar,en()?'EN':'PT-BR',()=>menu('language'))
 flag(lang,locale())
 icon(lang,'down',14)
 const guideButton=btn(bar,'',()=>help(),'','book')
 guideButton.title=guideButton.ariaLabel=t('Abrir central de ajuda','Open help center')
 const gear=btn(bar,'',()=>menu('settings'),'','settings');gear.title=gear.ariaLabel=t('Configurações','Settings')
 const {list,report,goal,valid:active}=focusReport()
 const buttons=$('context').querySelector('.topFilter')
 if(!keepDates)buttons.replaceChildren()
 const goals=buttons.querySelector('.topGoals')||box(buttons,'topGoals')
 goals.replaceChildren()
 if(active.length>1)pick(filterField(goals,t('Meta','Goal')),Object.fromEntries(active.map(g=>[g.id,g.example?money(g.target,g.unit,true)+' · '+g.duration+t(' dias',' days'):g.id])),goal?.id||'',x=>{state.goal=x;state.campaign='';render()},t('Meta','Goal'))
 if(list.length>1)pick(goals,Object.fromEntries(list.map(([k,r])=>[k,r.campaign+' · '+r.account])),list.find(([,r])=>r===report)?.[0],x=>{state.campaign=x;render()},t('Campanha','Campaign'))
 if(keepDates||[6,7,12].includes(state.tab))return // Período junto à busca nessas abas.
 const {start,end,period}=periodFields(buttons,control=>{
  if(control===period&&period.value==='custom'){
   period.value=state.period
   hideMenu();menu('filter');$('menu').querySelector('select').value='custom'
   return
  }
  hideMenu()
  const error=periodError(period.value,start.value,end.value)
  warning.textContent=error
  for(const input of [start,end])input.setAttribute('aria-invalid',String(!!error))
  if(error){
   if($('exportCsv'))$('exportCsv').disabled=true
   return
  }
  Object.assign(state,{period:period.value,start:start.value,end:end.value})
  // Keep the native calendar and keyboard selection intact while updating the results.
  render(true)
 },true)
 period.id='period'
 const warning=el(buttons,'small','periodWarning')
 warning.id='rangeWarning';warning.setAttribute('role','status')
 for(const input of [start,end])input.setAttribute('aria-describedby',warning.id)
}
function render(keepDates=false){
 range=dates(state.period)
 header(keepDates)
 const notice=$('notice');notice.replaceChildren()
 const messages=[...P.warnings]
 if(currency()!==d.currency){
  messages.push(rate()?('1 '+d.currency+' ≈ '+fmt(rate())+' '+currency()+' · '+t('Cotação manual','Manual rate')+' · '+dt(pref.asOf,true)):
  t('Sem cotação. Valores na moeda original.','Rate missing. Showing original currency.'))
 }
 if(messages.length)notice.textContent=messages.join(' · ')
 metrics()
 const nav=$('sidebar')
 nav.replaceChildren()
 // Keep saved page IDs and governance shortcuts stable.
 const names=pages()
 for(const i of [0,1,2,3,12,14,4,13,5,6,7,8,9,10,11]){
  const title=names[i]
  const b=btn(nav,title,()=>go(i),'',glyphs[i]);b.ariaLabel=b.title=title
  if(state.tab===i)b.setAttribute('aria-current','page')
  if(i===11)b.id='controls'
  if(i===4||i===8)b.classList.add('groupStart')
 }
 $('title').textContent=names[state.tab]
 $('tools').replaceChildren();v.replaceChildren()
 ;[overview,()=>board(),()=>board(true),()=>logPage(3),team,()=>routineList(v,visibleRoutines()),()=>logPage(6),()=>logPage(7),goals,()=>finance(true),()=>finance(false),governance,contextPage,performancePage,pendingPage][state.tab]()
 const foot=$('foot');foot.replaceChildren()
 if(s.authority)small(foot,t('Executor ','Executor ')+dt(s.as_of,true))
 text(foot,t('Dados locais · Registros da operação. Confira agendamentos no Codex e confirmações nos canais.','Local data · Operation records. Check schedules in Codex and confirmations in each channel.'))
 if(state.tab===1||state.tab===2)small(foot,t('Filtro pela última movimentação da tarefa ou edição do documento.','Filtered by latest task transition or document edit.'))
}
function hideMenu(){const p=$('menu');p.hidden=true;p.dataset.kind='';p.replaceChildren()}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#menu,#toolbar,#period'))hideMenu();if(drawer&&!e.target.closest('#rail,nav')){drawer=false;sidebar()}})
document.addEventListener('keydown',e=>{if(e.key==='Escape'){hideMenu();drawer=false;sidebar()}})
render()
updateStartup(bootProgress.max,bootText('Painel pronto','Dashboard ready'))
if(matchMedia('(prefers-reduced-motion: reduce)').matches)loader.remove()
else{
 loader.classList.add('ready')
 loader.setAttribute('aria-hidden','true')
 loader.addEventListener('animationend',e=>{if(e.target===loader)loader.remove()})
 setTimeout(()=>loader.remove(),400)
}
const revision=rev
let sheet,checking=false
function poll(){
 if(document.hidden||checking)return
 const sync=$('sync')
 if(s.authority&&!isFresh()){
  sync.textContent=t('Leitura do executor vencida','Executor reading expired')
  if(state.tab===11)v.querySelectorAll('button:not(.receiptList button)').forEach(b=>b.disabled=true)
 }
 checking=true
 const link=el(null,'link')
 link.rel='stylesheet';link.href=cachePath+'revision.css?v='+Date.now()
 link.onerror=()=>{link.remove();checking=false;sync.textContent=t('Não foi possível atualizar','Refresh failed')}
 link.onload=()=>{
  sheet?.remove();sheet=link;checking=false
  const next=getComputedStyle(document.documentElement).getPropertyValue('--zaip-revision').trim()
  if(!/^r[a-f0-9]{64}$/.test(next))return link.onerror()
  if(document.querySelector('dialog[open]')||!$('menu').hidden||document.activeElement.matches('input,textarea,select')){
   if(next!==revision)sync.textContent=t('Atualização pendente','Refresh pending')
   return
  }
  if(next!==revision){saveState();location.reload();return}
  if(!s.authority||isFresh())sync.textContent=''
  if(dates(state.period).join()!==range.join())render()
 }
 document.head.append(link)
}
setInterval(poll,10000);document.addEventListener('visibilitychange',poll);poll()
