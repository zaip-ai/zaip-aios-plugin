const $=id=>document.getElementById(id),d=snapshot,s=d.security,P=d.projectView,v=$('view')
const all=Object.values(P.columns).flat(),tasks=all.filter(x=>x.tipo==='task'),reports=Object.entries(d.reports)
const save=()=>{try{localStorage.setItem(key,JSON.stringify(pref))}catch{}}
const state=Object.assign({tab:0,status:'task',ring:'records',daily:'deliveries',period:'month',start:'',end:'',q:'',type:'',list:false,stage:'',mem:'',scope:'',campaign:'',goal:'',area:''},pref.charts||{},history.state||{})
const en=()=>pref.lang==='en-US',t=(pt,eng)=>en()?eng:pt,locale=()=>t('pt-BR','en-US')
const fmt=n=>Number(n).toLocaleString(locale()),percent=(n,a)=>a?(n<a?Math.min(99,Math.round(n*100/a)):Math.round(n*100/a))+'%':'—'
const norm=x=>String(x||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
const match=(x,q)=>norm(x).includes(norm(q).trim())
const dt=(x,full=false)=>{if(!x)return '—';let a=new Date(String(x).length===10?x+'T12:00:00':x)
 return Number.isFinite(+a)?a.toLocaleString(locale(),{dateStyle:'short',...(full?{timeStyle:'short'}:{})}):'—'}
const day=a=>[a.getFullYear(),String(a.getMonth()+1).padStart(2,'0'),String(a.getDate()).padStart(2,'0')].join('-')
function calendar(x){
 if(!x)return ''
 if(/^\d{4}-\d\d-\d\d$/.test(x))return x
 const date=new Date(x);if(!Number.isFinite(+date))return ''
 const z=d.timezone||''
 const m=z.match(/^UTC([+-])(\d\d):(\d\d)$/)
 if(m&&d.policyEnabled)return new Date(+date+(m[1]==='-'?-1:1)*(+m[2]*60+ +m[3])*60000).toISOString().slice(0,10)
 if(z&&!m)try{return new Intl.DateTimeFormat('sv-SE',{timeZone:z}).format(date)}catch{}
 return day(date)
}
const periodLabels=()=>({today:t('Hoje','Today'),yesterday:t('Ontem','Yesterday'),week:t('Esta semana','This week'),lastweek:t('Semana passada','Last week'),month:t('Este mês','This month'),lastmonth:t('Mês passado','Last month'),three:t('Últimos 3 meses','Last 3 months'),six:t('Últimos 6 meses','Last 6 months'),year:t('Este ano','This year'),lastyear:t('Último ano','Last year'),all:t('Todo o período','All time'),custom:t('Personalizado','Custom')})
function dates(k){
 const today=new Date(calendar(new Date())+'T12:00:00'),y=today.getFullYear(),m=today.getMonth(),a=today.getDate(),monday=a-(today.getDay()+6)%7
 const at=(n,offset=0)=>day(new Date(y,m+offset,n,12)),back=n=>at(Math.min(a,new Date(y,m-n+1,0).getDate()),-n)
 return ({today:[at(a),at(a)],yesterday:[at(a-1),at(a-1)],week:[at(monday),at(a)],lastweek:[at(monday-7),at(monday-1)],
 month:[at(1),at(a)],lastmonth:[at(1,-1),at(0)],three:[back(3),at(a)],six:[back(6),at(a)],
 year:[y+'-01-01',at(a)],lastyear:[(y-1)+'-01-01',(y-1)+'-12-31'],custom:[state.start,state.end]})[k]||['','']
}
let range
const within=x=>{if(!range[0]&&!range[1])return true;const k=calendar(x);return !!k&&(!range[0]||range[0]<=k)&&(!range[1]||k<=range[1])}
const currency=()=>pref.currency||d.currency
const rate=()=>currency()===d.currency?1:pref.rates?.[d.currency+currency()]
// Use the same scale in both languages, with a localized decimal separator.
function compact(n){
 if(!Number.isFinite(n))return '—'
 if(Math.abs(n)<1000)return fmt(n)
 const units=['','k','M','B','T','Q']
 const magnitude=Math.abs(n)
 let scale=1,i=0
 while(magnitude>=scale*1000&&i<units.length-1){scale*=1000;i++}
 const precision=magnitude>=scale*100?1:10
 let value=Math.round(magnitude*precision/scale)/precision
 if(value===1000&&i<units.length-1){value=1;i++}
 return fmt(Math.sign(n)*value)+units[i]
}
function money(n,unit=d.currency,brief=false){
 if(!Number.isFinite(n))return '—'
 if(!/^[A-Z]{3}$/.test(unit))return fmt(n)+' '+unit
 const convert=unit===d.currency&&rate()
 const amount=convert?n*convert:n
 const format=new Intl.NumberFormat(locale(),{style:'currency',currency:convert?currency():unit,maximumFractionDigits:2})
 if(brief&&Math.abs(amount)>=1000){
  const symbol=format.formatToParts(amount).find(p=>p.type==='currency').value
  return symbol+'\u00a0'+compact(amount)
 }
 return format.format(amount)
}
const cash=n=>Number.isFinite(n)?money(n/100):'—'
const colors=['#b79aff','#6896f3','#31c6f9','#ffc02d','#fa797d','#38d39c','#8d9db4','#68778b','#e55c93']
const stages=['Definição','Planejamento','Pronto para Executar','Execução','Verificação','Concluído','Bloqueado','Cancelado','Falhado']
const stage=x=>en()?(['Definition','Planning','Ready','In progress','Verification','Completed','Blocked','Cancelled','Failed'][stages.indexOf(x)]||x):x
const tone=x=>colors[stages.indexOf(x)]||'#75d7fc'
const kinds=()=>({decisions:t('Decisões','Decisions'),deliveries:t('Entregas','Deliveries'),analyses:t('Análises','Analyses'),
 insights:'Insights',learnings:t('Aprendizados','Learnings'),questions:t('Perguntas','Questions'),conversations:t('Conversas','Conversations')})
const type=x=>x.tipo==='task'?x.spec?t('Tarefa','Task'):t('Tarefa avulsa','Standalone task'):x.tipo.toUpperCase()
const paths={
 help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3M12 17h.01',
 search:'M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0M16 16l6 6',
 bars:'M4 20V9M12 20V4M20 20v-7',
 pending:'M12 2a10 10 0 1 0 .1 0M12 7v6m0 3v1',
 brain:'M12 5a3 3 0 0 0-6 0 4 4 0 0 0-2.3 6.6A4 4 0 0 0 5 18a3.5 3.5 0 0 0 7 .5V5a3 3 0 0 1 6 0 4 4 0 0 1 2.3 6.6A4 4 0 0 1 19 18a3.5 3.5 0 0 1-7 .5M6 5v2m12-2v2M4 12l2 1m14-1-2 1M12 8q0 3-3 3m3-3q0 3 3 3M5 18q.5-2.5 3-2.5M19 18q-.5-2.5-3-2.5',
 folder:'M3 6a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2ZM3 10h18',
 chat:'M5 4h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-6 4V6a2 2 0 0 1 2-2ZM7 9h10M7 13h6',
 tasks:'M3 6l2 2 3-4M11 6h10M3 13l2 2 3-4M11 13h10M3 20l2 2 3-4M11 20h10',
 delivery:'M3 7l9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5',

 sidebar:'M3 4h18v16H3zM9 4v16M16 9l-3 3 3 3',
 refresh:'M20 7a9 9 0 1 0 1 8M20 2v6h-6',filter:'M3 5h18M6 12h12M10 19h4',settings:'M12 8a4 4 0 1 0 .1 0M10 2h4l.7 3 2 .9 2.7-1.3 2 3.6-2.3 2v3.6l2.3 2-2 3.6-2.7-1.3-2 .9-.7 3h-4l-.7-3-2-.9-2.7 1.3-2-3.6 2.3-2v-3.6l-2.3-2 2-3.6L7.3 6l2-1Z',
 overview:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',board:'M3 3h18v18H3zM8 8v8M12 8v5M16 8v9',trace:'M16 5H7a4 4 0 0 0 0 8h10a3 3 0 0 1 0 6H8M18 3a2 2 0 1 0 .1 0M6 17a2 2 0 1 0 .1 0',
 book:'M12 6Q7 2 2 4v15q5-2 10 2 5-4 10-2V4q-5-2-10 2v15',people:'M3 21v-2a6 6 0 0 1 12 0v2M9 3a4 4 0 1 0 .1 0M17 4q6 4 0 7M18 15q3 1 3 5',clock:'M12 2a10 10 0 1 0 .1 0M12 6v6l4 2',actions:'M13 2 4 14h7l-1 8 10-13h-8Z',decision:'M3 12l6 6L21 5',goal:'M12 2a10 10 0 1 0 .1 0M12 7a5 5 0 1 0 .1 0M12 12l9-9',campaign:'M3 9l17-6v16L3 13zM6 14l2 6h4l-2-5',money:'M12 2a10 10 0 1 0 .1 0M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8M12 5v14',guard:'M12 2l8 4v6q0 6-8 10-8-4-8-10V6zM8 12l3 3 5-6',
 close:'M5 5l14 14M5 19 19 5',arrow:'M4 12h16M14 6l6 6-6 6',down:'M6 9l6 6 6-6',copy:'M8 8h13v13H8zM4 16H3V3h13v1',download:'M12 3v12M7 10l5 5 5-5M3 16v5h18v-5',date:'M3 5h18v16H3zM7 3v4M17 3v4M3 10h18',list:'M3 5h18M3 12h18M3 19h18',github:'M12 .7a11.5 11.5 0 0 0-3.6 22.4c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.5-1.4-1.3-1.7-1.3-1.7-1.1-.8.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.9 2.7 1.3 3.4 1a2.5 2.5 0 0 1 .7-1.6c-2.6-.3-5.4-1.3-5.4-5.8 0-1.3.5-2.4 1.3-3.2-.2-.4-.6-1.6.1-3.2 0 0 1-.3 3.3 1.2a11 11 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.7 1.6.3 2.8.1 3.2.8.8 1.3 1.9 1.3 3.2 0 4.5-2.8 5.5-5.4 5.8.4.4.8 1.1.8 2.1v3.3c0 .3.2.7.8.6A11.5 11.5 0 0 0 12 .7Z'
}
function el(p,tag='div',cls='',txt){
 const node=document.createElement(tag);if(cls)node.className=cls;if(txt!=null)node.textContent=txt
 p?.append(node);return node
}
const box=(p,cls='card')=>el(p,'div',cls),text=(p,txt,cls='')=>el(p,'p',cls,txt),small=(p,x)=>el(p,'small','',x)
function icon(p,k,size=18){
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg'),path=document.createElementNS(svg.namespaceURI,'path')
 for(const [a,b] of Object.entries({viewBox:'0 0 24 24',width:size,height:size,fill:k==='github'?'currentColor':'none',stroke:k==='github'?'none':'currentColor','stroke-width':1.75,'stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':true}))svg.setAttribute(a,b)
 path.setAttribute('d',paths[k]);svg.append(path);p.append(svg);return svg
}
function btn(p,label,fn,cls='',ic){
 const b=el(p,'button',cls);b.type='button';if(ic)icon(b,ic);if(label)el(b,'span','',label)
 b.onclick=fn;return b
}
function pick(p,entries,val,fn,label){
 const x=el(p,'select');x.setAttribute('aria-label',label)
 for(const [k,n] of Object.entries(entries))x.add(new Option(n,k))
 x.value=val;x.onchange=()=>fn(x.value);return x
}
function field(p,label,value='',type='text'){
 const l=el(p,'label','',label),x=el(l,'input');x.type=type
 if(type==='checkbox')x.checked=!!value;else x.value=value||'';return x
}
// "All time" remains unbounded for queries. Only its date controls need concrete bounds.
let dataBounds
function fieldDates(period){
 if(period!=='all')return dates(period)
 if(dataBounds)return dataBounds
 let first='',last=''
 function include(value){
  const date=calendar(value)
  if(!date)return
  if(!first||date<first)first=date
  if(date>last)last=date
 }
 for(const rows of [all,P.memories,P.context?.files,d.events])for(const row of rows||[])include(updated(row))
 for(const row of d.receipts||[])include(row.updated)
 for(const row of demo.events)include(row.at.slice(0,10))
 for(const report of [...Object.values(d.reports),...Object.values(demo.reports)]){
  for(const row of report.days||[])include(row.day)
 }
 return dataBounds=[first,last]
}
function filterField(parent,label,arrow=true){
 const field=el(parent,'label','topField')
 small(field,label+':')
 if(arrow)icon(field,'down',16)
 return field
}
function periodFields(g,changed=()=>{},inline=false){
 const title=t('Período','Period')
 const period=pick(inline?filterField(g,title):el(g,'label','',title),periodLabels(),state.period,k=>{
  if(k!=='custom')[start.value,end.value]=fieldDates(k)
  changed(period)
 },title)
 function dateInput(label,value){
  if(!inline)return field(g,label,value,'date')
  const input=el(filterField(g,label,false),'input')
  input.type='date';input.value=value;input.ariaLabel=label
  return input
 }
 const values=fieldDates(state.period)
 const start=dateInput(t('Data inicial','Start date'),values[0])
 const end=dateInput(t('Data final','End date'),values[1])
 if(!inline)g.append(period.parentElement)
 start.oninput=end.oninput=e=>{period.value='custom';changed(e.target)}
 return {start,end,period}
}
function periodError(period,start,end){
 if(period!=='custom')return ''
 if(!start||!end)return t('Preencha as duas datas para aplicar o período.','Enter both dates to apply the period.')
 return start>end?t('A data inicial deve ser anterior ou igual à data final.','Start date must be on or before end date.'):''
}
function badge(p,label,c='#73d4ff'){const a=el(p,'span','status',label);a.style.setProperty('--tone',c);return a}
function stat(p,name,val,sub){const a=box(p,'stat');el(a,'span','tiny',name);el(a,'strong','',val??'—');if(sub)small(a,sub);return a}
function card(p,title,subtitle){const a=box(p);el(a,'h2','',title);if(subtitle)text(a,subtitle,'muted');return a}
function empty(p,msg=t('Nenhum registro neste período.','No records in this period.')){text(p,msg,'empty')}
function link(p,title,description,fn,status,tag){
 const b=btn(p,'',fn,'item'),a=box(b,'')
 el(a,'b','',title);if(description)small(a,description)
 if(tag)badge(b,tag)
 else statusBadge(b,status)
 icon(b,'arrow');return b
}
function statusLabel(status){
 const extra={Rascunho:t('Rascunho','Draft'),Registrado:t('Registrado','Recorded')}
 return stages.includes(status)?stage(status):Object.hasOwn(extra,status)?extra[status]:t('Indefinido','Undefined')
}
function statusBadge(b,status){
 return badge(b,statusLabel(status),status==='Rascunho'?tone('Planejamento'):tone(status))
}
function progress(p,n){const b=box(p,'bar');el(b,'i').style.width=Math.max(0,Math.min(n,100))+'%'}
// A single modal owns the navigation trail. Retain the original controls so
// returning to a list preserves its loaded pages, filters and scroll position.
function openDialog(){
 const m=el(document.body,'dialog')
 m.trail=[]
 m.oncancel=e=>{e.preventDefault();dismissPopup(m)}
 m.onclose=()=>{m.trail.length=0;m.remove()}
 function outside(e){
  const r=m.getBoundingClientRect()
  return e.target===m&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)
 }
 let startedOutside=false
 m.onpointerdown=e=>{startedOutside=e.button===0&&outside(e)}
 m.onpointercancel=()=>{startedOutside=false}
 m.onclick=e=>{
  if(startedOutside&&outside(e))dismissPopup(m)
  startedOutside=false
 }
 return m
}
function dismissPopup(m){
 if(!m.open)return
 if(!m.trail || m.trail.length<=1)return m.close()
 // Every opening owns its place, even when the same record appears twice.
 m.trail.pop()
 const page=m.trail.at(-1)
 m.className=page.cls
 m.setAttribute('aria-label',page.label)
 m.replaceChildren(page.h,page.body)
 m.scrollTop=page.scroll
 const focus=page.focus?.isConnected&&!page.focus.disabled?page.focus:page.close
 focus.focus({preventScroll:true})
}
function popup(title,sub,cls='',key=''){
 const m=document.querySelector('dialog[open]')||openDialog()
 // The temporary loading view is replaced by its result or retry.
 if(m.trail.at(-1)?.key==='loading')m.trail.pop()
 else if(m.open){
  const current=m.trail.at(-1)
  current.scroll=m.scrollTop
  current.focus=document.activeElement
 }
 const previous=m.trail.at(-1)
 m.replaceChildren()
 m.className=cls
 const h=box(m,'modalTop'),left=box(h,'')
 if(previous){
  const back=btn(left,t('Voltar','Back'),()=>dismissPopup(m),'modalBack','arrow')
  el(back,'span','backLabel',previous.label)
  back.title=previous.label
 }
 el(left,'h2','',title);if(sub)small(left,sub)
 const close=btn(h,'',()=>dismissPopup(m),'','close')
 close.ariaLabel=t('Fechar','Close')
 close.title=previous?t('Fechar e voltar (Esc)','Close and go back (Esc)'):t('Fechar (Esc)','Close (Esc)')
 const body=box(m,'detail')
 m.trail.push({key,cls,h,body,close,label:title})
 m.setAttribute('aria-label',title)
 if(!m.open)m.showModal()
 m.scrollTop=0
 close.focus({preventScroll:true})
 return {m,body,h}
}
function download(name,data,mime){
 const a=el(null,'a'),url=URL.createObjectURL(new Blob([data],{type:mime}))
 a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)
}
const jsonFile=(name,data)=>download(name,JSON.stringify(data,null,2),'application/json')
function seg(p,options,active,set){
 const row=box(p,'seg')
 for(const [key,value] of Object.entries(options))btn(row,value,()=>set(key),active===key?'active':'').setAttribute('aria-pressed',active===key)
}
const updated=x=>x.at||x.last||x.created||x.updated
const sortDate=(a,b)=>String(updated(b)||'').localeCompare(String(updated(a)||''))
const matchRows=rows=>rows.filter(x=>within(updated(x))).sort(sortDate)
const visibleTasks=()=>matchRows(tasks)
const records=()=>matchRows(P.memories)
// Historical examples never enter the live policy, receipts or executor state.
const demo=P.examples&&d.currency==='BRL'?P.examples:{goals:[],reports:{},events:[],routines:[]}
const historicalGoals=()=>demo.goals.filter(g=>demo.reports[g.id].days.some(x=>within(x.day)))
const visibleGoals=()=>d.goals.concat(historicalGoals())
const visibleReports=()=>reports.concat(historicalGoals().map(g=>[g.id,demo.reports[g.id]]))
const exampleEvents=()=>demo.events.filter(x=>within(x.at.slice(0,10)))
const visibleRoutines=()=>{
 const ids=new Set(exampleEvents().map(x=>x.routine))
 return d.routines.concat(demo.routines.filter(r=>ids.has(r.id)))
}
const events=()=>d.events.filter(x=>within(updated(x))).concat(exampleEvents()).sort(sortDate)
const decisionRows=()=>[...records().filter(x=>x.kind==='decisions'),...events().filter(x=>!x.example&&(x.kind==='round'||x.kind==='decision'))].sort(sortDate)
const actions=()=>events().filter(x=>actionKinds.has(x.kind))
const isFresh=()=>!!s.authority&&Date.now()-Date.parse(s.as_of)>=0&&Date.now()-Date.parse(s.as_of)<300000
function datesText(x){return dt(x,true)}
function stamp(){return datesText([d.at,d.projectAt].sort((a,b)=>Date.parse(b)-Date.parse(a))[0])}
function saveState(){history.replaceState({...state},'')}
function scope630(report,start='',end='',area=''){
 const matches=x=>(!area||x.area===area)&&(!(start||end)||x.day&&(!start||x.day>=start)&&(!end||x.day<=end))
 const tasks=report.tasks.filter(matches),decisions=report.decisions.filter(matches)
 const scope=tasks.filter(x=>!x.excluded), done=scope.filter(x=>x.state==='Concluído').length
 return {tasks,decisions,done,total:scope.length,rate:scope.length?Math.floor(100*done/scope.length)+'%':'—'}
}
function explain630(report,lang='pt-BR'){
 const t=(pt,en,es)=>lang.startsWith('en')?en:lang.startsWith('es')?es:pt
 const modal=document.createElement('dialog')
 modal.className='scope630'
 modal.style.cssText='color:#eef5ff;background:#0c111e;border:1px solid #384863;padding:20px;border-radius:18px;width:min(90vw,640px);max-height:82vh;overflow:auto;margin:auto'
 const add=(tag,text,host=modal)=>{const x=document.createElement(tag);x.textContent=text;host.append(x);return x}
 const back=add('button','×');back.style.cssText='float:right;color:inherit;background:#1d293b;border:0;border-radius:8px;font-size:22px;width:36px;height:36px;cursor:pointer'
 back.ariaLabel=t('Fechar','Close','Cerrar');back.onclick=()=>modal.close()
 const title=t('Base dos indicadores','Indicator details','Base de indicadores')
 modal.ariaLabel=title;add('h2',title)
 add('p',report.revision.slice(0,12)+' · '+report.timezone+' · '+(report.paired?new Date(report.generated).toLocaleString(lang):t('Atualização independente','Independent refresh','Actualización independiente')))
 add('p',t('Por data de criação. Compare a revisão dos dois painéis. Para gerar ambos, execute','By creation date. Compare both revisions. Rebuild with','Por fecha de creación. Compare ambas revisiones. Actualice con'))
 add('code','python -B .agents/tools/zaip.py paineis')
 const filters=add('div','');filters.style.cssText='display:flex;gap:10px;flex-wrap:wrap;margin:16px 0'
 const fields=[t('Início','Start','Inicio'),t('Fim','End','Fin'),t('Área','Area','Área')].map((label,i)=>{
  const host=add('label',label+' ',filters),input=add(i===2?'select':'input','',host)
  input.style.cssText='color:inherit;background:#152034;border:1px solid #34425d;border-radius:6px;padding:6px;max-width:100%'
  if(i<2)input.type='date'
  else for(const k of ['',...new Set([...report.tasks,...report.decisions].map(x=>x.area).filter(Boolean))])input.add(new Option(k||t('Todas','All','Todas'),k))
  input.onchange=()=>renderScope()
  return input
 })
 const summary=add('strong',''),list=add('div','')
 function renderScope(){
  const r=scope630(report,...fields.map(x=>x.value))
  summary.textContent=r.tasks.length+' '+t('tarefas','tasks','tareas')+' · '+r.done+'/'+r.total+' ('+r.rate+') · '+r.decisions.length+' '+t('decisões','decisions','decisiones')
  list.replaceChildren()
  for(const [heading,rows] of [[t('Excluídas do progresso','Excluded from progress','Excluidas del progreso'),r.tasks.filter(x=>x.excluded)],[t('Incluídas','Included','Incluidas'),r.tasks.filter(x=>!x.excluded)],[t('Decisões','Decisions','Decisiones'),r.decisions]]){
   const group=add('details','',list);group.style.marginTop='12px'
   add('summary',heading+' · '+rows.length,group).style.cursor='pointer'
   for(const x of rows)add('p',[x.id,x.day||'—',x.area,x.state].join(' · '),group).style.overflowWrap='anywhere'
  }
 }
 renderScope()
 document.body.append(modal);modal.onclose=()=>modal.remove();modal.showModal()
}
function bridge630(project,kind,id,panel){
 if(!project||!['task','choice','delivery'].includes(kind)||!id||!['dashboard','brain'].includes(panel))return null
 return '../'+panel+'/index.html#'+new URLSearchParams({project,kind,id})
}
function target630(project,hash){
 const p=new URLSearchParams(hash.slice(1)),kind=p.get('kind'),id=p.get('id')
 if(!project||project!==p.get('project')||!bridge630(project,kind,id,'dashboard')||id.length>220||/[\\/]/.test(id))return null
 return {kind,id}
}
function delivery630(file){
 return file?.split('/').at(-1)?.replace(/\.md$/i,'')
}
function brainLink630(host,kind,id){
 const url=bridge630(P.work610?.project630,kind,id,'brain')
 if(!url)return
 const b=btn(host,'Brain ↗',()=>{
  if(!b.dataset.hint){
   small(host,t('Se não abrir, procure no Brain pelo ID','If unavailable, search Brain by ID')+' · '+id)
   b.dataset.hint='1'
  }
  window.open(url,'_blank','noopener')
 })
}
async function arrive630(){
 if(!location.hash.startsWith('#project='))return
 const target=target630(P.work610?.project630,location.hash)
 const fail=()=>popup(t('Confira o projeto e procure pelo ID na origem.','Check project and original ID.'),null,'compact')
 if(!target)return fail()
 const {kind,id}=target
 if(kind==='choice'){
  const choices=projectChoices().filter(x=>x.id===id)
  if(choices.length!==1)return fail()
  const temp=document.createElement('div')
  choiceItem(temp,choices[0],(list,row,open)=>open())
  return
 }
 const matches=[]
 for await(const row of scan(kind==='task'?tasks:P.memories)){
  if(kind==='task'?row.id===id:row.kind==='deliveries'&&delivery630(row.file)===id)matches.push(row)
 }
 if(matches.length!==1)return fail()
 if(kind==='task')detail(matches[0]);else memoryView(matches[0])
}
