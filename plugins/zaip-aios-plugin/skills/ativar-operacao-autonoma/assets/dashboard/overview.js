function focusReport(){
 const valid=d.goals.filter(g=>g.status==='approved'&&Date.parse(g.start)<=Date.now()&&Date.now()<Date.parse(g.end))
 valid.push(...historicalGoals().reverse())
 const goal=valid.find(g=>g.id===state.goal)||valid.find(g=>g.metric==='recognized')||valid[0]
 const list=goal?.example?[[goal.id,demo.reports[goal.id]]]:reports.filter(([,r])=>r.goal===goal?.id)
 const chosen=list.find(([id])=>id===state.campaign)||list[0]
 const report=chosen?.[1],days=(report?.days||[]).filter(x=>x.complete&&(!x.currency||x.currency===d.currency)&&(goal.example||x.day>=calendar(goal.start)&&x.day<=calendar(Date.parse(goal.end)-1))&&within(x.day))
 const actual=days.length?days.reduce((n,x)=>n+x.recognized,0)/(report.factor||100):null
 return {valid,goal,list,report,days,actual}
}
function metrics(){
 const p=$('metrics');p.replaceChildren()
 const {goal:g,report,actual}=focusReport()
 const target=g?.metric==='recognized'&&g.unit===d.currency
 function metric(label,value,desc,open,ic,cls='',exact=value,description=desc){
  const a=btn(p,'',open,'metric'),h=box(a,'row')
  a.dataset.icon=ic
  icon(h,ic,17);el(h,'span','',label);icon(h,'arrow',15)
  el(a,'strong',cls,value).title=exact
  small(a,desc)
  a.title=a.ariaLabel=[label,exact,description].filter(Boolean).join(' · ')
 }
 const mem=records(),ts=visibleTasks()
 const chats=mem.filter(x=>x.kind==='conversations'),deliveries=mem.filter(x=>x.kind==='deliveries')
 const done=weight(ts.filter(x=>x.coluna==='Concluído'))
 const names=kinds(),taskLabel=t('Tarefas','Tasks')
 const latest=rows=>rows.length?t('Última em ','Latest on ')+dt(calendar(rows[0].at)):t('Sem registros no período','None in this period')
 const targetValue=brief=>target?money(g.target,g.unit,brief):'—'
 const realized=brief=>{
  if(!target)return t('Definir meta de receita','Set revenue goal')
  if(actual==null)return t('Sem fechamento confirmado','No confirmed closing')
  const progress=money(actual,g.unit,brief)+' · '+percent(actual,g.target)
  return brief?progress:t('Realizado','Actual')+' · '+progress+(report?.campaign?' · '+report.campaign:'')
 }
 metric(t('Receita-alvo','Revenue target'),targetValue(true),realized(true),()=>go(8),'money','money',targetValue(false),realized(false))
 metric(t('Prazo','Deadline'),g?dt(g.example?g.last:g.end):'—',g?.example?g.duration+t(' dias',' days')+' · '+g.owner:g?g.owner+' · '+g.id:t('Sem meta vigente','No active goal'),()=>go(8),'date','money')
 function countMetric(label,n,description,open,ic){
  metric(label,compact(n),description(compact),open,ic,'',fmt(n),description(fmt))
  if(ic!=='clock')compareMetric(p.lastElementChild,ic==='tasks'?tasks:P.memories.filter(x=>x.kind===(ic==='chat'?'conversations':'deliveries')))
 }
 const total=weight(ts)
 const runs=exampleEvents().filter(x=>x.kind==='round').length
 countMetric(t('Rotinas','Routines'),visibleRoutines().length,f=>runs?f(runs)+t(' execuções',' runs'):d.policyEnabled&&d.projectEnabled?f(d.routines.filter(r=>r.enabled).length)+t(' na política ativa',' in active policy'):t('Autonomia desativada','Automation off'),()=>go(5),'clock')
 countMetric(names.conversations,weight(chats),()=>latest(chats),()=>drill(names.conversations,chats,'memory'),'chat')
 countMetric(taskLabel,total,f=>total?f(done)+t(done===1?' concluída':' concluídas',' completed')+' · '+percent(done,total):t('Sem tarefas no período','No tasks in this period'),()=>drill(taskLabel,ts,'tasks'),'tasks')
 countMetric(names.deliveries,weight(deliveries),()=>latest(deliveries),()=>drill(names.deliveries,deliveries,'memory'),'delivery')
}
function drill(title,rows,kind){
 const {body}=popup(title,[...range].map(x=>x?dt(x):'').filter(Boolean).join(' – ')||periodLabels().all,'reader drill')
 if(!rows.length)return empty(body)
 const controls=box(body,'row spread'),q=el(controls,'input'),count=small(controls,'')
 q.type='search';q.placeholder=q.ariaLabel=t('Buscar nos resultados','Search results')
 const list=box(body,'listing')
 function draw(){
  list.replaceChildren()
  count.textContent=''
  filtered(list,rows,q.value,paint)
 }
 function paint(result){
  count.textContent=fmt(weight(result))+' / '+fmt(weight(rows))
  if(archived(result)){
   return paged(list,result,25,(host,page)=>{
    if(kind==='tasks')for(const x of page)taskLink(host,x)
    else feed(host,page,null,kind==='runs')
   })
  }
  if(!result.length)return empty(list,t('Nenhum resultado.','No results.'))
  if(kind==='memory'||kind==='runs')return feed(list,result,null,kind==='runs')
  let offset=0
  function more(){
   for(const x of result.slice(offset,offset+25)){
    if(kind==='revenue'){
     const row=box(list,'card')
     const h=box(row,'row spread')
     el(h,'b','',dt(x.day));badge(h,money(x.amount))
     small(row,[x.campaign,x.account,x.source,x.proof].filter(Boolean).join(' · '))
    }else if(kind==='journeys')chartJourneyItem(list,x)
    else taskLink(list,x)
   }
   offset+=25
   if(offset<result.length){const b=btn(list,t('Mostrar mais','Show more'),()=>{b.remove();more()})}
  }
  more()
 }
 q.oninput=draw;draw();q.focus()
}
function chartShare(n,total){
 return n>0&&n*100<total?'<1%':percent(n,total)
}
function legend(p,label,value,share,c,open,exact){
 const r=btn(p,'',open,'key'),dot=el(r,'i','dot');dot.style.setProperty('--tone',c)
 el(r,'span','',label);el(r,'b','',value);small(r,share);icon(r,'arrow',14)
 r.title=r.ariaLabel=label+' · '+exact+' · '+share
}
function chartCard(parent,name,options,prop){
 const panel=box(parent,'card plot')
 const h=box(panel,'row spread')
 h.classList.add('plotTitle')
 if(!Object.hasOwn(options,state[prop]))state[prop]=Object.keys(options)[0]
 const select=pick(h,options,state[prop],x=>{
  state[prop]=x;pref.charts={...pref.charts,[prop]:x};save();render();$(prop+'Mode').focus({preventScroll:true})
 },name)
 select.id=prop+'Mode';select.title=name;icon(h,'down',16)
 return panel
}
function chartData(){
 const {report,goal,days:activeDays}=focusReport()
 // A closed campaign can still be inspected if there is no active goal.
 const selected=report||reports.find(([id])=>id===state.archive)?.[1]||reports[0]?.[1]
 const factor=selected?.factor||100
 const days=report?activeDays:(selected?.days||[]).filter(x=>x.complete&&(!x.currency||x.currency===d.currency)&&within(x.day))
 return {report:selected,days,factor,total:days.reduce((n,x)=>n+x.recognized,0),goal:report?goal:null}
}
function describeRevenue(panel,info){
 const {report,goal,days}=info
 if(!goal&&reports.length>1){
  const select=pick(panel,Object.fromEntries(reports.map(([id,r])=>[id,r.campaign+' · '+r.account])),
   reports.find(([,r])=>r===report)[0],x=>{state.archive=x;render()},t('Campanha','Campaign'))
  select.className='archive'
 }else if(report)text(panel,report.campaign+' · '+report.account,'muted')
 if(!days.length)empty(panel,t('Sem fechamento confirmado neste período.','No confirmed closing in this period.'))
 return days.length>0
}
const revenueRow=(info,x,n=x.recognized)=>({day:x.day,proof:x.proof,source:x.source,
 amount:n/info.factor,campaign:info.report.campaign,account:info.report.account})
function splitRevenue(info,key){
 const groups=new Map()
 function add(label,day,n){
  if(!n)return
  if(!groups.has(label))groups.set(label,{label:label??t('Não informado','Unreported'),n:0,rows:[]})
  const group=groups.get(label)
  group.n+=n;group.rows.push(revenueRow(info,day,n))
 }
 for(const day of info.days){
  let rest=day.recognized
  for(const [label,n] of Object.entries(day[key]||{})){
   add(label,day,n);rest-=n
  }
  add(null,day,rest)
 }
 return [...groups.values()].sort((a,b)=>b.n-a.n)
}
function journeyChartRows(){
 return matchRows((P.work610?.nodes||[]).map(x=>({
  ...x,kind:x.parent?'subjourney':'journey',title:x.name,at:x.updated||x.created
 })))
}
function journeyStates(){
 return {draft:[t('Rascunho','Draft'),'#a0aec0'],active:[t('Ativa','Active'),'#61b6f8'],
  paused:[t('Pausada','Paused'),'#ffbf40'],done:[t('Concluída','Completed'),'#3edda6'],
  archived:[t('Arquivada','Archived'),'#8b91b0']}
}
function chartJourneyItem(host,x){
 const state=journeyStates()[x.state]?.[0]||t('Sem status','No status')
 const parent=x.parent&&P.work610.nodes.find(n=>n.id===x.parent)
 const meta=[x.id,parent?.name,dt(x.at)].filter(Boolean).join(' · ')
 link(host,x.title,meta,()=>{
  const {body}=popup(x.title,meta,'reader')
  const members=P.work610.rows.filter(row=>row.link==='confirmed'&&row[x.kind]===x.id)
  text(body,t('Tarefas com vínculo confirmado · Todo o histórico','Confirmed tasks · All time')+' · '+fmt(members.length),'muted')
  const list=box(body,'listing')
  for(const task of members){
   const row=link(list,task.title,task.id,async()=>{
    if(row.ariaBusy==='true')return
    const bar=el(row,'progress')
    bar.dataset.id=task.id
    row.ariaBusy='true'
    try{
     const item=taskById.get(task.id)||(await searchRows(tasks,'#'+task.id,bar))[0]
     if(!row.isConnected)return
     if(!item)throw Error()
     detail(item)
    }catch{
     if(row.isConnected)small(row,t('Tarefa indisponível. Atualize o painel.','Task unavailable. Refresh the dashboard.'))
    }finally{bar.remove();row.ariaBusy='false'}
   },task.estado)
  }
 },null,state)
}
function chartGroups(rows,labels,field,kind){
 const sets=new Map(Object.keys(labels).map(key=>[key,[]]))
 for(const row of rows){
  const key=sets.has(row[field])?row[field]:'unknown'
  if(!sets.has(key))sets.set(key,[])
  sets.get(key).push(row)
 }
 return Array.from(sets,([key,items])=>{
  const [label,color]=labels[key]||[t('Não informado','Not specified'),'#9ca3af']
  return {key,label,color,n:weight(items),rows:items,kind}
 })
}
function decisionLabels(mode){
 if(mode==='impact')return {
  high:[t('Alto','High'),'#fa7074'],moderate:[t('Moderado','Moderate'),'#ffbf40'],
  low:[t('Baixo','Low'),'#3edda6'],unconfirmed:[t('Não confirmado','Unconfirmed'),'#9ca3af']
 }
 if(mode==='validity')return {
  active:[t('Vigente','Active'),'#3edda6'],scheduled:[t('Agendada','Scheduled'),'#61b6f8'],
  inactive:[t('Inativa','Inactive'),'#9ca3af'],revoked:[t('Revogada','Revoked'),'#fa7074'],
  superseded:[t('Substituída','Superseded'),'#b39aff']
 }
 return {
  approved:[t('Aprovada','Approved'),'#3edda6'],pending:[t('Proposta','Proposed'),'#ffbf40'],
  rejected:[t('Rejeitada','Rejected'),'#fa7074']
 }
}
function decisionGroups(rows,mode){
 return chartGroups(rows,decisionLabels(mode),mode==='decisions'?'status':mode,'memory')
}
function indicatorGroups(ts,mem,journeys,mode){
 const labels=kinds()
 const memory=(key,color)=>({key,label:labels[key],rows:mem.filter(x=>x.kind===key),color,kind:'memory'})
 const task={key:'task',label:t('Tarefas','Tasks'),rows:ts,color:'#ffbf40',kind:'tasks'}
 const groups=mode==='work' ? [
  {label:t('Jornadas','Journeys'),rows:journeys.filter(x=>!x.parent),color:'#9e85ff',kind:'journeys'},
  {label:t('Subjornadas','Subjourneys'),rows:journeys.filter(x=>x.parent),color:'#61b6f8',kind:'journeys'},task
 ] : mode==='derived' ? [memory('insights','#69e1ee'),memory('learnings','#b0eb76'),memory('questions','#b592ff')] :
  [task,memory('deliveries','#3edda6'),memory('conversations','#61b6f8'),memory('analyses','#9ca3af')]
 return groups.map(g=>({...g,n:weight(g.rows)}))
}
function donutChart(charts,mem,ts,journeys,choices,info){
 const options={records:t('Principais indicadores','Key indicators'),work:t('Estrutura do trabalho','Work breakdown'),
  decisions:t('Status das decisões','Decision status'),impact:t('Impacto das decisões','Decision impact'),
  validity:t('Vigência das decisões','Decision validity'),derived:t('Resultados das análises','Analysis results'),
  by_channel:t('Receita por canal','Revenue by channel'),by_product:t('Receita por produto','Revenue by product')}
 const panel=chartCard(charts,t('Visão da rosca','Donut view'),options,'ring')
 const mode=state.ring,revenue=['by_channel','by_product'].includes(mode)
 const decisions=['decisions','impact','validity'].includes(mode)
 if(revenue&&!describeRevenue(panel,info))return
 if(!revenue)text(panel,decisions?t('Decisões do projeto no período','Project decisions in period'):
  mode==='work'?t('Grupos e tarefas atualizados','Updated groups and tasks'):t('Registros no período','Records in period'),'muted')
 const groups=revenue?splitRevenue(info,mode):decisions?decisionGroups(choices,mode):indicatorGroups(ts,mem,journeys,mode)
 const total=revenue?info.total:groups.reduce((n,g)=>n+g.n,0)
 const display=n=>revenue?money(n/info.factor):fmt(n)
 const brief=n=>revenue?money(n/info.factor,d.currency,true):n<100000?fmt(n):compact(n)
 function openTotal(){
  if(revenue)return drill(options[mode],info.days.map(x=>revenueRow(info,x)),'revenue')
  if(decisions)return drill(options[mode],choices,'memory')
  const {body}=popup(options[mode],fmt(total)+' '+t('registros','records'),'reader')
  const list=box(body,'listing')
  for(const g of groups)link(list,g.label,'',()=>drill(g.label,g.rows,g.kind),null,fmt(g.n))
 }
 const ring=box(panel,'donut')
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
 svg.setAttribute('viewBox','0 0 100 100');svg.setAttribute('aria-hidden','true');ring.append(svg)
 const center=btn(ring,'',openTotal,'ringCenter')
 center.title=center.ariaLabel=options[state.ring]+' · '+display(total)
 el(center,'strong',revenue?'amount':'',brief(total))
 small(center,revenue?t('no período','in period'):t('registros','records'))
 const list=box(panel,'legend')
 const palette=['#fa7074','#ffbf24','#00b0f0','#2469ae','#c44550','#e99908','#6ad5ff']
 let angle=0
 for(const [i,g] of groups.entries()){
  const color=g.color||palette[i%palette.length],share=chartShare(g.n,total)
  const open=()=>drill(g.label+' · '+display(g.n),g.rows,g.kind||'revenue')
  legend(list,g.label,brief(g.n),share,color,open,display(g.n))
  if(!g.n||!total)continue
  const arc=document.createElementNS(svg.namespaceURI,'circle')
  const fraction=g.n/total
  for(const [name,value] of Object.entries({cx:50,cy:50,r:43,fill:'none',stroke:color,'stroke-width':13,
      pathLength:1,'stroke-dasharray':fraction+' 1',transform:'rotate('+(angle*360-90)+' 50 50)'}))arc.setAttribute(name,value)
  const tip=document.createElementNS(svg.namespaceURI,'title')
  tip.textContent=g.label+' · '+display(g.n)+' · '+share
  arc.append(tip);arc.onclick=open;svg.append(arc)
  angle+=fraction
 }
 if(revenue&&!total)empty(panel,t('Receita reconhecida igual a zero.','Recognized revenue is zero.'))
}
function dailySummary(panel,days,kind,info){
 const revenue=kind==='revenue'
 const label={...kinds(),task:t('Tarefas','Tasks'),journey:t('Jornadas','Journeys'),subjourney:t('Subjornadas','Subjourneys'),revenue:t('Receita','Revenue')}[state.daily]
 function display(n,brief=false){
  if(n==null)return '—'
  if(revenue)return money(n/info.factor,d.currency,brief)
  if(brief&&n>=1000)return compact(n)
  if(n>0&&n<0.01)return '< '+fmt(0.01)
  return n.toLocaleString(locale(),{maximumFractionDigits:2})
 }
 const grid=box(panel,'stats sep')
 function card(title,value,sub,open){
  const b=btn(grid,'',open,'stat')
  b.disabled=!days.length
  el(b,'span','tiny',title+(b.disabled?'':' →'))
  el(b,'strong','',display(value,true));small(b,sub)
  b.title=b.ariaLabel=[title===label?label:label+' · '+title,display(value),sub].join(' · ')
 }
 const total=revenue&&!days.length?null:days.reduce((sum,x)=>sum+x.n,0)
 // Include intervening empty months. Open bounds follow the selected series.
 const monthIndex=date=>Number(date.slice(0,4))*12+Number(date.slice(5,7))-1
 const start=range[0]||days[0]?.day,end=range[1]||days.at(-1)?.day
 const months=start&&end?Math.max(0,monthIndex(end)-monthIndex(start)+1):0
 const span=months?fmt(months)+' '+(months===1?t('mês','month'):t('meses','months')):t('Sem registros','No records')
 const avg=t('Média mensal','Monthly average')
 card(label,total,t('Total no período','Period total'),()=>drill(label,days.flatMap(x=>x.rows),kind))
 card(avg,months&&total!=null?total/months:null,span,()=>{
  const {body}=popup(label+' · '+avg,display(total)+' ÷ '+span+' = '+display(total/months),'reader monthly')
  const byMonth=new Map()
  for(const x of days){
   const key=monthIndex(x.day)
   if(!byMonth.has(key))byMonth.set(key,[])
   byMonth.get(key).push(x)
  }
  const list=box(body,'listing')
  let left=months
  function more(){
   const stop=Math.max(0,left-12)
   while(left>stop){
    left--
    const key=monthIndex(start)+left,group=byMonth.get(key)||[]
    const name=new Date(Math.floor(key/12),key%12,1).toLocaleDateString(locale(),{month:'long',year:'numeric'})
    const row=btn(list,name,()=>drill(label+' · '+name,group.flatMap(x=>x.rows),kind),'item')
    row.disabled=!group.length
    el(row,'strong','',display(group.reduce((sum,x)=>sum+x.n,0)))
   }
   if(left){const next=btn(list,t('Mostrar mais','Show more'),()=>{next.remove();more()})}
  }
  more()
 })
 if(!days.length)return
 const goal=info.goal
 if(revenue&&goal?.metric==='recognized'&&goal.unit===d.currency){
  progress(panel,goal.target?100*total/info.factor/goal.target:0)
  panel.lastElementChild.title=t('Meta do ciclo','Cycle target')+' · '+money(goal.target)
 }
}
function dailyChart(charts,mem,ts,journeys,choices,info){
 const options={deliveries:t('Entregas por dia','Deliveries by day'),revenue:t('Receita por dia','Daily revenue'),
  insights:t('Insights por dia','Insights by day'),learnings:t('Aprendizados por dia','Learnings by day'),questions:t('Perguntas por dia','Questions by day'),
  task:t('Tarefas por dia','Tasks by day'),conversations:t('Conversas por dia','Conversations by day'),
  analyses:t('Análises por dia','Analyses by day'),
  journey:t('Jornadas por dia','Journeys by day'),subjourney:t('Subjornadas por dia','Subjourneys by day'),decisions:t('Decisões por dia','Decisions by day')}
 const panel=chartCard(charts,t('Visão diária','Daily view'),options,'daily')
 const revenue=state.daily==='revenue'
 if(revenue&&!describeRevenue(panel,info))return dailySummary(panel,[],'revenue',info)
 const mode=state.daily,grouped=mode==='journey'||mode==='subjourney'
 const source=revenue?info.days:mode==='task'?ts:mode==='decisions'?choices:grouped?journeys.filter(x=>x.kind===mode):mem.filter(x=>x.kind===mode)
 if(!revenue)text(panel,mode==='task'?t('Última movimentação de cada tarefa','Last change per task'):
  grouped||mode==='decisions'?t('Última atualização por registro','Latest update per record'):
  t('Últimas datas com registros','Latest dates with records'),'muted')
 const groups=new Map()
 for(const x of source){
  const day=revenue?x.day:calendar(updated(x))
  if(!day)continue
  if(!groups.has(day))groups.set(day,{day,n:0,rows:[]})
  const entry=groups.get(day)
  entry.n+=revenue?x.recognized:(x._weight||1);entry.rows.push(revenue?revenueRow(info,x):x)
 }
 const days=[...groups.values()].sort((a,b)=>a.day.localeCompare(b.day))
 const data=days.slice(-7),kind=revenue?'revenue':grouped?'journeys':mode==='task'?'tasks':'memory'
 if(data.length){
  const hist=box(panel,'hist'),max=Math.max(1,...data.map(x=>x.n))
  for(const {day,n,rows} of data){
   const val=revenue?money(n/info.factor):fmt(n),title=options[state.daily]+' · '+dt(day)+' · '+val
   const col=btn(hist,'',()=>drill(title,rows,kind))
   col.title=col.ariaLabel=title
   el(col,'b','',compact(revenue?n*(rate()||1)/info.factor:n))
   el(col,'i').style.height=(n/max*70)+'%'
   small(col,new Date(day+'T12:00:00').toLocaleDateString(locale(),{day:'2-digit',month:'2-digit'}))
  }
 }else empty(panel,t('Sem registros neste período.','No records in this period.'))
 dailySummary(panel,days,kind,info)
}
function timelineRow(list,x,open,status){
 const id=x.id||x.task||x.event
 let title=x.title||x.text||x.decision||x.reason||x.action||''
 let by=x.owner||x.routine||''
 if(id&&title.startsWith(id+' · '))title=title.slice(id.length+3)
 if(title===id)title=''
 const info=x.file&&memoryInfo(x)
 if(x.kind==='deliveries'&&info)title=info.title
 if(info?.label){
  title=info.title
  by=info.label+t(' por ',' by ')+(info.owner==='humano'?t('uma pessoa','a person'):info.owner)
 }
 const row=btn(list,'',open,'timelineRow')
 const date=el(row,'span','timelineDate')
 const at=updated(x),stamp=at&&new Date(String(at).length===10?at+'T12:00:00':at)
 if(stamp&&Number.isFinite(+stamp)){
  const tile=el(date,'time')
  tile.dateTime=at
  tile.title=tile.ariaLabel=dt(at,true)
  el(tile,'span','',stamp.toLocaleString(locale(),{month:'short'}).replace('.',''))
  el(tile,'strong','',stamp.toLocaleString(locale(),{day:'2-digit'}))
  if(String(at).length>10)small(date,stamp.toLocaleTimeString(locale(),{hour:'2-digit',minute:'2-digit',hourCycle:'h23'}))
 }else icon(date,'date',17)
 const body=el(row,'span','timelineBody'),meta=el(body,'span','timelineMeta')
 if(id){const code=el(meta,'code','',id);code.title=id}
 const pill=x.kind==='choice'?badge(meta,status):statusBadge(meta,status)
 if(x.task)pill.title=t('Estado da tarefa','Task status')
 const summary=el(body,'span','timelineTitle',title||t('Ver registro','View record'))
 summary.title=summary.textContent
 if(by)small(body,by)
 icon(row,'arrow',15)
}
function overviewPanel(parent,title,subtitle,glyph){
 const panel=box(parent,'card overviewPanel')
 const head=box(panel,'row')
 icon(head,glyph,18);el(head,'h2','',title)
 if(subtitle)text(panel,subtitle,'muted')
 return panel
}
function recentPanel(parent,ts,mem){
 const options={
  decisions:t('Últimas decisões','Recent decisions'),
  tasks:t('Últimas tarefas','Recent tasks'),
  deliveries:t('Últimas entregas','Recent deliveries'),
  conversations:t('Últimas conversas','Recent conversations'),
  actions:t('Últimas ações','Recent actions'),
  runs:t('Últimas rotinas executadas','Recent routine runs'),
  insights:t('Últimos insights','Recent insights'),learnings:t('Últimos aprendizados','Recent learnings'),questions:t('Últimas perguntas','Recent questions'),
  analyses:t('Últimas análises','Recent analyses')
 }
 const mode=Object.hasOwn(options,state.recent)?state.recent:'decisions'
 const glyph={decisions:'decision',tasks:'tasks',deliveries:'delivery',conversations:'chat',actions:'actions',runs:'clock'}[mode]||'book'
 const subtitle=mode==='tasks'?t('Por última atualização','By last update'):
  mode==='runs'?t('Rodadas registradas no período','Runs recorded in this period'):t('Da mais recente para a mais antiga','Newest first')
 const panel=overviewPanel(parent,options[mode],subtitle,glyph)
 const heading=panel.querySelector('h2')
 heading.className='recentChoice'
 icon(heading,'down',16)
 const select=pick(heading,options,mode,value=>{
  state.recent=value
  render()
  $('recentMode').focus({preventScroll:true})
 },t('Atividade recente','Recent activity'))
 select.id='recentMode'
 const rows=mode==='tasks'?ts:mode==='decisions'?projectDecisionRows():mode==='actions'?actions():
  mode==='runs'?events().filter(x=>x.kind==='round'&&x.routine):mem.filter(x=>x.kind===mode)
 if(archived(rows)){
  const target=box(panel,'listing')
  paged(target,rows,3,(host,page)=>{
   if(mode==='tasks')for(const task of page)timelineRow(host,task,()=>detail(task),workStatus(task))
   else feed(host,page,timelineRow,mode==='runs')
  },null,false)
  btn(box(panel,'row sep'),t('Ver todas','View all'),()=>drill(options[mode],rows,mode==='tasks'?'tasks':mode==='runs'?'runs':'memory'),'',glyph)
  return
 }
 const latest=rows.slice(0,3)
 if(mode==='tasks'){
  const list=box(panel,'listing')
  for(const task of latest)timelineRow(list,task,()=>detail(task),workStatus(task))
  if(!latest.length)empty(list)
 }else if(mode==='runs'){
  feed(panel,latest,(list,x,open,status)=>timelineRow(list,{...x,title:x.routine,owner:[x.owner,x.decision].filter(Boolean).join(' · ')},open,status),true)
 }else feed(panel,latest,timelineRow)
 const footer=box(panel,'row sep')
 if(mode==='decisions')btn(footer,t('Ver decisões','View decisions'),()=>go(7),'',glyph)
 else if(mode==='actions')btn(footer,t('Ver ações','View actions'),()=>go(6),'',glyph)
 else{
  const label=mode==='runs'?t('Ver execuções','View runs'):t('Ver todas','View all')
  btn(footer,label,()=>drill(options[mode],rows,mode==='runs'||mode==='tasks'?mode:'memory'),'',glyph)
 }
}
function statusChart(charts,ts,journeys,choices){
 const options={task:t('Status das tarefas','Task status'),journey:t('Status das jornadas','Journey status'),
  subjourney:t('Status das subjornadas','Subjourney status'),decisions:t('Status das decisões','Decision status'),
  impact:t('Impacto das decisões','Decision impact'),validity:t('Vigência das decisões','Decision validity')}
 const panel=chartCard(charts,t('Status por tipo','Status by type'),options,'status')
 const mode=state.status
 const groups=mode==='task'?chartGroups(ts,Object.fromEntries(stages.map((name,i)=>[name,[stage(name),colors[i]]])),'coluna','tasks'):
  mode==='journey'||mode==='subjourney'?chartGroups(journeys.filter(x=>x.kind===mode),journeyStates(),'state','journeys'):
  decisionGroups(choices,mode)
 const total=groups.reduce((n,g)=>n+g.n,0)
 text(panel,total?t('Última mudança no período','Last change in period'):t('Nenhum registro neste período.','No records in this period.'),'muted')
 const bar=box(panel,'bar big')
 for(const {label,rows,n,color,kind} of groups){
  const open=()=>drill(options[mode]+' · '+label,rows,kind)
  if(n){
   const z=btn(bar,'',open);z.style.width=n*100/total+'%';z.style.background=color
   z.title=z.ariaLabel=label+' · '+fmt(n)
  }
  legend(panel,label,compact(n),chartShare(n,total),color,open,fmt(n))
 }
}
function watchPanel(parent,ts,mem){
 const period=state.period==='custom'?[...range].map(x=>dt(x)).join(' – '):periodLabels()[state.period]
 const watch=overviewPanel(parent,t('Acompanhamento','Supervision'),null,'guard')
 watch.classList.add('watchPanel')
 const disabled=!d.projectEnabled||!d.policyEnabled
 const paused=s.locks?.length
 const fresh=isFresh()
 const status=disabled?t('Autonomia desativada','Automation off'):paused?t('Pausa registrada','Pause recorded'):fresh?t('Política habilitada','Policy enabled'):t('Sem confirmação','Unconfirmed')
 const current=box(watch,'row spread watchState')
 small(current,period)
 badge(current,status,disabled?'#a5b8cf':paused||!fresh?'#ffc02d':'#34d399')
 if(disabled)small(watch,t('O acompanhamento manual continua disponível. Consulte Rotinas para configurar a automação.','Manual tracking is available. See Routines to configure automation.'))
 if(s.authority)small(watch,t('Executor','Executor')+' · '+dt(s.as_of,true))
 for(const msg of d.alerts)text(watch,alertLabel(msg),'warn')

 const {goal,actual,report}=focusReport()
 const revenue=goal?.metric==='recognized'&&goal.unit===d.currency&&goal.target>0
 const done=ts.filter(x=>x.coluna==='Concluído')
 const value=revenue?actual:weight(done),total=revenue?goal.target:weight(ts)
 if(total){
  const label=revenue?t('Meta de receita','Revenue target'):t('Tarefas concluídas','Completed tasks')
  const unit=n=>revenue?money(n,goal.unit,true):compact(n)
  const exact=n=>revenue?money(n,goal.unit):fmt(n)
  const open=revenue?()=>go(8):()=>drill(label,done,'tasks')
  const target=btn(watch,'',open,'watchTarget')
  const heading=el(target,'span','row spread')
  el(heading,'b','',label)
  el(heading,'strong','',value==null?'—':percent(value,total))
  if(value!=null)progress(target,100*value/total)
  const detail=el(target,'span','row spread')
  el(detail,'span','',value==null?t('Sem fechamento no período','No closing in period'):unit(value)+t(' de ',' of ')+unit(total))
  if(revenue&&actual!=null&&actual<total)small(detail,t('Faltam ','Remaining ')+unit(total-actual))
  if(revenue&&report)small(target,report.campaign)
  target.title=target.ariaLabel=label+' · '+exact(value)+' / '+exact(total)
 }
 const log=events()
 const performed=log.filter(x=>x.kind==='action')
 const runs=log.filter(x=>x.kind==='round'&&x.routine)
 const pending=d.receipts.filter(x=>x.state==='pending'&&within(x.updated))
 const stats=box(watch,'watchStats')
 function count(label,rows,ic,open){
  const n=weight(rows)
  const b=btn(stats,'',open,'watchCount')
  b.dataset.icon=ic
  const head=el(b,'span','row')
  icon(head,ic,15);el(head,'strong','',compact(n))
  el(b,'span','',label)
  b.title=b.ariaLabel=label+' · '+fmt(n)
  b.disabled=!n
 }
 const activity=log.filter(x=>actionKinds.has(x.kind)||x.kind==='round'&&x.routine)
 if(activity.length||pending.length){
  const actionsLabel=t('Ações','Actions'),runLabel=t('Execuções','Runs'),receiptLabel=t('Recibos pendentes','Pending receipts')
  count(actionsLabel,performed,'actions',()=>drill(actionsLabel,performed,'memory'))
  count(runLabel,runs,'clock',()=>drill(runLabel,runs,'runs'))
  count(receiptLabel,pending,'list',()=>{
   const {body}=popup(receiptLabel,period,'reader')
   receiptList(body,pending)
  })
 }else{
  const labels=kinds()
  for(const [kind,ic] of [['conversations','chat'],['decisions','decision'],['deliveries','delivery']]){
   const rows=kind==='decisions'?projectDecisionRows():mem.filter(x=>x.kind===kind)
   count(labels[kind],rows,ic,()=>drill(labels[kind],rows,'memory'))
  }
 }
 const rows=activity.length?activity:mem.length?mem:ts
 if(rows.length){
  el(watch,'div','tiny watchLatest',activity.length?t('Último evento operacional','Latest operation event'):mem.length?t('Última memória','Latest memory'):t('Última tarefa','Latest task'))
  const last=box(watch,'listing')
  // Only open pages from the newest matching day for the one-row preview.
  const newest=rows[0].at?.slice(0,10)
  const latest=newest?rows.filter(x=>x.at?.startsWith(newest)):rows
  paged(last,latest,1,(host,[row])=>{
   if(row.tipo)timelineRow(host,row,()=>detail(row),workStatus(row))
   else feed(host,[row],(list,x,open,status)=>timelineRow(list,{...x,title:x.action||x.decision||x.text||x.routine},open,status),row.kind==='round')
  },null,false)
 }else empty(watch,t('Nenhuma atividade no período selecionado.','No activity in the selected period.'))
 const r=box(watch,'row sep')
 btn(r,t('Ver governança','View governance'),()=>go(11),'','guard')
 guideLink(r,t('Ajuda','Help'),'watchHelp')
}
function overview(){
 const ts=visibleTasks(),mem=records().filter(x=>x.kind!=='decisions')
 const journeys=journeyChartRows(),choices=matchRows(projectChoices())
 if(!ts.length&&!mem.length&&!journeys.length&&!choices.length&&!events().length&&!visibleReports().length&&!visibleGoals().length&&!visibleRoutines().length&&!d.receipts.length){
  const earlier=tasks.length||P.memories.length||P.work610?.choices?.length||P.work610?.nodes?.length||d.events.length||demo.goals.length||demo.events.length
  pageEmpty(v,{filtered:earlier,period:earlier})
  if(!earlier)return
 }
 const charts=box(v,'charts')
 statusChart(charts,ts,journeys,choices)
 const info=chartData()
 donutChart(charts,mem,ts,journeys,choices,info)
 dailyChart(charts,mem,ts,journeys,choices,info)
 const bottom=box(v,'grid overviewPanels')
 const focus=overviewPanel(bottom,t('Prioridades do projeto','Project priorities'),t('Bloqueios primeiro · hora da última atualização','Blockers first · last update time'),'tasks')
 const order=[6,3,4,2,1,0,8]
 const open=tasks.filter(x=>!x._group?.model.simulation&&order.includes(stages.indexOf(x.coluna))).sort((a,b)=>order.indexOf(stages.indexOf(a.coluna))-order.indexOf(stages.indexOf(b.coluna)))
 const queue=box(focus,'listing priority630')
 const pending=projectChoices().filter(x=>x.status==='pending')
 if(pending.length)btn(queue,t('Decisões pendentes','Pending decisions')+' · '+pending.length,()=>go(14),'','decision')
 const next=open.find(x=>x.attempts?.at(-1)?.proximo)
 if(next)btn(queue,t('Próximo passo','Next step')+' · '+next.attempts.at(-1).proximo,()=>detail(next),'','arrow')
 if(range[0]||range[1])small(focus,t('Pendências de todos os períodos','Open items from all periods'))
 if(archived(open)){
  let remaining=4
  for(const i of order){
   const group=open.filter(x=>x.coluna===stages[i])
   if(!group.length)continue
   const count=Math.min(remaining,weight(group))
   paged(queue,group,count,(host,page)=>{for(const r of page)timelineRow(host,r,()=>detail(r),workStatus(r))},null,false)
   remaining-=count
   if(!remaining)break
  }
 }
 else for(const r of open.slice(0,4))timelineRow(queue,r,()=>detail(r),workStatus(r))
 if(!open.length)empty(queue,ts.length?t('Nenhuma tarefa pendente.','No pending tasks.'):t('Peça ao Codex para registrar a primeira tarefa.','Ask Codex to record your first task.'))
 btn(box(focus,'row sep'),t('Abrir tarefas','Open tasks'),()=>go(1),'','board')
 recentPanel(bottom,ts,mem)
 watchPanel(bottom,ts,mem)
}
