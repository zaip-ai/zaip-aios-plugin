function alertLabel(msg){
 if(!en())return msg
 const [k,id]=msg.split(' · ')
 return [({'Leitura do executor desatualizada':'Stale executor status','Custo acima da reserva. Executor bloqueado':'Reservation exceeded. Executor blocked','Pausa remota sem prova':'Unconfirmed remote pause','Sem confirmação do executor protegido':'No protected executor confirmation','Meta fora de vigência':'Goal outside its active period','Sem atividade recente':'No recent activity','Falta meta':'Goal missing','Revisar':'Review','Fechamento incompleto':'Incomplete closing','Reservas pendentes':'Pending reservations'})[k]||k,id].filter(Boolean).join(' · ')
}
const actionKinds=new Set(['action','failure','block','reversal'])
function simulatedEvent(x){
 return Boolean(x.example||rowSources.get(x)?.simulation||P.context?.simulation)
}
function eventReceipt(x){
 if(x._receipt&&x._receipt.routine===x.routine&&(x.receipt?x._receipt.ref===x.receipt:x._receipt.event===x.business_key))return x._receipt
 if(simulatedEvent(x)||!x.routine||!(x.receipt||x.business_key))return
 return d.receipts.find(r=>r.routine===x.routine&&(x.receipt?r.ref===x.receipt:r.event===x.business_key))
}
function actionView(x,type,status,receipt){
 const {m,body}=popup(x.action||type,[type,x.event,dt(x.at,true)].filter(Boolean).join(' · '),'actionView')
 const simulated=simulatedEvent(x)
 const agent=d.team.find(a=>a.name===x.owner)
 const head=box(body,'actionHead row')
 if(agent)agentFace(head,agent)
 const identity=box(head,'actionOwner')
 el(identity,'b','',x.owner||t('Responsável não informado','Unknown owner'))
 if(agent)small(identity,agentTitle(agent))
 if(simulated)badge(head,t('Simulação','Simulation'))
 statusBadge(head,status)
 const columns=box(body,'actionColumns')
 const story=box(columns,'actionStory')
 const trace=box(columns,'actionEvidence')
 function step(title,lines){
  const section=box(story,'actionStep')
  el(section,'h3','',title)
  for(const value of lines)if(value!=null&&value!=='')text(section,String(value))
 }
 step(t('Motivo','Reason'),[x.signal,x.reason||(!x.signal?t('Motivo não registrado.','No reason recorded.'):null),x.decision])
 step(t('Execução','Execution'),[x.execution||x.action||t('Sem descrição da execução.','No execution details recorded.')])
 step(t('Resultado','Result'),[x.result||t('Resultado não registrado.','No outcome recorded.'),x.verdict])
 if(x.next||x.due)step(t('Próximo passo','Next step'),[x.next,x.due&&t('Prazo · ','Due · ')+x.due])
 const title=box(trace,'row')
 icon(title,'trace',17)
 el(title,'h3','',t('Rastreabilidade','Traceability'))
 function field(label,value){
  if(value==null||value==='')return
  const item=box(trace,'actionField')
  el(item,'span','tiny',label)
  text(item,String(value))
 }
 field(t('Rotina','Routine'),x.routine)
 field(t('Meta','Goal'),x.goal)
 field(t('Fonte','Source'),x.source)
 field(t('Assunto','Subject'),x.subject)
 field(t('Efeito esperado','Expected effect'),x.expected)
 const evidence=[...new Set([x.proof,receipt?.proof].filter(Boolean))]
 field(t('Evidência','Evidence'),evidence.join(' · ')||t('Sem evidência registrada.','No evidence recorded.'))
 if(receipt){
  const [label,color]=receiptState(receipt.state)
  const line=box(trace,'row')
  el(line,'span','tiny',t('Recibo','Receipt'));badge(line,label,color)
  small(trace,[receipt.ref,receipt.event,dt(receipt.updated,true)].filter(Boolean).join(' · '))
 }else small(trace,x.internal?t('Ação interna sem recibo.','Internal action without a receipt.'):t('Nenhum recibo vinculado.','No linked receipt.'))
 const footer=box(body,'row actionLinks')
 const run=x.run_id&&demo.events.find(e=>e.event===x.run_id&&e.kind==='round'&&e.routine===x.routine)
 if(run)btn(footer,t('Ver execução','View run'),()=>{const view=popup(run.routine,run.event,'reader');feed(view.body,[run],null,true)},'','clock')
 if(x.task_id){
  const open=btn(footer,t('Abrir tarefa ','Open task ')+x.task_id,async()=>{
   if(open.ariaBusy==='true')return
   open.ariaBusy='true'
   try{
    const model=rowSources.get(x)
    const task=model?(await linked(model,new Set(['task:'+x.task_id]))).find(r=>r.tipo==='task'&&r.id===x.task_id):taskById.get(x.task_id)
    if(!task)throw Error('Missing task')
    if(m.open&&body.isConnected)detail(task)
   }catch{open.title=t('Tarefa indisponível','Task unavailable');open.querySelector('span').textContent=t('Tentar abrir tarefa novamente','Retry opening task')}
   finally{open.ariaBusy='false'}
  },'','tasks')
 }
 if(x.routine)btn(footer,t('Histórico da rotina','Routine history'),()=>{
  const view=popup(x.routine,t('Eventos no período selecionado','Events in the selected period'),'reader')
  const rows=events().filter(e=>e.routine===x.routine&&Boolean(e._group?.model.simulation||simulatedEvent(e))===Boolean(simulated))
  feed(view.body,rows)
 },'','clock')
 if(x.event)copy(footer,t('Copiar ID','Copy ID'),x.event)
 if(x.routine&&!simulated)btn(footer,t('Controles da rotina','Routine controls'),()=>{document.querySelectorAll('dialog').forEach(dialog=>dialog.close());go(11,'routine:'+x.routine)},'','guard')
 const info=el(body,'details','actionRaw')
 el(info,'summary','',t('Registro do evento','Event record'))
 const {_receipt,_day,...record}=x
 el(info,'pre','',JSON.stringify(receipt?{...record,linked_receipt:receipt}:record,null,2))
}
function projectChoices(){
 return (P.work610?.choices||[]).map(x=>({...x,kind:'choice',at:x.updated_at||x.approved_at||x.created_at}))
}
function projectDecisionRows(){
 return matchRows(projectChoices()).concat(decisionRows()).sort(sortDate)
}
function choiceItem(list,x,renderRow){
 const states={
  approved:[t('Aprovada','Approved'),'Concluído'],pending:[t('Proposta','Proposed'),'Planejamento'],
  rejected:[t('Rejeitada','Rejected'),'Falhado'],superseded:[t('Substituída','Superseded'),'Cancelado'],
  revoked:[t('Revogada','Revoked'),'Cancelado'],inactive:[t('Inativa','Inactive'),'Cancelado']
 }
 const [label,color]=states[x.status==='approved'&&['superseded','revoked','inactive'].includes(x.validity)?x.validity:x.status]||[t('Registrada','Recorded'),'Planejamento']
 const area=({technology:t('Tecnologia','Technology'),finance:t('Finanças','Finance'),growth:'Growth',product:t('Produto','Product'),business:'Business',operations:t('Operações','Operations')})[x.area]||x.area
 const meta=[x.id,area,dt(x.at,true)].filter(Boolean).join(' · ')
 const open=()=>{
  const {body,h}=popup(x.title,null,'reader choiceReader','choice:'+x.id)
  const context=box(h.firstElementChild,'row choiceContext')
  badge(context,label,tone(color))
  if(area)small(context,area)
  copy(context,x.id,x.id)
  const action=context.lastElementChild
  action.title=action.ariaLabel=t('Copiar ID','Copy ID')+' · '+x.id
  brainLink630(context,'choice',x.id)
  const statement=box(body,'choiceStatement')
  const heading=x.status==='pending'?t('Proposta','Proposal'):x.status==='rejected'?t('Proposta rejeitada','Rejected proposal'):t('Decisão registrada','Recorded decision')
  el(statement,'h3','',heading)
  text(statement,x.text||t('Sem descrição registrada.','No description recorded.'),'reading')
  const facts=el(body,'dl','choiceDetails')
  function fact(label,value){
   const item=el(facts)
   el(item,'dt','',label)
   el(item,'dd','',value)
  }
  if(x.owner)fact(t('Responsável','Owner'),x.owner)
  if(x.impact)fact(t('Impacto','Impact'),decisionLabels('impact')[x.impact]?.[0]||t('Não informado','Not specified'))
  if(x.validity)fact(t('Vigência','Validity'),decisionLabels('validity')[x.validity]?.[0]||t('Não informada','Not specified'))
  if(x.created_at)fact(t('Registro','Recorded'),dt(x.created_at,true))
  if(x.approved_at||x.approved_by)fact(t('Aprovação','Approval'),[x.approved_by,x.approved_at&&dt(x.approved_at,true)].filter(Boolean).join(' · '))
  if(x.at&&x.at!==x.created_at&&x.at!==x.approved_at)fact(t('Atualização','Updated'),dt(x.at,true))
 }
 if(renderRow)return renderRow(list,x,open,label)
 const row=btn(list,'',open,'item choiceItem')
 const main=box(row,'')
 el(main,'b','',x.title)
 small(main,meta)
 badge(row,label,tone(color))
 icon(row,'arrow')
}
function feed(p,rows,renderRow,runs=false){
 if(archived(rows))return paged(p,rows,30,(host,page)=>feed(host,page,renderRow,runs))
 function add(x,title,description,open,status){
  if(renderRow)renderRow(list,x,open,status)
  else link(list,title,description,open,status)
 }
 const eventKinds={action:t('Ação','Action'),round:t('Decisão','Decision'),failure:t('Falha','Failure'),block:t('Bloqueio','Block'),reversal:t('Reversão','Reversal'),close:t('Fechamento','Closing')}
 const fields={goal:t('Meta','Goal'),signal:t('Sinal','Signal'),reason:t('Motivo','Reason'),decision:t('Decisão','Decision'),source:t('Fonte','Source'),next:t('Próximo passo','Next step'),expected:t('Efeito esperado','Expected effect'),due:t('Prazo','Deadline'),action:t('Ação','Action'),proof:t('Prova','Proof'),result:t('Resultado','Result'),routine:t('Rotina','Routine'),owner:t('Responsável','Owner'),business_key:'ID',verdict:t('Parecer','Verdict')}
 const list=box(p,'listing');let pos=0
 function more(){
  for(const x of rows.slice(pos,pos+25)){
   if(x.kind==='choice'){choiceItem(list,x,renderRow);continue}
   if(x.file)renderRow?renderRow(list,x,()=>memoryView(x),memoryStatus(x)):memoryItem(list,x)
   else{
    const receipt=eventReceipt(x)
    const status=x.example?'Concluído':x.kind==='failure'?'Falhado':x.kind==='block'?'Bloqueado':
     receipt?.state==='confirmed'?'Concluído':receipt?.state==='pending'?'Verificação':'Registrado'
    const type=x.kind==='round'&&(x.example||runs)?t('Execução de rotina','Routine run'):eventKinds[x.kind]||x.kind
    const action=actionKinds.has(x.kind)
    const title=action&&x.action?x.action:runs&&x.kind==='round'?x.routine:x.decision||x.reason||x.action||x.event
    add(x,title,[type,action&&x.event,x.owner||x.routine,dt(x.at,true)].filter(Boolean).join(' · '),()=>{
    if(action)return actionView(x,type,status,receipt)
    const {body}=popup(type,x.event+' · '+dt(x.at,true),'reader')
    for(const [k,title] of Object.entries(fields))if(x[k]!=null)stat(body,title,x[k])
    if(receipt)stat(body,t('Recibo','Receipt'),receipt.state,receipt.proof)
    if(x.routine&&!simulatedEvent(x))btn(body,t('Controles da rotina','Routine controls'),()=>{document.querySelectorAll('dialog').forEach(m=>m.close());go(11,'routine:'+x.routine)},'','guard')
    },status)
   }
  }
  pos+=25
  if(pos<rows.length){const b=btn(list,t('Mostrar mais','Show more'),()=>{b.remove();more()})}
 }
 more();if(!rows.length)empty(list)
}
function listFilters(panel,top,hint,draw){
 const reset=btn(top,t('Limpar período','Clear period'),()=>{
  Object.assign(state,{period:'all',start:'',end:''});render()
 },'clearPeriod')
 reset.disabled=state.period==='all'
 const fields=box(panel,'memoryFilters')
 const search=query(el(fields,'label','',t('Busca','Search')),hint,draw)
 const {start,end,period}=periodFields(fields,()=>{
  const message=periodError(period.value,start.value,end.value)
  warning.textContent=message
  reset.disabled=period.value==='all'
  for(const input of [start,end])input.setAttribute('aria-invalid',String(!!message))
  if(!message){
   Object.assign(state,{period:period.value,start:start.value,end:end.value})
   range=dates(state.period)
   header()
  }
  draw(true)
 })
 period.id=state.tab===3?'memoryPeriod':'period'
 const warning=el(panel,'small','periodWarning')
 warning.id=state.tab===3?'memoryRangeWarning':'rangeWarning';warning.setAttribute('role','status')
 for(const input of [start,end])input.setAttribute('aria-describedby',warning.id)
 return {search,warning}
}
function simulatedFile(file){
 return rowSources.get(file)?.simulation||P.context.simulation
}
function contextCsv(){
 return csvExport('ZAIP-AIOS-contexto.csv',
  [t('Arquivo','File'),t('Pasta','Folder'),t('Caminho','Path'),t('Tamanho (bytes)','Size (bytes)'),t('Atualizado em','Updated at'),t('Origem','Source')],
  file=>{
   const parts=file.path.split('/'),name=parts.pop(),sim=simulatedFile(file)
   return [name,parts.join('/'),sim?file.path:'.agents/context/'+file.path,file.size,file.at,sim?t('Simulação','Simulation'):t('Projeto','Project')]
  })
}
function memoryCsv(){
 const names=kinds()
 return csvExport('ZAIP-AIOS-memorias.csv',
  [t('Data e hora','Date and time'),t('Tipo','Type'),t('Resumo','Summary'),t('Estado','Status'),t('Tarefa','Task'),t('Conversa','Conversation'),t('Arquivo','File'),t('Origem','Source')],
  x=>[x.at,names[x.kind]||x.kind,x.text,memoryInfo(x).label||statusLabel(memoryRecordStatus(x)),x.task,x.chat,x.file,rowSources.get(x)?.simulation?t('Simulação','Simulation'):t('Projeto','Project')])
}
function logPage(index){
 if(index===6&&![d.events,demo.events].some(rows=>rows.some(x=>actionKinds.has(x.kind))))return pageEmpty(v)
 const p=box(v,'card stack logPanel')
 const memory=index===3
 const setExport=memory?memoryCsv():null
 const top=box(p,'row spread')
 const labels=memory&&{'':t('Tudo','All'),...kinds()}
 if(memory){
  seg(top,labels,state.mem,k=>{state.mem=k;render()})
  small(p,t('Insights, aprendizados e perguntas salvos exigem uma análise de origem.','Saved insights, learnings and questions require a source analysis.'))
 }
 const count=small(top,'')
 const hint=index===7?t('Buscar por decisão, ID, área ou responsável','Search by decision, ID, area or owner'):t('Buscar por assunto, ID, agente ou rotina','Find by subject, ID, agent or routine')
 const {search,warning}=listFilters(p,top,hint,draw)
 const list=box(p,'')
 const origin=memory?pick(p,{'':t('Todas as análises de origem','All source analyses'),...Object.fromEntries(P.memories.filter(x=>x.kind==='analyses'&&x.analysisKey).map(x=>[x.analysisKey,x.analysisKey+' · '+x.title]))},'',()=>draw(true),t('Análise de origem','Source analysis')):null
 const getItems=memory?records:index===6?actions:projectDecisionRows
 let items
 function draw(refresh=false){
  list.replaceChildren()
  if(warning.textContent){
   setExport?.([])
   if(count)count.textContent=''
   return
  }
  if(refresh||!items){
   items=getItems()
   if(origin?.value)items=items.filter(x=>x.analysisKey===origin.value)
   if(memory){
    const totals=new Map()
    for(const row of items)totals.set(row.kind,(totals.get(row.kind)||0)+(row._weight||1))
    const buttons=top.querySelectorAll('.seg button')
    Object.entries(labels).forEach(([key,label],i)=>{
     buttons[i].setAttribute('aria-label',label)
     buttons[i].textContent=label+' · '+fmt(key?totals.get(key)||0:weight(items))
    })
   }
  }
  const subset=memory&&state.mem?items.filter(x=>x.kind===state.mem):items
  count.textContent=''
  setExport?.([])
  filtered(list,subset,search.value,found=>{
   const n=weight(found)
   count.textContent=fmt(n)+(n===1?t(' registro no período',' record in period'):t(' registros no período',' records in period'))
   setExport?.(found)
   if(found.length)return feed(list,found)
   const hasData=memory?P.memories.length:index===6||
    P.work610?.choices?.length||P.memories.some(x=>x.kind==='decisions')||d.events.some(x=>!x.example&&['round','decision'].includes(x.kind))
   pageEmpty(list,{filtered:hasData,period:!items.length&&hasData&&!search.value.trim()&&!(memory&&state.mem),reset:clearListFilters})
  })
 }
 draw()
}
 function fileRow(parent,file){
  const row=box(parent,'ctxFile')
  const left=box(row,'ctxName')
  const parts=file.path.split('/'),name=parts.at(-1)
  const readable=/\.(md|txt|csv|json|pdf|png|jpe?g|webp|gif|mp[34]|webm|wav|ogg|docx|xlsx|pptx)$/i.test(name)
  const safe=parts.every(k=>k&&k!=='.'&&k!=='..'&&!/[\\:]/.test(k))
  if(simulatedFile(file)){
   const open=btn(left,name,()=>{
    const {body}=popup(name,file.path,'reader')
    const content=file.body||['# '+name,file.path,file.owner,file.at].join('\n\n')
    const actions=box(body,'row')
    copy(actions,t('Copiar conteúdo','Copy contents'),content)
    btn(actions,t('Baixar Markdown','Download Markdown'),()=>download(name,content,'text/markdown;charset=utf-8'),'','download')
    el(body,'pre','',content)
   },'ctxOpen')
   open.setAttribute('aria-haspopup','dialog')
   icon(open,'arrow',15)
   small(left,t('Simulação','Simulation')+' · '+file.path)
   small(row,(file.body?fmt(file.size)+' B · ':'')+dt(file.at,true))
   return
  }
  if(readable&&safe){
   const a=el(left,'a','',name)
   a.href='../context/'+parts.map(encodeURIComponent).join('/')
   a.target='_blank';a.rel='noopener noreferrer'
   a.title=t('Abrir arquivo local','Open local file')
   icon(a,'arrow',15)
  }else el(left,'b','',name)
  small(left,'.agents/context/'+file.path)
  const meta=box(row,'row')
  small(meta,fmt(file.size)+' B · '+dt(file.at,true))
  copy(meta,t('Copiar caminho','Copy path'),'.agents/context/'+file.path)
 }
function contextPage(){
 const setExport=contextCsv()
 const {files,folders}=P.context||{files:[],folders:[]}
 const areas=folders.filter(path=>!path.includes('/'))
 const selected=areas.includes(state.folder)?state.folder:''
 const panel=box(v,'card stack contextBrowser')
 const top=box(panel,'row spread')
 const base=box(top,'row')
 icon(base,'folder');el(base,'b','mono','.agents/context/')
 const summary=small(top,'')
 const bar=box(panel,'row spread')
 const filters=box(bar,'seg')
 for(const key of ['',...areas]){
  const b=btn(filters,key||t('Tudo','All'),()=>{state.folder=key;render()},selected===key?'active':'')
  b.setAttribute('aria-pressed',String(key===selected))
 }
 const {search,warning}=listFilters(panel,bar,t('Buscar por nome de arquivo ou pasta','Search by file or folder name'),draw)
 const result=box(panel,'contextTree')
 // O índice paginado contém só a primeira parte do caminho. Monte a raiz
 // com essas contagens e resolva as subpastas apenas ao abrir uma área.
 function branch(){return {dirs:new Map(),files:[],count:0}}
 function descend(node,parts,n=0){
  node.count+=n
  for(const key of parts){
   if(!node.dirs.has(key))node.dirs.set(key,branch())
   node=node.dirs.get(key)
   node.count+=n
  }
  return node
 }
 function insert(root,file,depth){
  const parts=file.path.split('/').slice(depth,-1)
  descend(root,parts,file._weight||1).files.push(file)
 }
 function showCount(n){
  summary.textContent=fmt(n)+(n===1?t(' arquivo no período',' file in period'):t(' arquivos no período',' files in period'))
 }
 function drawTree(parent,node,query){
  for(const [name,child] of [...node.dirs].sort(([a],[b])=>a.localeCompare(b,locale()))){
   const group=el(parent,'details'),head=el(group,'summary')
   icon(head,'down',16);icon(head,'folder',18);el(head,'span','',name);badge(head,fmt(child.count))
   const contents=box(group,'ctxContents')
   let loaded=false
   function expand(){
    if(!group.open||loaded)return
    loaded=true
    if(child.pending)resolvePaths(contents,child.pending,'',name)
    else drawTree(contents,child,query)
   }
   group.ontoggle=expand
   group.open=!!(query||selected)
   expand()
  }
  if(node.files.length){
   const paint=(host,page)=>{for(const file of page)fileRow(host,file)}
   if(archived(node.files)||node.files.length>50)paged(parent,node.files,50,paint)
   else paint(parent,node.files)
  }
  if(parent===result&&!node.count){
   pageEmpty(parent,{filtered:files.length,period:files.length&&!query&&!selected,reset:clearListFilters})
  }else if(!parent.children.length)empty(parent,t('Nenhum arquivo encontrado.','No files found.'))
 }
 async function resolvePaths(parent,rows,q,area){
  const progress=document.createElement('progress')
  progress.setAttribute('aria-label',t('Lendo pastas','Reading folders'))
  parent.replaceChildren(progress)
  const valid=()=>progress.isConnected
  const root=branch()
  if(area&&!range[0]&&!range[1]){
   for(const path of folders)if(path.startsWith(area+'/'))descend(root,path.split('/').slice(1))
  }
  try{
   for await(const file of scan(rows,progress,valid)){
    if(!q||match(file.path,q))insert(root,file,area?1:0)
   }
  }catch{
   if(valid())pageError(parent,()=>resolvePaths(parent,rows,q,area))
   return
  }
  if(!valid())return
  progress.remove()
  if(q)showCount(root.count)
  drawTree(parent,root,q)
 }
 function draw(){
  result.replaceChildren()
  if(warning.textContent){setExport([]);summary.textContent='';return}
  const inPeriod=files.filter(x=>within(x.at)&&(!selected||x.path===selected||x.path.startsWith(selected+'/')))
  const q=search.value.trim()
  setExport(inPeriod,q?file=>match(file.path,q):null)
  if(q){
   summary.textContent=t('Buscando…','Searching…')
   return resolvePaths(result,inPeriod,q,'')
  }
  const root=branch()
  const pending=new Map()
  for(const file of inPeriod){
   if(file._group&&(areas.includes(file.path)||file._group.model.simulation||P.context.simulation)){
    pending.set(file.path,[])
   }
  }
  if(!range[0]&&!range[1]){
   for(const path of folders)if(!selected||path.split('/')[0]===selected)descend(root,path.split('/'))
  }
  for(const file of inPeriod.slice().sort(sortDate)){
   const area=file.path.split('/')[0]
   if(pending.has(area)){
    const child=descend(root,[area],file._weight||1)
    child.pending=pending.get(area)
    child.pending.push(file)
   }else insert(root,file,0)
  }
  showCount(root.count)
  drawTree(result,root,'')
 }
 draw()
}
const portraits=__PORTRAITS__
const directory=__AGENT_DIRECTORY__
function agentFace(parent,x){
 const face=el(parent,'span','agentFace',x.name.slice(0,1))
 face.setAttribute('aria-hidden','true')
 if(portraits[x.name]){
  const photo=el(face,'img')
  photo.alt=''
  photo.onerror=()=>photo.remove()
  photo.src='data:image/webp;base64,'+portraits[x.name]
 }
}
const agentTitle=x=>en()&&directory.people[x.name]?.title||x.title
const agentSquad=x=>en()&&directory.squads[x.squad]||d.squads[x.squad]||x.squad
const agentArea=tribe=>en()&&tribe==='Produto'?'Product':tribe
function agentProfile(x){
 const title=t('Perfil do agente','Agent profile')
 const {m,body}=popup(title,'','agentProfile')
 m.setAttribute('aria-label',title+' · '+x.name)
 const info=directory.people[x.name]
 const tone={Growth:'#72e4ff',Ops:'#94e6bd',Produto:'#ffc49b',Tech:'#b7b6ff',Finance:'#f5cf79'}[x.tribe]||'var(--sky)'
 m.style.setProperty('--accent',tone)
 const left=box(body,''),head=box(left,'profileIntro')
 agentFace(head,x)
 const intro=box(head,'')
 el(intro,'h3','',x.name)
 text(intro,agentTitle(x),'profileRole')
 text(intro,agentArea(x.tribe)+' / '+agentSquad(x),'muted')
 if(!info){empty(left,t('Ficha detalhada indisponível.','Detailed profile unavailable.'));return}
 function section(label,count){
  const panel=el(left,'details'),summary=el(panel,'summary')
  el(summary,'span','',label)
  if(count!=null)badge(summary,count,tone)
  icon(summary,'down')
  return panel
 }
 text(section(t('Descrição','Description')),t(...info.summary))
 const duties=el(section(t('Responsabilidades','Responsibilities')),'ul')
 for(const duty of info.duties)el(duties,'li','',t(...duty))
 const methods=el(section(t('Skills da especialidade','Specialty skills'),info.methods.length),'ul')
 for(const id of info.methods){
  const label=directory.methods[id]
  const li=el(methods,'li','',label?t(...label):id.replaceAll('-',' '))
  el(li,'code','',id)
 }
 const team=d.team.filter(y=>info.scope==='company'||(info.scope==='tribe'?y.tribe===x.tribe:y.squad===x.squad))
 const squads=[...new Map(team.map(y=>[y.squad,agentSquad(y)])).values()]
 const groups=el(section('Squads',squads.length),'ul')
 for(const squad of squads)el(groups,'li','',squad)
 const members=section(t('Agentes de IA','AI agents'),team.length)
 for(const y of team){
  const item=box(members,'profileMember')
  agentFace(item,y)
  const name=box(item,'')
  el(name,'b','',y.name)
  small(name,agentTitle(y))
 }
 const tools=box(body,'profileTools')
 const heading=el(tools,'h3','row',t('Plugins e integrações','Plugins and integrations'))
 badge(heading,info.plugins.length+info.zaip.length+info.suggestions.length,tone)
 function chips(label,ids,zaip=false){
  if(!ids.length)return
  el(tools,'h4','',label)
  const list=el(tools,'ul')
  for(const id of ids){
   const chip=el(list,'li'),logo=el(chip,'img')
   logo.alt=''
   logo.src='data:image/png;base64,'+directory.icons[zaip?'zaip':id]
   el(chip,'span','',zaip?id:directory.plugins[id])
  }
 }
 chips(t('Plugins da especialidade','Specialty plugins'),info.plugins)
 chips(t('Plugins especialistas da Zaip','Zaip specialist plugins'),info.zaip,true)
 chips(t('Outras integrações sugeridas','Other suggested integrations'),info.suggestions)
 small(tools,t('As sugestões do perfil não indicam quais ferramentas estão conectadas.','Profile suggestions do not indicate which tools are connected.'))
}
function team(){
 const search=query($('tools'),t('Buscar agente ou squad','Find agent or squad'),draw)
 const divisions=[...new Set(d.team.map(x=>x.tribe))]
 seg(v,{'':t('Todas as áreas','All divisions'),...Object.fromEntries(divisions.map(k=>[k,agentArea(k)]))},state.area,k=>{state.area=k;render()})
 const grid=box(v,'grid')
 function draw(){
  grid.replaceChildren()
  const groups630=new Map()
  for(const x of d.team.filter(x=>(!state.area||x.tribe===state.area)&&match([x.name,x.title,x.tribe,d.squads[x.squad],agentTitle(x),agentSquad(x),agentArea(x.tribe)],search.value))){
   const r=visibleRoutines().filter(r=>r.owner===x.name)
   const list=events().filter(e=>e.owner===x.name||r.some(row=>row.id===e.routine))
   if(!groups630.has(x.tribe)){
    const fold=el(grid,'details','card agents630')
    fold.open=true
    el(fold,'summary','',agentArea(x.tribe))
    groups630.set(x.tribe,box(fold,'grid'))
   }
   const a=box(groups630.get(x.tribe),'card agentCard'),head=box(a,'agentHead')
   agentFace(head,x)
   const info=box(head,''),name=box(info,'row')
   el(name,'h2','',x.name);badge(name,agentArea(x.tribe))
   const open=btn(name,'',()=>agentProfile(x),'profileOpen','arrow')
   open.setAttribute('aria-label',t('Ver perfil de ','View profile of ')+x.name)
   open.setAttribute('aria-haspopup','dialog')
   text(info,agentTitle(x),'muted')
   small(a,agentSquad(x))
   const f=box(a,'sep agentMetrics')
   const owned=visibleTasks().filter(q=>norm(q.owner)===norm(x.name)||norm(q.attempts?.at(-1)?.executor)===norm(x.name))
   function metric(glyph,count,label,open){
    const button=btn(f,'',open)
    button.title=button.ariaLabel=x.name+' · '+label+' · '+fmt(count)
    button.setAttribute('aria-haspopup','dialog')
    const value=el(button,'strong')
    icon(value,glyph,15)
    el(value,'span','',compact(count))
    el(button,'span','',label)
   }
   metric('tasks',weight(owned),t('Tarefas','Tasks'),()=>drill(x.name,owned,'tasks'))
   metric('clock',r.length,t('Rotinas','Routines'),()=>{const {body}=popup(x.name,x.title,'reader');routineList(body,r)})
   metric('actions',weight(list),t('Eventos','Events'),()=>{const {body}=popup(x.name,x.title,'reader');feed(body,list)})
  }
  if(!grid.children.length)pageEmpty(grid,{filtered:d.team.length,reset:()=>{state.area='';state.q='';render()}})
 }
 draw()
}
function activityButtons(bar,title,log){
 for(const [kind,label] of [['round',t('execuções','runs')],['action',t('ações','actions')]]){
  const rows=log.filter(x=>x.kind===kind).sort(sortDate)
  btn(bar,fmt(rows.length)+' '+label,()=>{const {body}=popup(title,label,'reader');feed(body,rows,null,true)})
 }
}
function routineList(p,rs){
 if(!rs.length){
  if(p===v)return pageEmpty(p,{filtered:demo.routines.length,period:demo.routines.length})
  return empty(p,t('Nenhuma rotina vinculada.','No linked routines.'))
 }
 for(const r of rs){
  const a=card(p,r.id,[r.owner,r.schedule,r.account].filter(Boolean).join(' · '))
  if(r.example){
   const log=exampleEvents().filter(x=>x.routine===r.id)
   const runs=log.filter(x=>x.kind==='round')
   badge(a,t('Encerrada','Closed'),'#94a3b8')
   const bar=box(a,'row sep')
   activityButtons(bar,r.id,log)
   small(a,t('Última execução','Last run')+' · '+dt(runs.at(-1)?.at,true))
   continue
  }
  badge(a,r.enabled?t('Habilitada na política','Enabled in policy'):t('Desativada','Disabled'),r.enabled?'#34d399':'#94a3b8')
  small(a,[r.mode,r.goal,r.campaign].filter(Boolean).join(' · '))
  const list=events().filter(x=>x.routine===r.id)
  const bar=box(a,'row sep')
  btn(bar,weight(list)+' '+t('eventos','events'),()=>{const {body}=popup(r.id,r.schedule,'reader');feed(body,list)})
  btn(bar,t('Intervir','Intervene'),()=>{document.querySelectorAll('dialog').forEach(m=>m.close());go(11,'routine:'+r.id)},'','guard')
  small(a,t('Último evento','Last event')+' · '+dt(r.last,true))
 }
}
function goals(){
 if(!visibleGoals().length)return pageEmpty(v,{filtered:demo.goals.length,period:demo.goals.length})
 for(const g of visibleGoals()){
  const a=card(v,g.id,g.owner+' · '+g.source)
  if(g.example){
   const report=demo.reports[g.id]
   const days=report.days.filter(x=>within(x.day))
   const actual=days.reduce((sum,x)=>sum+x.recognized,0)/report.factor
   const complete=days.length===g.duration
   const status=!complete?t('Período parcial','Partial period'):actual>=g.target?t('Atingida','Reached'):t('Encerrada','Closed')
   badge(a,status+' · '+percent(actual,g.target),actual>=g.target?'#34d399':'#ffb86b')
   const grid=box(a,'stats sep')
   stat(grid,t('Receita-alvo','Revenue target'),money(g.target))
   stat(grid,t('Realizado no período','Actual in period'),money(actual))
   stat(grid,t('Falta para a meta','Remaining'),money(Math.max(0,g.target-actual)))
   stat(grid,t('Ciclo','Cycle'),g.duration+t(' dias',' days'),dt(g.first)+' – '+dt(g.last))
   progress(a,100*actual/g.target)
   const bar=box(a,'row sep')
   btn(bar,t('Destacar na visão geral','Feature in overview'),()=>{state.goal=g.id;state.campaign='';go(0)},'','overview')
   activityButtons(bar,g.source,exampleEvents().filter(x=>x.goal===g.id))
   btn(bar,t('Ver campanhas','View campaigns'),()=>{state.goal=g.id;state.campaign='';go(9)},'','campaign')
   continue
  }
  const active=Date.parse(g.start)<=Date.now()&&Date.parse(g.end)>Date.now()&&g.status==='approved'
  badge(a,active?t('Vigente','Active'):t('Fora de vigência ou pendente','Expired or pending'),active?'#34d399':'#ffb86b')
  const grid=box(a,'stats sep')
  stat(grid,g.metric==='recognized'?t('Receita-alvo','Revenue target'):g.metric,['USD','BRL','EUR'].includes(g.unit)?money(g.target,g.unit):fmt(g.target)+' '+g.unit)
  stat(grid,t('Início','Start'),dt(g.start,true));stat(grid,t('Prazo','Deadline'),dt(g.end,true))
  btn(a,t('Ver campanhas','View campaigns'),()=>{state.goal=g.id;state.campaign='';go(9)},'','campaign')
 }
}
function finance(campaigns){
 if(!campaigns&&s.budget){
  if(!isFresh())text(v,t('Saldo da última leitura. Confira no executor protegido.','Last available balance. Check the protected executor.'),'warn')
  const g=box(v,'stats')
  for(const [k,name] of [['daily',t('Dia','Day')],['weekly',t('Semana','Week')],['monthly',t('Mês','Month')]]){
   const b=s.budget[k];if(b)stat(g,name+' · '+t('saldo atual','current balance'),cash(b.free),t('Teto ','Limit ')+cash(b.limit)+t(' · reservado ',' · held ')+cash(b.held))
  }
 }
 const available=visibleReports()
 const selected=campaigns&&state.goal&&available.some(([,r])=>r.goal===state.goal)
 const scope=selected?available.filter(([,r])=>r.goal===state.goal):available
 if(!scope.length)return pageEmpty(v,{filtered:demo.goals.length,period:demo.goals.length})
 if(selected)btn($('tools'),t('Todas as metas','All goals'),()=>{state.goal='';state.campaign='';render()})
 for(const [id,r] of scope){
  const a=card(v,r.campaign,r.account+' · '+r.goal)
  const days=r.days.filter(x=>x.complete&&within(x.day))
  const sum=k=>days.length?days.reduce((n,x)=>n+x[k],0)/(r.factor||100):null
  const g=box(a,'stats sep')
  stat(g,t('Receita reconhecida','Recognized revenue'),money(sum('recognized')))
  stat(g,t('Recebimentos','Payments received'),money(sum('received')))
  stat(g,t('Estornos','Refunds'),money(sum('refunds')))
  stat(g,t('Contribuição','Contribution'),money(sum('contribution')))
  const total=r.total
  if(total.forecast!=null){
   const unit=d.goals.find(g=>g.id===r.goal)?.unit
   stat(g,t('Projeção do ciclo','Cycle forecast'),unit===d.currency?money(total.forecast/r.factor):fmt(total.forecast))
  }
  const f=box(a,'row sep')
  const incomplete=r.days.filter(x=>!x.complete&&within(x.day)).length
  if(!days.length){
   const note=box(a,'reportNote')
   icon(note,'date',17)
   text(note,t('Sem fechamentos confirmados no período.','No confirmed closings in this period.'))
   if(r.days.some(x=>x.complete))btn(note,t('Ver todos os períodos','Show all dates'),clearDates)
  }
  btn(f,days.length+' '+t('fechamentos confirmados','confirmed closings'),()=>{
   const {body}=popup(r.campaign,r.goal,'reader')
   for(const x of days.slice().reverse())stat(body,dt(x.day),money(x.recognized/r.factor),[x.source,x.proof].join(' · '))
   if(!days.length)empty(body)
  })
  small(f,incomplete+t(' preliminares · ',' preliminary · ')+total.missing+t(' dias sem fechamento no ciclo',' missing days in cycle'))
  if(campaigns)btn(f,t('Destacar na visão geral','Feature in overview'),()=>{state.goal=r.goal;state.campaign=id;go(0)},'','overview')
 }
}
function order(obj){
 if(!isFresh()){ $('notice').textContent=t('Atualize a leitura no executor protegido.','Refresh the protected executor status.');return }
 jsonFile('zaip-ordem-'+obj.op+'.json',{...obj,authority:s.authority,revision:s.revision,business:d.business})
 $('notice').textContent=t('Pedido gerado, ainda sem efeito. Confirme no executor protegido e atualize a leitura.','Request created. No effect until the owner confirms in the protected executor. Refresh the status after approval.')
}
function receiptState(state){
 const states={
  confirmed:[t('Confirmado','Confirmed'),'#34d399'],
  pending:[t('Pendente','Pending'),'#ffc02d'],
  'not-applied':[t('Não aplicado','Not applied'),'#fb8792']
 }
 return Object.hasOwn(states,state)?states[state]:[state||t('Indefinido','Unknown'),'#94a3b8']
}
// Consulta somente as páginas da mesma origem e rotina. A confirmação pode chegar em outro dia.
async function receiptAction(x,valid){
 if(!x.routine||!(x.ref||x.event))return
 const model=rowSources.get(x)
 if(model?.format===2){
  const rows=await linked(model,new Set([x.ref,x.event].filter(Boolean).map(k=>'receipt:'+k)))
  return rows.find(e=>e.routine===x.routine&&actionKinds.has(e.kind)&&(e.receipt?e.receipt===x.ref:e.business_key===x.event))
 }
 const day=x._day||calendar(x.updated)
 const near=[],others=[]
 for(const e of d.events){
  if(e.routine!==x.routine||e._group?.model!==model||!actionKinds.has(e.kind))continue
  if(e.at===day)near.push(e)
  else others.push(e)
 }
 for(const rows of [near,others]){
  for await(const e of scan(rows,null,valid)){
   if(e.receipt?e.receipt===x.ref:x.event&&e.business_key===x.event)return e
  }
 }
}
function receiptView(x){
 const {m,body}=popup(t('Detalhes do recibo','Receipt details'),[x.routine,dt(x.updated,true)].filter(Boolean).join(' · '),'receiptView')
 const head=box(body,'row receiptSummary')
 badge(head,...receiptState(x.state))
 if(simulatedEvent(x))badge(head,t('Simulação','Simulation'))
 const states={
  confirmed:t('A aplicação foi confirmada no registro da operação.','The operation record confirms the action was applied.'),
  pending:t('Aguardando confirmação. Confira o resultado no destino antes de repetir a ação.','Awaiting confirmation. Check the destination before repeating the action.'),
  'not-applied':t('A operação registrou que a ação não foi aplicada.','The operation recorded that the action was not applied.')
 }
 if(Object.hasOwn(states,x.state))text(head,states[x.state])
 const facts=box(body,'receiptFacts')
 function field(label,value){
  const col=box(facts,'actionField')
  el(col,'span','tiny',label)
  text(col,value)
 }
 field(t('Evento','Event'),x.event||'—')
 field(t('Comprovante','Proof'),x.proof||t('Sem comprovante registrado','No proof recorded'))
 if(x.ref)field(t('Referência','Reference'),x.ref)
 if(x.owner)field(t('Responsável','Owner'),x.owner)
 if(Number.isFinite(x.reserved))field(t('Valor reservado','Reserved amount'),cash(x.reserved))
 if(Number.isFinite(x.actual))field(t('Custo efetivo','Actual cost'),cash(x.actual))
 const section=box(body,'receiptSource')
 section.setAttribute('aria-live','polite')
 async function resolve(){
  section.replaceChildren()
  small(section,t('Buscando ação vinculada…','Looking up the linked action…'))
  try{
   const event=await receiptAction(x,()=>m.open)
   if(!m.open)return
   section.replaceChildren()
   if(!event){
    small(section,t('Nenhuma ação vinculada foi encontrada no histórico local.','No linked action was found in the local history.'))
    return
   }
   el(section,'h3','',t('Ação vinculada','Linked action'))
   feed(section,[event],(list,row,open,status)=>{
    const label=[row.owner,row.event,row.task_id,dt(row.at,true)].filter(Boolean).join(' · ')
    link(list,row.action||row.reason||row.event,label,open,status)
   })
   if(event.result)text(section,event.result,'muted')
  }catch{if(m.open)pageError(section,resolve)}
 }
 resolve()
 const tools=box(body,'row actionLinks')
 if(x.event)copy(tools,t('Copiar evento','Copy event'),x.event)
 if(x.proof)copy(tools,t('Copiar comprovante','Copy proof'),x.proof)
 if(x.ref)copy(tools,t('Copiar referência','Copy reference'),x.ref)
 const info=el(body,'details','actionRaw')
 el(info,'summary','',t('Registro do recibo','Receipt record'))
 const {_day,...record}=x
 el(info,'pre','',JSON.stringify(record,null,2))
}
function receiptList(parent,receipts){
 const list=box(parent,'receiptList')
 if(!receipts.length)return empty(list,t('Nenhum recibo no período selecionado.','No receipts in the selected period.'))
 const headings=[t('Rotina','Routine'),t('Atualização','Updated'),t('Evento','Event'),t('Comprovante','Proof'),t('Status','Status')]
 const header=box(list,'receiptHead tiny')
 header.setAttribute('aria-hidden','true')
 for(const label of headings)el(header,'span','',label)
 paged(list,receipts,30,(host,page)=>{
  for(const x of page){
   const row=btn(host,'',()=>receiptView(x),'receiptRow')
   row.setAttribute('aria-haspopup','dialog')
   const routine=el(row,'span','receiptRoutine')
   icon(routine,'clock',16)
   el(routine,'b','',x.routine||'—')
   el(row,'span','receiptTime',dt(x.updated,true))
   for(const [i,value] of [[2,x.event],[3,x.proof]]){
    const field=el(row,'span','receiptField')
    el(field,'span','tiny',headings[i])
    el(field,'code','',value||'—')
   }
   const [label,tone]=receiptState(x.state)
   const end=el(row,'span','receiptEnd')
   badge(end,label,tone)
   icon(end,'arrow',16)
  }
 })
}
function executorGuide(){
 const {body}=popup(t('Como atualizar a leitura','How to refresh the status'),t('Executor protegido','Protected executor'),'reader govGuide')
 const step=(title,description,command)=>{
  const panel=box(body,'card govRecord')
  el(panel,'h3','',title)
  text(panel,description,'muted')
  if(command){
   el(panel,'code','mono',command)
   copy(panel,t('Copiar comando','Copy command'),command)
  }
 }
 step(t('1. Confira a configuração','1. Check configuration'),
  t('O titular precisa configurar o executor fora do projeto e aprovar a política e os limites. Se você só usa o painel local, pode consultar a auditoria sem ativar rotinas.','The owner must set up the executor outside the project and approve the policy and limits. Local audits work without enabling routines.'))
 const guide=box(body,'govRecord')
 small(guide,t('Localize o guia em .agents ou na pasta do plugin instalado.','Locate the guide under .agents or in the installed plugin directory.'))
 copy(guide,t('Copiar caminho relativo do guia','Copy relative guide path'),'skills/ativar-operacao-autonoma/references/governance.md')
 step(t('2. Obtenha uma leitura recente','2. Get a recent status'),
  t('Na pasta protegida, o titular consulta o estado e transfere apenas o JSON de saída pelo canal autorizado. Salve-o em .local/leitura.json no projeto. Mantenha a chave privada fora do projeto e do navegador.','In the protected directory, the owner retrieves the status and transfers only the output JSON through the authorized channel. Save it as .local/leitura.json in the project. Keep the private key outside the project and browser.'),
  'python -I gate.py status')
 step(t('3. Atualize o painel','3. Update the dashboard'),
  t('Na raiz do projeto, use Python 3.11 ou superior. O comando confere o projeto, a política e as metas. Feche esta janela para o painel detectar a atualização. A leitura vale por cinco minutos.','From the project root, use Python 3.11 or later. The command checks the project, policy and goals. Close this dialog to detect the update. Status is valid for five minutes.'),
  'python -B .agents/skills/ativar-operacao-autonoma/scripts/admin.py render --project . --status .local/leitura.json')
 const alternative=el(body,'details','govRecord')
 el(alternative,'summary','',t('O projeto não tem a pasta .agents/skills?','Project has no .agents/skills folder?'))
 text(alternative,t('Use o mesmo comando na raiz do projeto. Substitua PASTA_DO_PLUGIN pelo caminho da instalação verificada que contém a pasta skills.','Run the command from the project root. Replace PASTA_DO_PLUGIN with the verified installation directory containing the skills folder.'))
 const command='python -B "PASTA_DO_PLUGIN/skills/ativar-operacao-autonoma/scripts/admin.py" render --project . --status .local/leitura.json'
 el(alternative,'code','mono',command)
 copy(alternative,t('Copiar modelo do comando','Copy command template'),command)
 step(t('4. Confirme cada intervenção','4. Confirm each intervention'),
  t('Pausar ou retomar gera um pedido. O titular confere e assina na pasta protegida e depois envia uma nova leitura. Nenhum pedido é aplicado pelo navegador.','Pausing or resuming creates a request. The owner reviews and signs it in the protected directory and sends a new status. The browser cannot apply requests.'),
  'python -I owner.py intervene')
}
function updateExecutorState(){
 const panel=v.querySelector('.controlPanel')
 if(!panel)return
 const fresh=isFresh()
 const label=panel.querySelector('.executorState')
 label.textContent=!s.authority?t('Somente consulta','Read only'):fresh?t('Leitura atual','Current status'):t('Leitura vencida','Expired status')
 label.style.setProperty('--tone',fresh?'#6bdcb8':s.authority?'#ffc02d':'#a5b8cf')
 panel.querySelector('.executorHint').textContent=!s.authority?
  t('Sem leitura do executor. Os pedidos de pausa e retomada ficam indisponíveis.','No executor status. Pause and resume requests are unavailable.'):
  fresh?t('O painel gera pedidos. Somente o titular pode confirmá-los no executor protegido.','The dashboard creates requests. Only the owner can confirm them in the protected executor.'):
   t('Dados da última leitura. Atualize o estado do executor para gerar novos pedidos.','Showing the last status. Refresh the executor status to create new requests.')
 document.querySelectorAll('[data-executor-order]').forEach(b=>b.disabled=!fresh)
}
function runHistory630(host,events){
 const runs=events.filter(x=>x.routine&&['round','failure','block','close','action'].includes(x.kind))
 const fold=el(host,'details','reviewFold runHistory630')
 el(fold,'summary','',t('Histórico de rotinas','Routine history')+' · '+fmt(weight(runs)))
 fold.open=!!runs.length
 small(fold,t('A política permite executar. Confirme o agendamento no Codex. Cada linha mostra um evento registrado.','Policy allows runs. Verify schedules in Codex. Each row represents one recorded event.'))
 if(!runs.length)return empty(fold,t('Nenhum evento de rotina no período.','No routine events in this period.'))
 paged(fold,runs,12,(list,rows)=>{
  for(const x of rows){
   const duration=x.duration_ms??(Date.parse(x.finished_at)-Date.parse(x.started_at))
   const elapsed=Number.isFinite(duration)&&duration>=0?(duration/1000).toLocaleString(locale())+' s':'—'
   const failure=['failure','block'].includes(x.kind)
   const label=failure?t('Falha ou bloqueio','Failure or block'):x.kind==='round'?t('Execução','Run'):x.kind==='close'?t('Fechamento','Close'):t('Ação','Action')
   const status=eventReceipt(x)?.state
   const note=x.result||x.reason||x.decision||x.action||status||'—'
   link(list,x.routine+' · '+label,[dt(x.at,true),x.event,t('Duração','Duration')+' '+elapsed,note].filter(Boolean).join(' · '),()=>{
    const {body}=popup(x.routine,dt(x.at,true),'reader')
    feed(body,[x],null,true)
   },failure?'Falhado':'Registrado')
  }
 })
}
function governance(){
 const a=box(v,'card controlPanel')
 const summary=box(a,'autonomySummary')
 const policy=box(summary,'policyInfo')
 const head=box(policy,'row')
 icon(head,'guard',19)
 el(head,'h2','',t('Autonomia','Automation'))
 const enabled=d.projectEnabled&&d.policyEnabled
 badge(head,enabled?t('Política habilitada','Policy enabled'):t('Desativada','Off'),enabled?'#6bdcb8':'#a5b8cf')
 text(policy,!d.projectEnabled?t('O projeto está desativado. O histórico local continua disponível.','The project is disabled. Local history remains available.'):
  !enabled?t('O acompanhamento é manual. Para automatizar, autorize a política e confirme o agendamento de cada rotina.','Tracking is manual. To automate, authorize the policy and check each routine’s schedule.'):
  t('Confira os agendamentos em Rotinas e os resultados nos recibos abaixo.','Check schedules in Routines and results in the receipts below.'),'muted')
 btn(policy,t('Ver rotinas','View routines'),()=>go(5),'','clock')
 const executor=box(summary,'executorInfo')
 const heading=box(executor,'row')
 icon(heading,'actions',19)
 el(heading,'h2','',t('Executor protegido','Protected executor'))
 badge(heading,'').classList.add('executorState')
 text(executor,'','muted executorHint')
 btn(executor,t('Como atualizar a leitura','How to refresh status'),executorGuide,'','help')
 if(s.authority){
  const info=box(a,'row sep executorLimits')
  small(info,t('Leitura','Status')+' · '+dt(s.as_of,true))
  if(s.budget?.monthly){
   const month=s.budget.monthly
   small(info,t('Saldo mensal','Monthly balance')+' · '+cash(month.free))
   small(info,t('Teto','Limit')+' · '+cash(month.limit))
  }
  const options={spend:t('Novos gastos','New spending'),external:t('Ações externas','External actions'),all:t('Toda execução protegida','All protected execution')}
  for(const r of d.routines)for(const [k,label] of [['owner',t('Agente','Agent')],['division',t('Área','Division')],['campaign',t('Campanha','Campaign')],['channel',t('Canal','Channel')],['routine',t('Rotina','Routine')]]){
   const value=k==='routine'?r.id:r[k];if(value)options[k+':'+value]=label+' · '+value
  }
  for(const k of s.locks)options[k]??=k
  const row=box(a,'row sep'),select=pick(row,options,options[state.scope]?state.scope:'spend',update,t('Escopo','Scope'))
  const act=btn(row,'',()=>{
   if(!isFresh()){updateExecutorState();return}
   const scope=select.value,resume=s.locks.includes(scope)
   const {body,m}=popup(resume?t('Retomar a operação?','Resume operations?'):t('Pausar a operação?','Pause operations?'),d.business+' · '+options[scope]+' · '+t('revisão ','revision ')+s.revision,'compact')
   text(body,resume?t('Remove apenas esta pausa. Os demais limites continuam válidos.','Only this pause is lifted. All other limits stay in force.'):t('Bloqueia novas ações no escopo após a assinatura. Confira as anteriores no destino.','Blocks new actions in this scope after signing. Check past actions at the destination.'))
   const buttons=box(body,'row')
   btn(buttons,t('Cancelar','Cancel'),()=>m.close()).id='cancel'
   const accept=btn(buttons,t('Gerar pedido','Create request'),()=>{order({op:resume?'resume':'pause',scope});m.close()},'primary')
   accept.id='accept';accept.dataset.executorOrder=''
  })
  act.dataset.executorOrder=''
  function update(){state.scope=select.value;const locked=s.locks.includes(select.value)
   act.className=locked?'primary':'danger';act.textContent=locked?t('Retomar','Resume'):t('Pausar','Pause');act.disabled=!isFresh()}
  update()
  small(a,t('Pausas em vigor','Current pauses')+' · '+(s.locks.join(', ')||'—'))
  small(a,t('Confirmação na pasta protegida','Confirm in protected folder')+' · python -I owner.py intervene')
  for(const x of s.remote||[])small(a,x.scope+' · '+x.remote+' · '+(x.proof||'—'))
  for(const x of d.requests){
   const b=card(v,x.owner+' · +'+cash(x.delta)+' · '+x.month,x.reason)
   text(b,[x.expected,x.risk,x.fallback].join(' · '))
   btn(b,t('Solicitar aumento','Request increase'),()=>order({op:'increase',delta:x.delta,month:x.month,id:x.id})).dataset.executorOrder=''
  }
 }
 updateExecutorState()
 for(const msg of d.alerts)text(v,alertLabel(msg),'warn')
 const receipts=matchRows(d.receipts)
 const c=box(v,'card receiptPanel'),title=box(c,'row')
 icon(title,'list',19)
 el(title,'h2','',t('Auditoria das rotinas','Routine audit'))
 const total=weight(receipts)
 const unit=total===1?t(' recibo no período',' receipt in period'):t(' recibos no período',' receipts in period')
 small(title,compact(total)+unit).title=fmt(total)+unit
 if(s.tip)small(c,s.tip)
 const log=matchRows(d.events).filter(x=>!x.example)
 runHistory630(c,log)
 if(log.length){
  const bar=box(c,'row spread auditEvents')
  small(bar,t('Último evento no período','Latest event in range')+' · '+dt(updated(log[0]),true))
  btn(bar,t('Ver eventos','View events')+' · '+fmt(weight(log)),()=>drill(t('Eventos da operação','Operation events'),log,'runs'),'','list')
 }
 if(!total){
  pageEmpty(c,{filtered:!!d.receipts.length,period:!!d.receipts.length})
  return
 }
 const filters=box(c,'row auditFilters'),out=box(c,'')
 const routines=[...new Set(receipts.map(x=>x.routine).filter(Boolean))].sort((a,b)=>a.localeCompare(b,locale()))
 if(routines.length>1){
  const entries=Object.fromEntries([['',t('Todas as rotinas','All routines')],...routines.map(id=>[id,id])])
  pick(filters,entries,'',showRoutine,t('Filtrar recibos por rotina','Filter receipts by routine'))
 }
 const states=box(filters,'auditStates')
 function showRoutine(id){
  const rows=id?receipts.filter(x=>x.routine===id):receipts
  const groups={'':t('Todos','All')+' · '+fmt(weight(rows))}
  for(const status of new Set(rows.map(x=>x.state).filter(Boolean))){
   groups[status]=receiptState(status)[0]+' · '+fmt(weight(rows.filter(x=>x.state===status)))
  }
  states.replaceChildren()
  function show(value){
   ;[...states.querySelectorAll('button')].forEach((button,i)=>{
    const active=Object.keys(groups)[i]===value
    button.classList.toggle('active',active)
    button.setAttribute('aria-pressed',active)
   })
   out.replaceChildren()
   receiptList(out,value?rows.filter(x=>x.state===value):rows)
  }
  seg(states,groups,'',show)
  show('')
 }
 showRoutine('')
}
