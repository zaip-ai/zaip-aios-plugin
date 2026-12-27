// Stable IDs are part of the saved navigation state. Retired IDs stay unused.
const dashboardPages=new Map([
 [0,['Visão Geral','Overview','overview',overview]],
 [1,['Tarefas','Tasks','board',()=>board()]],
 [2,['Rastreabilidade','Traceability','trace',()=>board(true)]],
 [3,['Memórias','Records','brain',()=>logPage(3)]],
 [12,['Contexto','Context','folder',contextPage]],
 [14,['Pendências','Pending','pending',pendingPage]],
 [4,['Agentes','Agents','people',team]],
 [5,['Rotinas','Routines','clock',()=>routineList(v,visibleRoutines())]],
 [6,['Ações','Actions','actions',()=>logPage(6)]],
 [7,['Decisões','Decisions','decision',()=>logPage(7)]],
 [8,['Metas','Goals','goal',goals]],
 [9,['Campanhas','Campaigns','campaign',()=>finance(true)]],
 [10,['Financeiro','Finance','money',()=>finance(false)]],
 [11,['Governança','Governance','guard',governance]]
])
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
 refresh.title=refresh.ariaLabel=t('Recarregar cópia local','Reload local snapshot')
 const indicators630=P.work610?.indicators
 if(indicators630){
  const info=btn(bar,'',()=>explain630(indicators630,locale()),'','calendar')
  info.title=info.ariaLabel=t('Base dos indicadores','Indicator details')+' · '+indicators630.revision.slice(0,8)
  if(!indicators630.paired)info.title+=' · '+t('Confira se o Brain está atualizado','Check Brain freshness')
 }
 if(state.tab!==1||!state.work610)btn(bar,t('Filtros','Filters'),()=>menu('filter'),state.period==='all'?'':'active','filter')
 if(location.hash.startsWith('#project='))btn(bar,'← Brain',()=>window.close())
 const lang=btn(bar,en()?'EN':'PT-BR',()=>menu('language'))
 flag(lang,locale())
 icon(lang,'down',14)
 const guideButton=btn(bar,'',()=>help(),'','help')
 guideButton.title=guideButton.ariaLabel=t('Abrir central de ajuda','Open help center')
 const gear=btn(bar,'',()=>menu('settings'),'','settings');gear.title=gear.ariaLabel=t('Configurações','Settings')
 const {list,report,goal,valid:active}=focusReport()
 const buttons=$('context').querySelector('.topFilter')
 if(!keepDates)buttons.replaceChildren()
 const goals=buttons.querySelector('.topGoals')||box(buttons,'topGoals')
 goals.replaceChildren()
 if(active.length>1)pick(filterField(goals,t('Meta','Goal')),Object.fromEntries(active.map(g=>[g.id,g.example?money(g.target,g.unit,true)+' · '+g.duration+t(' dias',' days'):g.id])),goal?.id||'',x=>{state.goal=x;state.campaign='';render()},t('Meta','Goal'))
 if(list.length>1)pick(goals,Object.fromEntries(list.map(([k,r])=>[k,r.campaign+' · '+r.account])),list.find(([,r])=>r===report)?.[0],x=>{state.campaign=x;render()},t('Campanha','Campaign'))
 if(keepDates||[3,6,7,12].includes(state.tab))return // Período junto à busca nessas abas.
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
function pageHelp(trigger){
 const topics=dashboardTopics(),index=topics.findIndex(x=>x.id===state.tab)
 if(window.zaipGuide)return window.zaipGuide(()=>help(true),trigger,{topics,index,english:en(),direct:true})
 const {label,title,parts}=topics[index]
 const {body}=popup(title,label,'reader')
 for(const [heading,copy] of parts)stat(body,heading,copy)
}
function guideLink(parent,label,cls){
 const link=btn(parent,label,e=>pageHelp(e.currentTarget),cls+' topicLink','help')
 link.setAttribute('aria-haspopup','dialog')
 return link
}
function clearDates(){
 Object.assign(state,{period:'all',start:'',end:''})
 render()
}
function pageEmpty(parent,{filtered=false,reset,period=false}={}){
 const topic=dashboardTopics().find(x=>x.id===state.tab)
 const block=box(parent,'empty pageEmpty')
 block.dataset.icon=topic.glyph
 const mark=box(block,'emptyIcon')
 icon(mark,filtered?'search':topic.glyph,28)
 const message=box(block,'emptyMessage')
 message.setAttribute('role','status')
 const heading=period?t('Nenhum registro neste período','No records in this period'):t('Nenhum resultado para estes filtros','No matches for these filters')
 el(message,'h2','',filtered?heading:topic.emptyTitle)
 const suggestion=period?t('Há registros em outras datas. Amplie o período para consultá-los.','Records are available on other dates. Widen the period to see them.'):
  t('Ajuste a busca ou limpe os filtros para voltar à lista completa.','Change your search or clear filters to see the full list.')
 el(message,'p','',filtered?suggestion:topic.description)
 const actions=box(block,'emptyActions')
 if(filtered)btn(actions,period?t('Ver todos os períodos','Show all dates'):t('Limpar filtros','Clear filters'),reset||clearDates,'primary','refresh')
 guideLink(actions,topic.title,filtered?'':'primary')
 return actions
}
function clearListFilters(){
 Object.assign(state,{q:'',mem:'',folder:'',stage:'',type:''})
 clearDates()
}


const pageHeading=box(null,'pageHeading')
$('title').before(pageHeading)
pageHeading.append($('title'))
$('context').append($('tools'))
function render(keepDates=false){
 if(!dashboardPages.has(state.tab))state.tab=0
 range=dates(state.period)
 header(keepDates)
 const notice=$('notice');notice.replaceChildren()
 const messages=[...P.warnings]
 if(currency()!==d.currency){
  messages.push(rate()?('1 '+d.currency+' ≈ '+fmt(rate())+' '+currency()+' · '+t('Cotação manual','Manual rate')+' · '+dt(pref.asOf,true)):
  t('Sem cotação. Valores na moeda original.','Rate missing. Showing original currency.'))
 }
 if(messages.length)notice.textContent=messages.join(' · ')
 if(state.tab===0)metrics()
 else $('metrics').replaceChildren()
 const nav=$('sidebar')
 nav.replaceChildren()
 for(const [i,[pt,enLabel,glyph]] of dashboardPages){
  const title=t(pt,enLabel)
  const b=btn(nav,title,()=>go(i),'',glyph);b.ariaLabel=b.title=title
  if(state.tab===i)b.setAttribute('aria-current','page')
  if(i===11)b.id='controls'
  if(i===4||i===8)b.classList.add('groupStart')
 }
 const [pt,enLabel,glyph,draw]=dashboardPages.get(state.tab)
 v.closest('main').dataset.section=glyph
 pageHeading.querySelector('.pageGuide')?.remove()
 const info=guideLink(pageHeading,t('Como usar','How to use'),'pageGuide')
 info.ariaLabel=t('Como usar '+pt,'How to use '+enLabel)
 $('title').textContent=t(pt,enLabel)
 $('context').querySelector('.jwBar')?.remove()
 $('tools').replaceChildren();v.replaceChildren()
 draw()
 if(state.tab===1){
  const exportButton=$('exportCsv')
  if(exportButton)exportButton.title=exportButton.ariaLabel=t('Exportar CSV','Export CSV')
  const journeys=v.querySelector('.jwBar')
  if(journeys)$('context').append(journeys)
 }
 const foot=$('foot');foot.replaceChildren()
 if(s.authority)small(foot,t('Executor ','Executor ')+dt(s.as_of,true))
 text(foot,t('Dados locais · Registros da operação. Confira agendamentos no Codex e confirmações nos canais.','Local data · Operation records. Check schedules in Codex and confirmations in each channel.'))
 if(state.tab===1||state.tab===2)small(foot,t('Filtro pela última movimentação da tarefa ou edição do documento.','Filtered by latest task transition or document edit.'))
}
function hideMenu(){const p=$('menu');p.hidden=true;p.dataset.kind='';p.replaceChildren()}
function modalOpen(){return !!document.querySelector('dialog[open],[data-dashboard-help]')}
document.addEventListener('pointerdown',e=>{
 if(modalOpen())return
 if(!e.target.closest('#menu,#toolbar,#period'))hideMenu()
 if(drawer&&!e.target.closest('#rail,nav')){drawer=false;sidebar()}
})
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.defaultPrevented&&!modalOpen()){hideMenu();drawer=false;sidebar()}})
render()
arrive630().catch(()=>popup(t('Busque pelo ID na origem','Search by ID in the source panel')))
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
  if(state.tab===11)updateExecutorState()
 }
 checking=true
 const link=el(null,'link')
 link.rel='stylesheet';link.href=cachePath+'revision.css?v='+Date.now()
 link.onerror=()=>{link.remove();checking=false;sync.textContent=t('Não foi possível atualizar','Refresh failed')}
 link.onload=()=>{
  sheet?.remove();sheet=link;checking=false
  const next=getComputedStyle(document.documentElement).getPropertyValue('--zaip-revision').trim()
  if(!/^r[a-f0-9]{64}$/.test(next))return link.onerror()
  if(modalOpen()||!$('menu').hidden||document.activeElement.matches('input,textarea,select')){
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
