const linkedWork=new Map(all.filter(x=>!x._group).map(x=>[x.tipo+':'+x.id,x]))
const linkedMemory=new Map(P.memories.filter(x=>!x._group).map(x=>[x.file,x]))
const workPool=()=>[...linkedWork.values()]
const taskPool=()=>[...taskById.values()]
const memoryPool=()=>[...linkedMemory.values()]
const lookup=(kind,id)=>id&&linkedWork.get(kind+':'+id)
const knownSpec=r=>lookup('spec',r.spec)
const knownPrd=r=>lookup('prd',r.prd||knownSpec(r)?.prd)
const related=r=>r.tipo==='prd'?taskPool().filter(x=>knownSpec(x)?.prd===r.id):taskPool().filter(x=>x.spec===r.id)
const docName=r=>r.title||r.id
// Use the same links for the conversation badge and the tasks in its detail.
const taskById=new Map(tasks.filter(x=>!x._group).map(r=>[r.id,r])),chatTasks=new Map()
for(const {chat,task} of [...tasks.map(r=>({chat:r.chat,task:r.id})),...P.memories]){
 if(!chat||!task)continue
 if(!chatTasks.has(chat))chatTasks.set(chat,new Set())
 chatTasks.get(chat).add(task)
}
function workStatus(r){
 if(!r)return
 // The queue can project a ready task as blocked or an active one as under review.
 if(r.coluna==='Planejamento'&&r.estado==='Rascunho')return 'Rascunho'
 if(stages.includes(r.coluna))return r.coluna
 const raw=r.estado||r.attempts?.at(-1)?.fase||r.moves?.at(-1)?.estado
 return ({'Pronto':'Pronto para Executar','Em execução':'Execução','Em verificação':'Verificação'})[raw]||raw
}
function memoryStatus(x){
 if(x.task)return workStatus(taskById.get(x.task))
 if(x.kind!=='conversations'||!chatTasks.has(x.chat))return x.status
 const states=new Set([...chatTasks.get(x.chat)].map(id=>workStatus(taskById.get(id))))
 const attention=['Bloqueado','Falhado','Execução','Verificação','Pronto para Executar','Planejamento','Definição','Rascunho']
 const active=attention.find(k=>states.has(k))
 if(active)return active
 if([...states].every(k=>k==='Concluído'||k==='Cancelado'))return states.has('Concluído')?'Concluído':'Cancelado'
}
function taskLink(p,r){
 link(p,docName(r),r.id+' · '+(r.owner||type(r)),()=>detail(r),workStatus(r))
}
function query(p,placeholder,change){
 const x=el(p,'input');x.type='search';x.placeholder=x.ariaLabel=placeholder;x.value=state.q
 x.oninput=()=>{state.q=x.value;change()};return x
}
function copy(p,label,value){
 const b=btn(p,label,async()=>{
 try{await navigator.clipboard.writeText(value);b.querySelector('span').textContent=t('Copiado','Copied')}
 catch{if(!b.isConnected)return;const {body}=popup(label,null,'compact');const x=el(body,'textarea');x.value=value;x.select()}
 },'','copy')
}
function documentView(row){
 const {body}=popup(docName(row),row.arquivo,'reader')
 if(row.truncated)text(body,t('Prévia limitada. Consulte o arquivo original para ler o restante.','Limited preview. Open the original file to read the rest.'),'warn')
 copy(body,t('Copiar caminho','Copy path'),row.arquivo)
 el(body,'pre','',row.body)
}
function detail(r){
 if(!r)return
 const key=r.tipo+':'+r.id
 const pending=rowSources.has(r)&&!hydrated.has(r)
 if(r.tipo!=='task'){
  if(!pending)return documentDetail(r,key)
  const {m,body}=popup(docName(r),r.id,'compact','loading')
  return resolveTrace(r,m,body,()=>documentDetail(r,key))
 }
 const {m,body,h}=popup(docName(r),null,'trace',key)
 const title=h.querySelector('h2')
 title.title=docName(r)
 const links=box(title.parentNode,'row traceLinks')
 badge(links,stage(r.coluna),tone(r.coluna))
 copy(links,r.id,r.id)
 brainLink630(links,'task',r.id)
 const first=box(body,'stats taskFacts')
 stat(first,t('Responsável','Owner'),r.owner||'—',r.area)
 stat(first,t('Criada em','Created'),dt(r.created,true))
 stat(first,t('Prazo','Deadline'),r.due?dt(r.due):t('Sem prazo','No deadline'))
 stat(first,t('Tipo','Type'),type(r),r.priority)
 const stagesHost=box(body,'traceStages')
 const trail=box(body,'taskTrail')
 const latest=r.attempts?.at(-1)
 if(latest&&(latest.resultado||latest.atividade||latest.proximo)){
  const result=card(trail,latest.resultado?t('Último resultado','Latest result'):t('Última tentativa','Latest attempt'))
  text(result,latest.resultado||latest.atividade,'reading')
  if(latest.proximo){
   const next=box(result,'nextAction')
   el(next,'b','',t('Próximo passo','Next step'))
   text(next,latest.proximo,'reading')
  }
 }
 const history=card(trail,t('Histórico da tarefa','Task history'),r.body!==docName(r)?r.body:null)
 history.classList.add('taskHistory')
 if(r.aviso)text(history,r.aviso,'warn')
 for(const move of r.moves){
  const entry=box(history,'row taskMove')
  badge(entry,stage(move.estado),tone(move.estado))
  small(entry,dt(move.em,true))
  if(move.motivo)text(entry,move.motivo,'muted')
 }
 small(history,r.arquivo)
 function ready(){
  stagesHost.replaceChildren()
  trace(stagesHost,r)
  btn(links,t('Mapa de vínculos','Relationship map'),()=>traceMap(r),'','trace')
  for(const [label,obj,id] of [['PRD',knownPrd(r),r.prd||knownSpec(r)?.prd],['SPEC',knownSpec(r),r.spec]]){
   if(obj)btn(links,label+' · '+obj.id,()=>detail(obj),'','arrow').title=docName(obj)
   else if(id)small(links,label+' · '+id)
  }
 }
 if(!pending)return ready()
 return resolveTrace(r,m,stagesHost,ready)
}
async function resolveTrace(row,m,host,ready){
 const current=()=>m.open&&(host.isConnected||m.trail.some(page=>page.body.contains(host)))
 host.replaceChildren()
 host.ariaBusy='true'
 const status=box(host,'row tracePending')
 status.setAttribute('role','status')
 icon(status,'refresh',15).classList.add('spin')
 small(status,t('Buscando vínculos…','Finding links…'))
 try{
  await loadTrace(row,current)
  if(current())ready()
 }catch{
  if(current())pageError(host,()=>resolveTrace(row,m,host,ready))
 }finally{host.ariaBusy='false'}
}
function documentDetail(r,key){
 const {m,body}=popup(docName(r),type(r)+' · '+stage(r.coluna)+' · '+r.id,'',key)
 const rows=related(r),count=rows.filter(x=>x.coluna==='Concluído').length
 const buttons=box(body,'row spread')
 btn(buttons,t('Ler documento','Read document'),()=>documentView(r),'','book')
 copy(buttons,t('Copiar ID','Copy ID'),r.id)
 const parent=knownPrd(r)
 if(parent){
  const back=m.trail.at(-2)?.key==='prd:'+parent.id
  link(body,back?t('Voltar ao PRD','Back to PRD'):t('Abrir PRD','Open PRD'),docName(parent),()=>back?dismissPopup(m):detail(parent),workStatus(parent))
 }
 const a=box(body,'stats');stat(a,t('Tarefas','Tasks'),rows.length);stat(a,t('Concluídas','Completed'),count);stat(a,t('Progresso','Progress'),percent(count,rows.length))
 if(rows.length)progress(body,count*100/rows.length)
 if(r.aviso)text(body,r.aviso,'warn')
 if(r.tipo==='prd'){
  el(body,'h3','',t('SPECs deste PRD','Specs in this PRD'))
  const g=box(body,'grid')
  for(const spec of workPool().filter(x=>x.tipo==='spec'&&x.prd===r.id)){
   link(g,docName(spec),spec.id+' · '+spec.tasks_concluidas+'/'+spec.tasks+' '+t('tarefas','tasks'),()=>detail(spec),workStatus(spec))
  }
  if(!g.children.length)empty(g)
 }
 const filters=box(body,'fields'),q=field(filters,t('Buscar tarefa','Find a task'))
 const f=pick(filters,{'':t('Todos os estados','All statuses'),...Object.fromEntries(stages.map(k=>[k,stage(k)]))},'',draw,t('Estado','Status'))
 const list=box(body,'listing')
 function draw(){list.replaceChildren();for(const x of rows.filter(x=>(!f.value||x.coluna===f.value)&&match([x.id,x.title,x.spec],q.value)))taskLink(list,x)
 if(!list.children.length)empty(list,t('Nenhuma tarefa correspondente.','No matching tasks.'))}
 q.oninput=draw;draw()
}
function memoryLinks(r){
 const chatIds=new Set([r.chat,...memoryPool().filter(x=>x.task===r.id).map(x=>x.chat)].filter(Boolean))
 return memoryPool().filter(x=>x.task===r.id||(x.kind==='conversations'&&chatIds.has(x.chat)))
}
function trace(p,r){
 const spec=knownSpec(r),prd=knownPrd(r),mem=memoryLinks(r)
 const linked=mem.filter(x=>x.kind==='decisions'),chats=mem.filter(x=>x.kind==='conversations')
 const attempts=r.attempts||[],proof=attempts.flatMap(x=>Object.entries(x.proof)),files=attempts.flatMap(x=>x.refs)
 const decisions=linked.length?linked.map(x=>[x.text,x.file,()=>memoryView(x),memoryStatus(x)]):r.decision?.resultado?[[r.decision.resultado,r.decision.por+' · '+r.decision.fundamento]]:[]
 const docs=x=>x?[[docName(x),x.arquivo,()=>detail(x),workStatus(x)]]:[]
 const steps=[
  [t('Definição','Definition'),t('Requisitos e PRD','Requirements and PRD'),docs(prd)],
  [t('Planejamento','Planning'),t('SPEC e dependências','Spec and dependencies'),[...docs(spec),...r.depende.map(id=>{const item=lookup('task',id);return [id,item?.title||t('Referência ausente','Missing link'),item?()=>detail(item):null,workStatus(item)]})]],
  [t('Execução','Execution'),t('Tentativas e conversas','Attempts and conversations'),[
   ...attempts.map(x=>[x.executor,dt(x.inicio,true),null,x.estado||x.fase,x]),
   ...chats.map(x=>[x.text,x.file,()=>memoryView(x),null,null,'chat'])]],
  [t('Decisões','Decisions'),t('Motivos e responsáveis','Reasons and owners'),decisions],
  [t('Verificação','Verification'),t('Critérios e verificações','Criteria and checks'),r.criteria.map(k=>[k,attempts.at(-1)?.proof[k]||t('Aguardando comprovação','Awaiting evidence')])],
  [t('Evidências','Evidence'),t('Entregas, análises e arquivos','Deliveries, analyses and files'),[
    ...proof,...files.map(f=>[f,t('Referência registrada','Recorded reference')]),
    ...mem.filter(x=>['deliveries','analyses'].includes(x.kind)).map(x=>[x.text,x.file,()=>memoryView(x),memoryStatus(x)])]]
 ]
 const summary=box(p,'row taskSummary')
 const done=steps.filter((x,i)=>i===4?proof.length||r.moves.some(m=>m.estado==='Verificação'):x[2].length).length
 el(summary,'h3','',t('Etapas','Stages'))
 for(const [label,value] of [
  [t('com registro','recorded'),done+'/6'],
  [attempts.length===1?t('tentativa','attempt'):t('tentativas','attempts'),attempts.length],
  [t('critérios com prova','criteria with evidence'),r.criteria.filter(k=>attempts.at(-1)?.proof[k]).length+'/'+r.criteria.length],
  [mem.length===1?t('memória','memory'):t('memórias','memories'),mem.length]
 ]){
  const item=el(summary,'span')
  el(item,'b','',value)
  item.append(' '+label)
 }
 const bands=box(p,'steps')
 steps.forEach(([title,desc,records],i)=>{
  const b=btn(bands,'',()=>stageDetail(r,title,desc,records),'step')
  b.style.setProperty('--tone',['#b8a0ff','#85adff','#ffe083','#ffae68','#ff8389','#64e6bd'][i])
  const top=box(b,'row')
  el(top,'strong','',String(i+1).padStart(2,'0'))
  el(top,'b','',title)
  text(b,desc,'muted')
  const foot=box(b,'row spread')
  small(foot,records.length===1?t('1 registro','1 record'):records.length+' '+t('registros','records'))
  icon(foot,'arrow',16)
 })
}
function stageDetail(r,title,desc,records){
 const {body}=popup(title,desc+' · '+r.id,'reader stageReader')
 if(!records.length)return empty(body,t('Nenhum vínculo registrado para esta etapa.','No recorded link for this stage.'))
 for(const [name,info,open,status,attempt,kind] of records){
  if(open){
   const item=link(body,name,info,open,status,kind==='chat'?t('Conversa','Conversation'):null)
   if(info)item.querySelector('small').title=info
   continue
  }
  const a=box(body,'stageEntry')
  if(!attempt){
   el(a,'h3','',name)
   if(info)text(a,info,'reading muted')
   continue
  }
  const meta=box(a,'row')
  el(meta,'b','',name||t('Tentativa','Attempt'))
  small(meta,info)
  if(status)badge(meta,stage(status),tone(status))
  if(attempt.atividade)text(a,attempt.atividade,'reading muted')
  if(attempt.resultado)text(a,attempt.resultado,'reading')
  if(attempt.proximo){
   const next=box(a,'nextAction')
   el(next,'b','',t('Próximo passo','Next step'))
   text(next,attempt.proximo,'reading')
  }
 }
}
// Only queue receipts have this suffix. A free-form decision keeps its own wording.
function memoryInfo(x){
 const prefix=x.task&&x.task+' · '
 const content=prefix&&x.text.startsWith(prefix)?x.text.slice(prefix.length):x.text
 const receipt=x.kind==='decisions'&&x.task&&content.match(/\s+Decisão: (aprovar|adiar|recusar)\. Responsável: (.+?)\. Fonte: ([\s\S]+)$/)
 if(!receipt){
  // Keep the full verification header in the reader, not in the list title.
  const summary=x.kind==='deliveries'?content.replace(/^[^\n]*?SHA-256\s+[a-f\d]{64}\s+/i,'').split(/\s+Referências?:\s/)[0].trim():''
  return {content,title:(summary||content).split('\n',1)[0]||kinds()[x.kind]}
 }
 const [,result,owner,source]=receipt
 const label={aprovar:t('Aprovada','Approved'),adiar:t('Adiada','Deferred'),recusar:t('Recusada','Declined')}[result]
 const color={aprovar:tone('Concluído'),adiar:tone('Execução'),recusar:tone('Falhado')}[result]
 return {content,title:content.slice(0,receipt.index),label,color,owner,source}
}
function memoryRecordStatus(x){
 return (x.kind!=='decisions'&&memoryStatus(x))||x.status||'Registrado'
}
function memoryItem(p,x){
 const info=memoryInfo(x)
 const row=btn(p,'',()=>memoryView(x),'item memoryItem'),main=box(row,'')
 el(main,'b','',info.title).title=info.title
 small(main,[info.label?t('Autorização de tarefa','Task authorization'):kinds()[x.kind],dt(x.at,true),x.task].filter(Boolean).join(' · '))
 if(info.label)badge(row,info.label,info.color)
 else statusBadge(row,memoryRecordStatus(x))
 icon(row,'arrow')
}
function memorySection(p,label,render){
 const section=el(p,'details','memorySection')
 el(section,'summary','',label)
 const panel=box(section,'memoryPanel')
 let started=false
 async function show(){
  if(started||!section.open)return
  started=true
  panel.replaceChildren()
  const progress=small(panel,t('Carregando…','Loading…'))
  progress.setAttribute('role','status')
  try{await render(panel);progress.remove()}
  catch{
   panel.replaceChildren()
   text(panel,t('Não foi possível ler este vínculo.','This link could not be loaded.'),'warn')
   btn(panel,t('Tentar novamente','Retry'),()=>{started=false;show()})
  }
 }
 section.ontoggle=show
}
async function memoryRelated(x,token,kind){
 const model=rowSources.get(x)
 if(model)return linked(model,new Set([token]),kind)
 if(kind==='task')return [lookup('task',x.task)].filter(Boolean)
 return memoryPool().filter(row=>row.chat===x.chat&&(!kind||row.kind===kind))
}
function conversationLinks(body,x){
 memorySection(body,t('Tarefas e memórias da conversa','Conversation tasks and memories'),async panel=>{
  const rows=await memoryRelated(x,'chat:'+x.chat)
  const memories=rows.filter(r=>r.file&&r.file!==x.file)
  const tasks=new Map(rows.filter(r=>r.tipo==='task').map(r=>[r.id,r]))
  const ids=new Set(memories.map(m=>m.task).filter(Boolean))
  const model=rowSources.get(x)
  if(model){
   const missing=[...ids].filter(id=>!tasks.has(id)).map(id=>'task:'+id)
   if(missing.length)for(const r of await linked(model,new Set(missing)))tasks.set(r.id,r)
  }else for(const r of taskPool())if(r.chat===x.chat||ids.has(r.id))tasks.set(r.id,r)
  if(!tasks.size&&!memories.length)return empty(panel)
  if(tasks.size){
   const group=el(panel,'details')
   el(group,'summary','',t('Tarefas','Tasks')+' · '+fmt(tasks.size))
   const list=box(group,'listing')
   for(const r of tasks.values())taskLink(list,r)
  }
  if(memories.length)feed(panel,memories)
 })
}
function memoryView(x){
 const key='memory:'+x.file
 const info=memoryInfo(x),kind=kinds()[x.kind]||x.kind
 const heading=info.label?t('Decisão sobre a tarefa','Task decision'):kind
 const {body}=popup(heading,[x.task,dt(x.at,true)].filter(Boolean).join(' · '),'reader memoryReader',key)
 const main=box(body,'memoryContent')
 if(x.kind==='deliveries')brainLink630(main,'delivery',delivery630(x.file))
 if(info.label){
  const meta=box(main,'row')
  badge(meta,info.label,info.color)
  small(meta,t('Responsável','Owner')+' · '+(info.owner==='humano'?t('Humano','Human'):info.owner))
  text(main,info.title,'reading memorySubject')
  el(main,'h3','',t('Fundamento da decisão','Basis for the decision'))
  text(main,info.source,'reading')
 }else{
  if(x.kind==='conversations')el(main,'h3','',t('Resumo da conversa','Conversation summary'))
  text(main,info.content||x.text,'reading')
 }
 if(x.truncated)text(main,t('Prévia limitada. Consulte o arquivo de origem para ler o restante.','Limited preview. See the source file for the rest.'),'warn')
 if(x.analysisKey){
  const origin=x.kind==='analyses'
  const label=origin?t('Memórias derivadas','Derived memories'):t('Análise de origem','Source analysis')
  memorySection(body,label+' · '+x.analysisKey,async panel=>{
   const model=rowSources.get(x)
   const pool=model?await linked(model,new Set(['analysis:'+x.analysisKey])):memoryPool()
   const rows=pool.filter(r=>r.analysisKey===x.analysisKey&&(origin?r.analysis_id===x.analysisKey:r.kind==='analyses'))
   if(!rows.length||(!origin&&rows.length!==1))return small(panel,t('Vínculo indisponível.','Link unavailable.'))
   feed(panel,rows)
  })
 }
 if(x.task)memorySection(body,t('Tarefa vinculada','Linked task')+' · '+x.task,async panel=>{
  const [r]=await memoryRelated(x,'task:'+x.task,'task')
  if(!r)return small(panel,t('Tarefa indisponível neste painel.','Task unavailable in this dashboard.'))
  const meta=box(panel,'row')
  statusBadge(meta,workStatus(r))
  if(r.owner)small(meta,r.owner)
  text(panel,r.body||docName(r),'reading')
  const last=r.attempts?.at(-1)
  if(last?.resultado){
   el(panel,'h3','',t('Último resultado','Latest result'))
   text(panel,last.resultado,'reading')
  }
  btn(panel,t('Abrir rastreabilidade da tarefa','Open task trace'),()=>detail(r),'','trace')
 })
 if(x.chat&&x.kind==='conversations')conversationLinks(body,x)
 else if(x.chat)memorySection(body,t('Conversa de origem','Source conversation'),async panel=>{
  const [chat]=await memoryRelated(x,'chat:'+x.chat,'conversations')
  if(chat){
   small(panel,t('Resumo','Summary')+' · '+dt(chat.at,true))
   text(panel,chat.text,'reading')
   conversationLinks(panel,chat)
  }else small(panel,t('Resumo indisponível neste painel.','Summary unavailable in this dashboard.'))
  el(panel,'code','mono muted',x.chat)
 })
 memorySection(body,t('Arquivo de origem','Source file'),panel=>{
  el(panel,'code','mono muted',x.file)
  copy(panel,t('Copiar caminho','Copy path'),x.file)
 })
}
// Percorre as páginas filtradas sem manter todos os registros descompactados.
function csvExport(filename,columns,values){
 const title=t('Exportar CSV','Export CSV')
 const button=btn($('tools'),title,save,'primary','download')
 button.id='exportCsv'
 const label=button.querySelector('span')
 const invalidDates=()=>!!$('context').querySelector('[aria-invalid=true]')
 const separator=en()?',':';'
 const quote=x=>{let value=String(x??'');if(/^\s*[=+@-]/.test(value))value="'"+value;return '"'+value.replaceAll('"','""')+'"'}
 const line=row=>row.map(quote).join(separator)
 let selection
 async function save(){
  const current=selection
  const valid=()=>button.isConnected&&selection===current
  button.disabled=true
  label.textContent=t('Exportando…','Exporting…')
  try{
   await prepareParents(current.rows)
   const parts=['\uFEFF',line(columns)]
   let batch=[]
   for await(const row of scan(current.rows,null,valid)){
    if(current.test&&!current.test(row))continue
    batch.push('\r\n'+line(values(row)))
    if(batch.length===1000){
     parts.push(new Blob([batch.join('')]))
     batch=[]
    }
   }
   if(valid()&&!invalidDates()){
    parts.push(batch.join(''))
    download(filename,new Blob(parts),'text/csv;charset=utf-8')
   }
  }catch{
   if(valid())pageError($('notice'),()=>{$('notice').replaceChildren();button.click()})
  }finally{
   if(valid()){button.disabled=invalidDates();label.textContent=title}
  }
 }
 return (rows,test=null)=>{
  selection={rows,test}
  button.disabled=!rows.length||invalidDates()
  label.textContent=title
 }
}
// The same four stages stay visible even when empty. A status filter opens its result.
const defaultLanes=new Set(['Pronto para Executar','Execução','Verificação','Concluído'])
function arrangeLanes(target){
 const lanes=[...target.children]
 for(const lane of lanes){
  const open=lane.dataset.open
  const expanded=lanes.length===1||(open?open==='yes':defaultLanes.has(stages[lane.dataset.stage]))
  lane.classList.toggle('folded',!expanded)
  const toggle=lane.firstElementChild
  toggle.setAttribute('aria-expanded',String(expanded))
  toggle.disabled=lanes.length===1
  toggle.title=(expanded?t('Recolher','Collapse'):t('Expandir','Expand'))+' · '+stage(stages[lane.dataset.stage])
  lane.lastElementChild.hidden=!expanded
 }
}
function workBoard610(panel,model){
 if(!model){text(panel,t('Atualize o painel e confira a integridade da fila.','Refresh and check queue integrity.'));return}
 panel.className='journeyBoard'
 const nodes=new Map(model.nodes.map(x=>[x.id,x]))
 const names=id=>nodes.get(id)?.name||id
 const status=new Map(model.rows.map(x=>[x.id,x.estado]))
 const choices=new Map((model.choices||[]).map(x=>[x.id,x]))
 const policy=x=>['policy','policies','rule','rules'].includes(x.suggested?.kind||x.suggested)
 const proposed=x=>x.estado==='pending'
 const done=x=>x.estado==='Concluído'
 const blocked=x=>['Bloqueado','Falhado'].includes(x.estado)
 const executing=x=>!['Cancelado','Rascunho','Backlog'].includes(x.estado)
 const waiting=x=>(x.depende||[]).filter(id=>status.get(id)!=='Concluído')
 const due=x=>x.deadline||x.prazo||x.due
 const urgent=x=>!done(x)&&x.estado!=='Cancelado'&&(x.urgent||Date.parse(due(x))<=Date.now()+172800000)
 const rank=x=>blocked(x)?0:done(x)?5:x.estado==='Cancelado'?6:urgent(x)?1:waiting(x).length?2:executing(x)?3:4
 const rows=[...model.rows,...model.pending.map(x=>({...x,estado:'pending'}))]
 const areas={technology:t('Tecnologia','Technology'),development:t('Desenvolvimento','Development'),operations:t('Operações','Operations'),product:t('Produto','Product'),finance:t('Finanças','Finance'),infrastructure:t('Infraestrutura','Infrastructure'),design:'Design',growth:'Growth',business:'Business',marketing:'Marketing',compliance:'Compliance'}
 const area=x=>areas[x.area]||x.area
 const label=k=>({pending:t('Proposta','Proposal'),Rascunho:t('Rascunho','Draft'),Pronto:t('Pronto','Ready'),'Em execução':t('Em execução','In progress'),'Em verificação':t('Em verificação','In review')})[k]||stage(k)
 const owner=x=>x.owner||x.executor
 const title=x=>!proposed(x)&&x.title?.length===120?x.title.replace(/\s+\S*$/,'')+'…':x.title||x.id
 const journey=x=>x.link==='confirmed'?x.journey||'':''
 const progressOf=list=>{
  const active=list.filter(executing),count=active.filter(done).length
  return {count,total:active.length,pct:active.length?Math.floor(100*count/active.length):null}
 }
 const toolbar=box(panel,'jwBar')
 const scope=box(toolbar,'jwScope')
 icon(scope,'date',16);el(scope,'span','',t('Todo o histórico','All dates'))
 const searchBox=box(toolbar,'jwSearch')
 icon(searchBox,'search',17)
 const search=el(searchBox,'input')
 search.type='search'
 search.placeholder=search.ariaLabel=t('Buscar jornada, tarefa ou ID','Search journeys, tasks or IDs')
 const toggle=btn(toolbar,t('Filtros','Filters'),()=>showFilters(fields.hidden),'jwToggle','filter')
 toggle.title=toggle.ariaLabel=t('Filtros','Filters')
 const clear=btn(toolbar,t('Limpar','Clear'),reset,'jwReset','refresh')
 clear.title=clear.ariaLabel=t('Limpar filtros','Clear filters')
 const fields=box(panel,'jwFilters'),filters=[]
 fields.id='journeyFilters'
 toggle.setAttribute('aria-controls',fields.id)
 function showFilters(open){
  fields.hidden=!open
  toggle.setAttribute('aria-expanded',String(open))
 }
 showFilters(false)
 fields.onkeydown=e=>{if(e.key==='Escape'){showFilters(false);toggle.focus()}}
 function filter(caption,values,display=x=>x){
  const entries=[...new Set(rows.flatMap(values).filter(Boolean))].sort((a,b)=>display(a).localeCompare(display(b),locale()))
  const field=el(fields,'label','',caption)
  const input=pick(field,{'':t('Todos','All'),...Object.fromEntries(entries.map(x=>[x,display(x)]))},'',refine,caption)
  filters.push({input,values})
 }
 filter(t('Área','Area'),x=>[x.area],k=>areas[k]||k)
 filter(t('Tema','Topic'),x=>x.topics||[])
 filter(t('Jornada','Journey'),x=>[x.journey,x.subjourney],k=>nodes.get(k)?.parent?names(nodes.get(k).parent)+' › '+names(k):names(k))
 filter(t('Responsável','Owner'),x=>[owner(x)])
 filter(t('Estado','Status'),x=>[x.estado],label)
 const totals=box(panel,'jwTotals'),results=box(panel,'jwResults')
 results.setAttribute('aria-label',t('Resultados da seleção','Selection results'))
 let mode='tasks',current=null
 function refine(){
  current=null
  mode='tasks'
  draw(true)
 }
 function reset(){
  for(const {input} of filters)input.value=''
  search.value=''
  refine()
  search.focus()
 }
 presets630(fields,'journeys',()=>({q:search.value,values:filters.map(f=>f.input.value)}),x=>{
  search.value=x.q;filters.forEach((f,i)=>f.input.value=x.values[i]||'');refine()
 })
 search.oninput=refine
 function draw(auto=false){
  const q=norm(search.value.trim().replace(/^#/,''))
  const applied=filters.filter(f=>f.input.value)
  clear.hidden=!q&&!applied.length&&mode==='tasks'
  toggle.querySelector('span').textContent=t('Filtros','Filters')+(applied.length?' · '+applied.length:'')
  const selected=rows.filter(x=>applied.every(f=>f.values(x).includes(f.input.value))&&
   (!q||[x.id,title(x),x.journey,x.subjourney,names(x.journey),names(x.subjourney),owner(x),area(x),...(x.topics||[])].some(v=>match(v,q))))
  const tasks=selected.filter(x=>!proposed(x)),pending=selected.filter(proposed),issues=tasks.filter(blocked)
  const progress=progressOf(tasks)
  if(auto&&!tasks.length&&pending.length)mode='review'
  const metrics=[
   ['tasks','tasks',t('Tarefas','Tasks'),tasks,t('Todas as situações','All statuses')],
   ['done','delivery',t('Concluídas','Completed'),tasks.filter(done),progress.pct==null?t('Sem tarefas em execução','No execution scope'):progress.pct+'% '+t('do escopo','of scope')],
   ['blocked','pending',t('Bloqueios e falhas','Blocks and failures'),issues,t('Exigem atenção','Need attention')],
   ['review','decision',t('Decisões pendentes','Pending decisions'),pending,t('Sobre regras','Rule proposals')+' · '+pending.filter(policy).length]
  ]
  totals.replaceChildren()
  for(const [key,glyph,caption,list,sub] of metrics){
   const tile=btn(totals,'',()=>{
    mode=key;current=null;draw()
    totals.querySelector('[aria-pressed=true]').focus({preventScroll:true})
   },'jwMetric')
   tile.dataset.mode=key
   tile.disabled=!list.length
   tile.setAttribute('aria-pressed',String(mode===key))
   icon(tile,glyph,19)
   const copy=box(tile,'jwCopy')
   el(copy,'b','',caption)
   small(copy,sub)
   const value=el(tile,'strong','',fmt(list.length))
   if(key==='done'){
    if(progress.total)el(value,'span','',' / '+fmt(progress.total))
    tile.title=t('O escopo exclui rascunhos, backlog e cancelamentos.','Scope excludes drafts, backlog and cancelled tasks.')
   }
  }
  results.replaceChildren()
  const list=metrics.find(([key])=>key===mode)[3]
  if(!list.length){
   results.className='jwResults'
   pageEmpty(results,{filtered:rows.length,reset})
   return
  }
  const review=mode==='review'
  results.className='jwResults'+(review?' jwReview':'')
  if(review){
   renderList(t('Decisões para revisar','Decisions to review'),pending,true)
   return
  }
  const groups=new Map()
  for(const x of list){
   const key=journey(x)||''
   if(!groups.has(key))groups.set(key,[])
   groups.get(key).push(x)
  }
  const groupName=k=>k?names(k):t('Sem jornada confirmada','No confirmed journey')
  const entries=Array.from(groups,([key,items])=>{
   items.sort((a,b)=>rank(a)-rank(b))
   return {key,items,priority:rank(items[0]),name:groupName(key)}
  }).sort((a,b)=>Number(!a.key)-Number(!b.key)||a.priority-b.priority||a.name.localeCompare(b.name,locale(),{numeric:true}))
  if(!groups.has(current))current=entries[0].key
  const rail=box(results,'jwRail')
  const heading=box(rail,'jwHeading')
  el(heading,'h3','',t('Jornadas','Journeys'))
  el(heading,'span','jwNumber',fmt(groups.size-Number(groups.has(''))))
  const links=box(rail,'jwLinks')
  const picker=el(rail,'select','jwPicker')
  picker.ariaLabel=t('Escolher jornada','Choose journey')
  picker.onchange=()=>select(picker.value)
  function select(key){
   current=key;picker.value=key
   for(const b of links.children)b.setAttribute('aria-pressed',String(b.dataset.key===key))
   results.querySelector('.jwDetail')?.remove()
   renderList(groupName(key),groups.get(key),false)
  }
  for(const {key,items,name} of entries){
   picker.add(new Option(name+' · '+fmt(items.length),key))
   const item=btn(links,'',()=>select(key),'jwJourney')
   item.dataset.key=key
   item.title=name
   const line=box(item,'jwLine')
   el(line,'b','',name)
   el(line,'span','jwNumber',fmt(items.length))
   const {count,total}=progressOf(items)
   const meta=box(item,'jwLine')
   if(total){
    const bar=el(meta,'progress')
    bar.max=total;bar.value=count;bar.ariaLabel=name
    small(meta,count+'/'+total)
   }else small(meta,t('Fora do escopo de execução','Outside execution scope'))
   if(items.some(blocked))icon(meta,'pending',14)
  }
  select(current)
 }
 function renderList(name,items,review){
  const detail=box(results,'jwDetail')
  const head=box(detail,'jwHeading')
  icon(head,review?'decision':'trace',18)
  el(head,'h3','',name)
  el(head,'span','jwNumber',fmt(items.length))
  const list=box(detail,'jwList')
  list.setAttribute('aria-label',name)
  list.tabIndex=0
  const sections=new Map()
  for(const x of items){
   const key=journey(x)&&x.subjourney||''
   if(!sections.has(key))sections.set(key,[])
   sections.get(key).push(x)
  }
  for(const [key,group] of sections){
   if(key||sections.size>1)el(list,'h4','jwSub',(key?names(key):t('Tarefas da jornada','Journey tasks'))+' · '+group.length)
   const host=box(list,'jwRows')
   let cursor=0
   function more(){
    for(const x of group.slice(cursor,cursor+24))renderItem(host,x)
    cursor+=24
    if(cursor<group.length){
     const next=btn(host,t('Mostrar mais','Show more'),()=>{next.remove();more();host.children[cursor-24]?.focus()},'jwMore','down')
    }
   }
   more()
  }
 }
 function renderItem(host,x){
  const row=btn(host,'',()=>openWork(x,row),'jwItem')
  row.setAttribute('aria-haspopup','dialog')
  row.dataset.id=x.id
  const copy=box(row,'jwCopy')
  const heading=el(copy,'b','',title(x))
  heading.title=title(x)
  const meta=box(copy,'jwMeta')
  el(meta,'span','jwId',x.id)
  for(const term of [area(x),owner(x),due(x)&&dt(due(x)),x.link==='suggested'&&t('Sugestão · ','Suggested · ')+names(x.journey)])if(term)el(meta,'span','',term)
  const deps=waiting(x)
  if(deps.length)el(meta,'span','jwWarn',t('Aguarda ','Waiting for ')+deps.join(', '))
  if(urgent(x))el(meta,'span','jwWarn',t('Urgente','Urgent'))
  const tag=el(row,'span','jwStatus',proposed(x)&&policy(x)?t('Regra em revisão','Rule proposal'):label(x.estado))
  tag.dataset.tone=blocked(x)?'risk':done(x)?'done':proposed(x)?'proposal':rank(x)===4||x.estado==='Cancelado'?'muted':'active'
  icon(row,'arrow',16)
 }
 async function openWork(x,row){
  if(proposed(x)){
   const choice=choices.get(x.id)
   const {body}=popup(title(x),[x.id,area(x),owner(x)].filter(Boolean).join(' · '),'reader')
   badge(body,t('Aguardando decisão','Awaiting decision'))
   if(choice?.text)text(body,choice.text,'choiceSummary')
   if(x.topics?.length)small(body,x.topics.join(' · '))
   copy(body,t('Copiar ID','Copy ID'),x.id)
   return
  }
  if(row.ariaBusy==='true')return
  const bar=el(row,'progress','jwLoading')
  bar.dataset.id=x.id
  bar.ariaLabel=t('Abrindo tarefa','Opening task')
  row.ariaBusy='true'
  try{
   const task=taskById.get(x.id)||(await searchRows(tasks,'#'+x.id,bar))[0]
   if(!row.isConnected||document.querySelector('dialog[open]'))return
   if(!task)throw Error('Task unavailable')
   detail(task)
  }catch{
   if(!row.isConnected)return
   const {m,body}=popup(t('Não foi possível abrir a tarefa','Unable to open task'),x.id,'compact')
   text(body,t('Confira os arquivos locais e atualize o painel.','Check the local files and refresh the dashboard.'))
   btn(body,t('Tentar novamente','Retry'),()=>{m.close();openWork(x,row)},'','refresh')
  }finally{
   bar.remove();row.ariaBusy='false'
  }
 }
 draw(true)
}
function workSettings610(body,m){
 const section=box(body,'card stack')
 el(section,'h3','',t('Trabalho e reuniões','Work and meetings'))
 if(!m){text(section,t('Confira o índice e a versão do painel.','Check index and dashboard version.'));return}
 text(section,[m.version?'Work v'+m.version:t('Legado','Legacy'),m.mixed?t('Transição incompleta','Incomplete transition'):t('Leitura compatível','Compatible reader')].join(' · '))
 text(section,[({google:'Google Drive',onedrive:'OneDrive',icloud:'iCloud Drive'})[m.provider],m.folder,t('Pastas configuradas','Configured folders')+' · '+m.count].join(' · '))
 text(section,t('Consulta sob demanda. Peça ao agente para configurar a pasta de reuniões.','On demand. Ask the agent to configure the meeting folder.'),'muted')
}
function presets630(host,section,values,restore){
 const id='filters630_'+section
 const picker=el(host,'select','filter630')
 const label=t('Filtros salvos','Saved filters')
 picker.ariaLabel=label
 const rows=Array.isArray(pref[id])?pref[id].slice(0,10):[]
 function paint(){
  picker.replaceChildren(new Option(label,''))
  rows.forEach((x,i)=>picker.add(new Option(x.name,String(i))))
 }
 paint()
 picker.onchange=()=>{if(picker.value!=='')restore(rows[+picker.value].data)}
 const add=btn(host,'',()=>{
  const name=prompt(t('Nome do filtro','Filter name'))?.trim().slice(0,55)
  if(!name)return
  pref[id]=[{name,data:values()},...rows.filter(x=>x.name!==name)].slice(0,10)
  rows.splice(0,rows.length,...pref[id])
  save();paint();picker.value='0'
 },'filterSave630','plus')
 add.textContent='＋';add.title=add.ariaLabel=t('Salvar filtro','Save filter')
}
function board(traceOnly=false){
 const toolbar=$('tools')
 if(!traceOnly)seg(toolbar,{board:'Kanban',list:t('Lista','List'),work:t('Jornadas e curadoria','Journeys and review')},state.work610?'work':state.list?'list':'board',x=>{state.work610=x==='work';state.list=x==='list';render()})
 if(!traceOnly)toolbar.querySelector('.seg button:last-child').ariaLabel=t('Jornadas e curadoria','Journeys and review')
 if(!traceOnly&&state.work610)return workBoard610(box(v,'card stack board'),P.work610)
 const panel=box(v,'card stack board')
 const inputs=box(panel,'boardInputs')
 const search=query(inputs,t('Buscar por nome, ID, área ou responsável','Search name, ID, department or owner'),draw)
 search.title=t('Use #ID para abrir pelo identificador exato.','Use #ID for an exact identifier.')
 const f=pick(inputs,{'':t('Todos os estados','All statuses'),...Object.fromEntries(stages.map(k=>[k,stage(k)]))},state.stage,x=>{state.stage=x;draw()},t('Estado','Status'))

 const setExport=csvExport('ZAIP-AIOS.csv',
  ['ID',t('Título','Title'),t('Tipo','Type'),t('Estado','Status'),'SPEC','PRD',t('Responsável','Owner'),t('Prazo','Deadline'),t('Arquivo','File')],
  r=>[r.id,r.title,type(r),stage(r.coluna),r.spec,parentId(r),r.owner,r.due,r.arquivo])
 if(!traceOnly)seg(panel,{'':t('Tudo','All'),task:t('Tarefas','Tasks'),single:t('Tarefa avulsa','Standalone'),prd:'PRDs',spec:'SPECs'},state.type,x=>{state.type=x;render()})
 const split=traceOnly?box(panel,'split630'):panel
 const target=box(split,'')
 const preview=traceOnly?box(split,'preview630'):null
 presets630(inputs,traceOnly?'trace':'board',()=>({q:search.value,stage:f.value,type:state.type,period:state.period,start:state.start,end:state.end}),x=>{
  const {q,stage,type,period,start,end}=x
  Object.assign(state,{q,stage,type,period,start,end});render()
 })
 function traceItem(host,row){
  if(!traceOnly||!matchMedia('(min-width:900px)').matches)return taskLink(host,row)
  const b=btn(host,'',show,'item traceItem630')
  el(b,'b','',docName(row));small(b,row.id+' · '+stage(row.coluna))
  function show(){
   target.querySelector('[aria-current]')?.removeAttribute('aria-current')
   b.setAttribute('aria-current','true')
   preview.replaceChildren()
   badge(preview,workStatus(row),tone(row.coluna))
   el(preview,'h2','',docName(row))
   text(preview,[row.id,row.owner,row.area,dt(row.at,true)].filter(Boolean).join(' · '),'muted')
   const last=row.attempts?.at(-1)
   if(last?.resultado)text(preview,last.resultado)
   if(last?.proximo)text(preview,last.proximo,'nextAction')
   btn(preview,t('Abrir rastreabilidade','Open trace'),()=>detail(row),'','arrow')
  }
  if(!preview.children.length)show()
 }
 function draw(){
  preview?.replaceChildren();target.replaceChildren();target.scrollTo(0,0)
  const subset=matchRows(traceOnly?tasks:all).filter(x=>(traceOnly||!state.type||x.tipo===state.type||state.type==='single'&&x.tipo==='task'&&!x.spec)
    &&(!f.value||x.coluna===f.value) )
  setExport([])
  target.className='listing'
  filtered(target,subset,search.value,paint)
 }
 function paint(subset){
  setExport(subset)
  if(!subset.length){
   const hasData=traceOnly?tasks.length:all.length
   return pageEmpty(target,{filtered:hasData,period:hasData&&!search.value.trim()&&!f.value&&(traceOnly||!state.type),reset:clearListFilters})
  }
  if(state.list||traceOnly){
   target.className='listing'
   preview?.replaceChildren()
   if(archived(subset))return paged(target,subset,50,(host,page)=>{preview?.replaceChildren();for(const x of page)traceItem(host,x)})
   let offset=0
   function more(){
    for(const x of subset.slice(offset,offset+24))traceItem(target,x)
    offset+=24
    if(offset<subset.length){const b=btn(target,t('Mostrar mais','Show more'),()=>{b.remove();more()})}
   }
   more()
   return
  }
  target.className='lanes'
  for(const k of stages){
   if(f.value&&k!==f.value)continue
   const set=subset.filter(x=>x.coluna===k),lane=box(target,'lane')
   lane.dataset.stage=stages.indexOf(k)
   lane.style.setProperty('--tone',tone(k))
   const h=btn(lane,'',()=>{
    lane.dataset.open=lane.classList.contains('folded')?'yes':'no'
    arrangeLanes(target)
    if(!lane.classList.contains('folded')&&target.clientWidth>=600)h.scrollIntoView({block:'nearest',inline:'nearest'})
   },'laneTitle')
   el(h,'span','',stage(k));badge(h,compact(weight(set)),tone(k)).title=fmt(weight(set));icon(h,'down',15)
   const list=box(lane,'listing')
   if(!set.length)empty(list,t('Sem itens','No items'))
   function job(host,r){
     const b=btn(host,'',()=>detail(r),'job'),tags=box(b,'tags')
     badge(tags,type(r),tone(k));if(r.priority)badge(tags,r.priority,'#ffb86b')
     el(b,'b','',docName(r));el(b,'div','mono',r.id)
     if(r.tipo!=='task'){small(b,r.tasks_concluidas+'/'+r.tasks+' '+t('tarefas','tasks'));progress(b,r.tasks?r.tasks_concluidas/r.tasks*100:0)}
     if(r.aviso)small(b,r.aviso)
     const info=box(b,'row sep spread');small(info,r.owner||r.area||r.prd||stage(k));small(info,dt(r.at))
     if(r.due)badge(b,t('Prazo','Due')+' · '+dt(r.due),'#ffbe75')
   }
   if(archived(set)){
    paged(list,set,20,(host,page)=>{for(const r of page)job(host,r)})
    continue
   }
   let n=0
   function more(){
    for(const r of set.slice(n,n+20))job(list,r)
    n+=20
    if(n<set.length){const b=btn(list,t('Mostrar mais','Show more'),()=>{b.remove();more()})}
   }
   more()
  }
  arrangeLanes(target)
  target.scrollLeft=0
 }
 draw()
}
