// Search projections and dates are shared by the table, counters and the CSV.
const specIndex=new WeakMap()
async function prepareParents(rows){
 for(const model of new Set(rows.filter(r=>r.tipo==='task'&&r.spec&&r._group&&!r._group.model.format).map(r=>r._group.model))){
  if(!specIndex.has(model)){
   const map=new Map()
   for await(const x of scan(all.filter(r=>r.tipo==='spec'&&r._group?.model===model)))map.set(x.id,x.prd)
   specIndex.set(model,map)
  }
 }
}
function parentId(x){
 return x.prd||x._prd||(rowSources.has(x)?specIndex.get(rowSources.get(x))?.get(x.spec):knownSpec(x)?.prd)
}
function searchFields(x){
 if(x.tipo)return [x.id,x.title,x.owner,x.area,x.spec,parentId(x)]
 if(['journey','subjourney','choice'].includes(x.kind))return [x.id,x.title,x.text,x.owner,x.approved_by,x.area]
 if(x.path)return [x.path,x.owner]
 return [x.kind,x.text,x.task,x.chat,x.analysis_id,x.owner,x.file,x.event,x.action,x.reason,x.source,x.routine,x.proof,x.ref,x.decision,x.business_key,x.subject,x.result,x.signal,x.task_id,x.day,x.campaign,x.account]
}
function matchBatch({rows,q}){
 const mask=new Uint8Array(rows.length)
 rows.forEach((values,i)=>{
  mask[i]=values.some(x=>x!=null&&String(x).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().includes(q))
 })
 return mask
}
function thread(fn){
 let worker
 try{
  const url=URL.createObjectURL(new Blob(['onmessage=e=>{try{postMessage(('+fn.toString()+')(e.data))}catch{postMessage(null)}}'],{type:'text/javascript'}))
  try{worker=new Worker(url)}finally{URL.revokeObjectURL(url)}
 }catch{}
 return {run:data=>!worker?fn(data):new Promise(resolve=>{
  worker.onmessage=e=>resolve(e.data??fn(data))
  worker.onerror=()=>{worker.terminate();worker=null;resolve(fn(data))}
  worker.postMessage(data)
 }),close:()=>worker?.terminate()}
}
// Preserve the compact day groups. A match costs one byte per row on matching pages.
async function searchRows(rows,q,progress){
 const live=()=>progress.isConnected
 const groups=new Map(),result=[]
 q=norm(q).trim()
 // Prefix # uses the exact, case-sensitive work ID instead of scanning every page.
 if(q.startsWith('#')&&rows.some(r=>r.tipo)){
  const id=progress.dataset.id
  const models=new Set(rows.filter(r=>r.tipo&&r._group).map(r=>r._group.model))
  const direct=rows.filter(r=>r.tipo&&r.id===id)
  for(const model of models){
   const keys=new Set(rows.filter(x=>x._group?.model===model&&x.tipo).map(x=>x.tipo+':'+x._key))
   for(const x of await linked(model,new Set(['task:'+id,'spec:'+id,'prd:'+id]))){
    if(x.id===id&&keys.has(x.tipo+':'+keyOf({kind:x.tipo},x)))direct.push(x)
   }
  }
  return direct.sort(sortDate)
 }
 const words=q.match(/[a-z]{3,}/g)||[]
 await prepareParents(rows)
 for(const r of rows){
  if(!r._group){
   if(searchFields(r).some(x=>x!=null&&match(x,q)))result.push(r)
   continue
  }
  const g=r._group
  if(!groups.has(g))groups.set(g,{...g,matches:new Map(),wanted:new Map(),lo:'9999',hi:''})
  const copy=groups.get(g)
  copy.wanted.set(r._key,{...r,_group:copy,_weight:0})
  if(r.at<copy.lo)copy.lo=r.at
  if(r.at>copy.hi)copy.hi=r.at
 }
 const jobs=[]
 for(const g of groups.values())g.pages.forEach(([id,start,end],i)=>{
  if(end>g.hi||start<g.lo)return
  const terms=g.aux?.[0][i]
  if(terms!=null&&words.some(word=>!terms.includes(word)))return
  jobs.push([g,id])
 })
 progress.max=jobs.length||1
 const worker=thread(matchBatch)
 try{
  for(let i=0;i<jobs.length&&live();i+=4){
   const parts=await Promise.all(jobs.slice(i,i+4).map(async([g,id])=>[g,id,await modelPage(g.model,id)]))
   for(const [g,id,batch] of parts){
    if(!live())return []
    const mask=await worker.run({rows:batch.map(searchFields),q})
    for(let j=0;j<mask.length;j++)if(mask[j]){
     const r=g.wanted.get(keyOf(g,batch[j]))
     if(r){r._weight++;g.matches.set(id,mask)}
    }
    progress.value++
   }
  }
 }finally{worker.close()}
 for(const g of groups.values())for(const r of g.wanted.values())if(r._weight)result.push(r)
 return result.sort(sortDate)
}
function filtered(host,rows,q,draw){
 if(!q.trim())return draw(rows)
 const bar=el(host,'progress')
 bar.dataset.id=q.trim().slice(1)
 bar.ariaLabel=t('Buscando no período','Searching period')
 setTimeout(async()=>{
  if(!bar.isConnected)return
  try{
   const found=await searchRows(rows,q,bar)
   if(bar.isConnected){bar.remove();draw(found)}
  }catch{if(bar.isConnected)pageError(host,()=>{host.replaceChildren();filtered(host,rows,q,draw)})}
 },180)
}
function globalSearch(){
 if(document.querySelector('dialog[open]'))return
 const {body}=popup(t('Busca global','Global search'),periodLabels()[state.period],'reader')
 const q=el(body,'input')
 q.type='search';q.ariaLabel=q.placeholder=t('Nome, #ID exato, agente, rotina ou arquivo','Name, exact #ID, agent, routine or file')
 const list=box(body,'listing')
 q.oninput=()=>{
  list.replaceChildren()
  if(!q.value.trim())return
  for(const r of visibleRoutines().filter(r=>match([r.id,r.owner,r.schedule],q.value)))btn(list,r.id,()=>{const {body}=popup(r.id,r.owner);routineList(body,[r])},'','clock')
  for(const x of d.team.filter(x=>match([x.name,x.title,d.squads[x.squad]],q.value)))btn(list,x.name,()=>agentProfile(x),'','people')
  const rows=[...matchRows(all),...records(),...events(),...matchRows(d.receipts),...matchRows(P.context.files)]
  const view=box(list,'stack')
  filtered(view,rows,q.value,found=>{
   small(view,fmt(weight(found))+t(' registros',' records'))
   if(found.length)paged(view,found,25,(host,batch)=>{
    for(const x of batch){
     if(x.tipo)taskLink(host,x)
     else if(x.path)fileRow(host,x)
     else if(x.updated&&!x.kind)link(host,x.routine,x.event,()=>receiptView(x))
     else feed(host,[x])
    }
   })
  })
 }
 q.focus()
}
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&document.querySelector('dialog[open]')){
  e.preventDefault()
  if(!e.repeat)dismissPopup(document.querySelector('dialog[open]'))
 }else if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){
  e.preventDefault()
  const modal=document.querySelector('dialog[open]')
  if(!modal || modal.trail)globalSearch()
 }
},true)

function digestStats(rows,kind){
 const counts=new Map()
 for(const x of rows){
  const key=JSON.stringify([x._day,x.owner||'—'])
  if(!counts.has(key))counts.set(key,[x._day,x.owner||'—',0,0,0,0,0,0,0,0])
  const c=counts.get(key);c[2]++
  if(kind!=='task')continue
  const attempts=x.attempts||[]
  c[3]+=Number(x.coluna==='Concluído')
  c[4]+=Number(x.coluna==='Bloqueado')
  c[5]+=attempts.length
  c[6]+=Number(attempts.length>1)
  c[7]+=Number(attempts.some(a=>Object.keys(a.proof||{}).length))
  for(const a of attempts){
   if(!a.fim||!a.inicio)continue
   const ms=Date.parse(a.fim)-Date.parse(a.inicio)
   if(ms>=0){c[8]+=Math.round(ms/1000);c[9]++}
  }
 }
 return [...counts.values()]
}
function pendingPage(){
 const panel=box(v,'card stack')
 const ts=visibleTasks(),notDone=ts.filter(x=>!['Concluído','Cancelado'].includes(x.coluna))
 el(panel,'h2','',t('Fila atual','Current queue'))
 small(panel,t('Todos os períodos. As datas filtram somente as verificações abaixo.','All dates. The period only filters the checks below.'))
 const groups=[
  [t('Decisões propostas','Proposed decisions'),projectChoices().filter(x=>x.status==='pending'),'choices'],
  [t('Rascunhos','Drafts'),tasks.filter(x=>x.estado==='Rascunho')],
  [t('Bloqueadas','Blocked'),tasks.filter(x=>x.coluna==='Bloqueado')],
  [t('Falhas','Failures'),tasks.filter(x=>x.coluna==='Falhado')],
  [t('A verificar','Awaiting verification'),tasks.filter(x=>x.coluna==='Verificação')],
  [t('Recibos pendentes','Pending receipts'),d.receipts.filter(x=>x.state==='pending'),'receipts']
 ]
 const grid=box(panel,'stats reviewQueue630')
 for(const [name,rows,kind] of groups){
  const b=btn(grid,'',()=>{
   if(!kind)return drill(name,rows,'tasks')
   const {body}=popup(name,fmt(weight(rows)))
   if(kind==='receipts')receiptList(body,rows)
   else rows.forEach(x=>choiceItem(body,x))
  },'stat')
  b.disabled=!rows.length
  el(b,'span','tiny',name);el(b,'strong','',fmt(weight(rows)));if(rows.length)icon(b,'arrow',16)
 }
 if(!groups.some(([,rows])=>rows.length))small(panel,t('Fila em dia. Confira os prazos e as evidências do período.','Queue clear. Check deadlines and evidence below.'))
 el(panel,'h2','',t('Verificações do período','Checks in the selected period'))
 const overdue=visibleGoals().filter(x=>!x.example&&x.status==='approved'&&Date.parse(x.end)<Date.now())
 if(!overdue.length&&!groups.some(([,rows])=>rows.length)&&!ts.length&&!records().some(x=>x.kind==='deliveries')){
  const earlier=tasks.length||P.memories.some(x=>x.kind==='deliveries')||d.receipts.some(x=>x.state==='pending')
  pageEmpty(panel,{filtered:earlier,period:earlier})
 }
 if(overdue.length)btn(panel,t('Metas com prazo encerrado','Goals past deadline')+' · '+overdue.length,()=>go(8))
 for(const [label,set,test] of [
  [t('Tarefas vencidas','Overdue tasks'),notDone,x=>x.due&&calendar(x.due)<calendar(Date.now())],
  [t('Conclusões sem prova registrada','Completed without evidence'),ts.filter(x=>x.coluna==='Concluído'),x=>!x.attempts?.some(a=>Object.keys(a.proof||{}).length)],
  [t('Entregas sem tarefa associada','Deliveries without a task'),records().filter(x=>x.kind==='deliveries'),x=>!x.task]
 ]){
  const fold=el(panel,'details','reviewFold')
  el(fold,'summary','',label)
  fold.ontoggle=()=>{if(fold.open&&!fold.querySelector('div'))paged(fold,set,20,(host,batch)=>{for(const x of batch)x.tipo?taskLink(host,x):feed(host,[x])},test)}
 }
}
function traceMap(r){
 const {body}=popup(t('Mapa de vínculos','Relationship map'),r.id,'reader','map:'+r.id)
 const path=box(body,'row')
 for(const x of [knownPrd(r),knownSpec(r),r].filter(Boolean))btn(path,x.id,()=>detail(x),'','arrow')
 const entries=[
  ...(r.moves||[]).map(x=>[x.em,x.estado,x.motivo]),
  ...(r.attempts||[]).map(x=>[x.fim||x.inicio,x.executor,x.resultado||x.atividade]),
  ...memoryLinks(r).map(x=>[x.at,kinds()[x.kind],x.text,()=>memoryView(x)])
 ].sort((a,b)=>String(a[0]||'').localeCompare(String(b[0]||'')))
 for(const [at,label,desc,open] of entries){
  const row=box(body,'historyStep')
  small(row,dt(at,true))
  if(open)btn(row,label,open,'','arrow')
  else el(row,'b','',label)
  if(desc)text(row,desc)
 }
 if(!entries.length)empty(body)
}

function compareMetric(a,rows){
 const [from,to]=range
 if(!from||!to)return
 const start=Date.parse(from),days=1+(Date.parse(to)-start)/86400000
 if(!Number.isInteger(days)||days<1)return
 const previous=new Date(start-days*86400000).toISOString().slice(0,10)
 const buckets=Array(12).fill(0)
 let prior=0,total=0,priorDemo=false,currentDemo=false
 for(const x of rows){
  const when=calendar(updated(x))
  if(when>=previous&&when<from){
   priorDemo||=!!x._group?.model.simulation
   prior+=x._weight||1
  }
  else if(when>=from&&when<=to){
   currentDemo||=!!x._group?.model.simulation
   total+=x._weight||1
   buckets[Math.floor((Date.parse(when)-start)*12/(days*86400000))]+=x._weight||1
  }
 }
 // Never present a real month as a drop relative to a demonstration period.
 if(priorDemo!==currentDemo)return
 const delta=prior?((total>prior?'+':'')+percent(total-prior,prior)):'—'
 const info=delta+' · '+t('período anterior','previous period')+' ('+dt(previous)+' – '+dt(new Date(start-86400000).toISOString().slice(0,10))+') · '+fmt(prior)
 a.title=a.ariaLabel=a.title+' · '+info
 const b=el(a,'span','comparison',delta)
 b.title=info
 if(days>=12&&total){
  const high=Math.max(...buckets)
  for(const n of buckets)el(b,'i').style.height=(1+Math.round(n/high*12))+'px'
 }
}
function auditData(body){
 const info=card(body,t('Diagnóstico dos dados','Data diagnostics'),t('Revisão local','Local revision')+' · '+rev.slice(1,13)+' · '+stamp())
 const grid=box(info,'stats')
 const entries=[...all,...P.memories,...P.context.files,...d.events,...d.receipts]
 const models=new Set(entries.filter(x=>x._group).map(x=>x._group.model))
 stat(grid,t('Projeto','Project'),fmt(weight(entries.filter(x=>!x._group?.model.simulation))))
 stat(grid,t('Simulação','Simulation'),fmt(weight(entries.filter(x=>x._group?.model.simulation))))
 stat(grid,t('Páginas de dados','Data pages'),fmt([...models].reduce((n,m)=>n+m.groups.reduce((s,g)=>s+g[3].length,0),0)))
 stat(grid,t('Sem data','Undated'),fmt(weight(entries.filter(x=>!updated(x)))))
 const actions=box(info,'row sep')
 const status=small(info,'')
 status.setAttribute('role','status')
 const check=btn(actions,t('Conferir integridade','Verify integrity'),async()=>{
  check.disabled=true
  try{
   let checked=0
   for(const model of models){
    const keys=new Set([...model.groups.flatMap(g=>g[3].map(p=>p[0])),...Object.values(model.links).flat(),...(model.aux||[]).flatMap(a=>a[1])])
    for(const id of keys){
     if(!info.isConnected)return
     await readPage(id,true,model.simulation?simulationPath:cachePath)
     status.textContent=t('Páginas verificadas','Verified pages')+' · '+fmt(++checked)
    }
   }
   status.textContent=t('Revisão aberta e páginas íntegras','Loaded revision and pages verified')+' · '+fmt(checked)
  }catch{status.textContent=t('Falha ao conferir páginas. Reconstrua os dados.','Page verification failed. Rebuild data.')}
  finally{check.disabled=false}
 },'','guard')
 btn(actions,t('Revisar memórias e contexto','Review records and context'),reviewRecords,'','brain')
 if(window.showDirectoryPicker)btn(actions,t('Reconstruir prévia','Rebuild preview'),()=>{
  const {body}=popup(t('Reconstrução local','Local rebuild'),'','reader')
  recoveryScreen(body)
 },'','refresh')
}
async function reviewRecords(){
 const {body}=popup(t('Revisão de conteúdo','Content review'),periodLabels()[state.period],'reader')
 const bar=el(body,'progress'),status=small(body,'')
 const seen=new Set(),suggestions=box(body,'stack')
 let repeated=0,stale=0,shown=0
 try{
  for await(const x of scan([...records(),...matchRows(P.context.files)],bar,()=>body.isConnected)){
   const value=norm(x.text||'').trim().replace(/\s+/g,' ')
   const key=x.kind+'|'+value
   const duplicate=value.length>=25&&seen.has(key)
   if(value.length>=25)seen.add(key)
   const older=x.path&&Date.parse(updated(x))<Date.now()-180*86400000
   if(duplicate)repeated++
   if(older)stale++
   if((duplicate||older)&&shown++<30){
    if(x.path)fileRow(suggestions,x)
    else feed(suggestions,[x])
   }
  }
  bar.remove()
  status.textContent=t('Resumos repetidos','Repeated summaries')+' · '+fmt(repeated)+' / '+t('Arquivos com mais de 180 dias','Files older than 180 days')+' · '+fmt(stale)+t(' · até 30 exemplos, sem alterar arquivos.',' · up to 30 examples, no file changes.')
 }catch{pageError(body,reviewRecords)}
}
