// A rebuild is explicit. Never request disk access during ordinary navigation.
const publicTeam=__TEAM__
const bytes=s=>new TextEncoder().encode(s)
async function digest(raw){
 return [...new Uint8Array(await crypto.subtle.digest('SHA-256',raw))].map(x=>x.toString(16).padStart(2,'0')).join('')
}
async function storeLocal(dir,name,value){
 const file=await dir.getFileHandle(name,{create:true})
 const writer=await file.createWritable()
 try{await writer.write(value);await writer.close()}catch(e){await writer.abort().catch(()=>{});throw e}
}
async function compressed(raw){
 const out=new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer())
 let binary=''
 for(let i=0;i<out.length;i+=8192)binary+=String.fromCharCode(...out.subarray(i,i+8192))
 return btoa(binary)
}
async function putBlock(dir,raw){
 const data=await compressed(raw)
 if(data.length>261800)return null
 const id=await digest(bytes(data))
 const text="<!doctype html><meta charset=utf-8><meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none';script-src 'unsafe-inline'\"><script>parent.postMessage('"+data+"','*')<\/script>"
 const name=id+'.html'
 if(await readLocal(dir,name)!==text)await storeLocal(dir,name,text)
 return id
}
async function readLocal(root,path){
 try{
  const parts=path.split('/'),name=parts.pop()
  for(const k of parts)root=await root.getDirectoryHandle(k)
  return await (await (await root.getFileHandle(name)).getFile()).text()
 }catch(e){if(e.name==='NotFoundError')return null;throw e}
}
async function makePages(dir,buckets,step){
 const groups=[],aux=[],index={},ranges={},totals={},refs=new Map()
 async function split(rows,size,save){
  for(let offset=0;offset<rows.length;offset+=size){
   const batch=rows.slice(offset,offset+size)
   const hash=await putBlock(dir,bytes(JSON.stringify(batch)))
   if(hash)save(hash,batch)
   else if(batch.length>1)await split(batch,Math.ceil(batch.length/2),save)
   else throw Error('Um registro excedeu o tamanho máximo de página.')
  }
 }
 for(const [name,rows] of buckets){
  const [kind,month]=name.split('|'),days=new Map(),pages=[],g=groups.length
  for(const period of ['*',month,month.slice(0,4)]){
   const group=totals[period]??={}
   group[kind]=(group[kind]||0)+rows.length
  }
  rows.sort((a,b)=>b._day.localeCompare(a._day)||b.at.localeCompare(a.at))
  const terms=[],stats=[]
  await split(digestStats(rows,kind),10000,id=>stats.push(id))
  aux.push([terms,stats])
  await split(rows,1024,(hash,batch)=>{
   const words=new Set()
   for(const x of batch){
    const fields=[x.id,x.title,x.owner,x.area,x.spec,x.prd,x._prd,x.kind,x.text,x.task,x.chat,x.file,x.path]
    for(const w of fields.join(' ').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').match(/[a-z]{3,}/g)||[])words.add(w)
   }
   const indexText=[...words].join(' ')
   terms.push(indexText.length>4096?null:indexText)
   batch.forEach((x,i)=>{
    const k=keyOf({kind},x)
    days.set(k,(days.get(k)||0)+1)
    const add=token=>{
     const bucket=shard(token)
     if(!refs.has(bucket))refs.set(bucket,[])
     refs.get(bucket).push([token,g,pages.length,i])
    }
    if(x.tipo)add(x.tipo+':'+x.id)
    if(x.spec||x.prd)add('children:'+(x.spec||x.prd))
    if(x.task)add('mem:'+x.task)
    if(x.chat)add('chat:'+x.chat)
   })
   pages.push([hash,batch[0]._day,batch.at(-1)._day,batch.length])
  })
  groups.push([kind,month,[...days].map(([k,n])=>[...JSON.parse(k),n]),pages])
  step()
 }
 for(const [key,list] of refs){
  index[key]=[]
  ranges[key]=[]
  await split(list,12000,(hash,batch)=>{
   index[key].push(hash)
   const ids=batch.map(([token])=>token.match(/[0-9]+$/)?.[0])
   ranges[key].push(ids.every(x=>x&&x.length<=15)?[Math.min(...ids),Math.max(...ids)]:null)
  })
 }
 return compressed(bytes(JSON.stringify({groups,links:index,ranges,totals,aux,format:2})))
}
function memoryRow(kind,path,text,at){
 const file='.agents/'+path,stem=path.split('/').at(-1).slice(0,-3).replace(/^\d{4}_\d{1,2}_\d{1,2}_/,'')
 const parts=path.split('/'),date=parts.slice(-4,-1)
 if(date.length===3&&date.every(k=>/^\d+$/.test(k))&&parts.at(-1).startsWith(date.join('_')+'_')){
  const day=date.map(k=>k.padStart(2,'0')).join('-')
  if(day!==at.slice(0,10))at=day
 }
 if(kind==='conversations'){
  const meta=text.startsWith('---\n{')?JSON.parse(text.split('\n',2)[1]):{}
  return {file,kind,at:meta.registrada_em||at,chat:meta.id||stem,text:(meta.assunto||meta.id||stem).slice(0,600),status:meta.formato==='zaip-chat-aberto-1'?'Rascunho':'Registrado'}
 }
 const match=text.match(/^# [^\n]+\n+Chat: ([\w-]+)\nMarco: ([\w-]+)(?:\nArea: [\w-]+)?\n+/)
 const chat=match?.[1],task=chat&&stem.startsWith(chat+'.')&&stem.endsWith('.'+match[2])?stem.split('.')[1]:text.match(/^(?:Task|Tarefa|Task-ID):\s*([\w-]+)\s*$/im)?.[1]
 return {file,kind,at,task,chat,text:text.slice(match?.[0].length||0,4096).trim()||stem,truncated:text.length>4096,status:'Registrado'}
}
function taskRow(card,path,at){
 const states={'Rascunho':'Planejamento','Backlog':'Planejamento','Pronto':'Pronto para Executar','Em execução':'Execução','Concluído':'Concluído','Bloqueado':'Bloqueado','Cancelado':'Cancelado','Falhado':'Falhado'}
 if(card.format!=='zaip-task-1'||!Object.hasOwn(states,card.estado)||!path.endsWith('/'+card.id+'.json'))throw Error('Tarefa incompatível.')
 const attempts=card.tentativas.map(x=>({executor:x.executor,inicio:x.inicio,fim:x.fim,estado:x.estado,fase:x.fase,atividade:x.atividade,resultado:x.resultado,proximo:x.proximo,proof:x.evidencias||{},refs:x.referencias||[]}))
 const last=attempts.at(-1),moves=card.movimentos||[]
 return {tipo:'task',id:card.id,title:card.escopo.slice(0,220),body:card.escopo.slice(0,4096),area:card.area,estado:card.estado,
  coluna:card.pendencia_memoria?'Bloqueado':card.estado==='Em execução'&&last?.fase==='Verificação'?'Verificação':states[card.estado],
  at:moves.at(-1)?.em||last?.fim||last?.inicio||card.criada_em||at,created:card.criada_em,owner:card.owner||last?.executor,
  spec:card.spec,depende:card.depende,criteria:card.criterios,attempts,moves,chat:card.registro_memoria?.conversa,priority:card.prioridade||card.risk,
  due:card.deadline||card.prazo||card.due,arquivo:'.agents/'+path,decision:card.decisao}
}
function docRow(kind,path,text,at){
 const tipo=kind==='specs'?'spec':'prd',id=path.split('/').at(-1).slice(0,-3).replace(/^\d{4}_\d{1,2}_\d{1,2}_/,'')
 const fields=text.replace(/^(?:\x60{3}|~~~)[\s\S]*?^(?:\x60{3}|~~~).*$/gm,'')
 const estado=fields.match(/^Estado:[ \t]*(.+)$/im)?.[1].trim()||'Sem estado'
 const prd=tipo==='spec'?fields.match(/^PRD(?: relacionado(?: \(se houver\))?)?:[ \t]*([\w-]+)/im)?.[1]:null
 let stage=Object.hasOwn(publicTeam.states,estado.toLowerCase())?publicTeam.states[estado.toLowerCase()]:null
 if(tipo==='spec'&&stage==='Pronto para Executar'&&estado!=='Aprovada')stage='Planejamento'
 return {tipo,id,at,estado,prd,coluna:stage||(tipo==='spec'?'Planejamento':'Definição'),title:text.match(/^#\s+(.+)/m)?.[1]||id,
  arquivo:'.agents/'+path,body:text.slice(0,32768),truncated:text.length>32768}
}
function rollup(work){
 const children=new Map()
 for(const x of work.values()){
  const key=x.tipo==='task'?'spec:'+x.spec:'prd:'+x.prd
  if(!children.has(key))children.set(key,[])
  children.get(key).push(x)
  if(x.tipo==='task'){
   x._prd=work.get('spec:'+x.spec)?.prd
   if(x.estado==='Pronto'&&x.depende.some(id=>work.get('task:'+id)?.estado!=='Concluído'))x.coluna='Bloqueado'
  }
 }
 for(const type of ['spec','prd'])for(const x of work.values()){
  if(x.tipo!==type)continue
  const rows=children.get(type+':'+x.id)||[]
  if(type==='prd'){
   x.specs=rows.length
   x.specs_concluidas=rows.filter(r=>r.coluna==='Concluído').length
  }
  x.tasks=rows.reduce((n,r)=>n+(r.tasks??1),0)
  x.tasks_concluidas=rows.reduce((n,r)=>n+(r.tasks_concluidas??Number(r.coluna==='Concluído')),0)
  if(x.coluna==='Concluído'&&rows.some(r=>r.coluna!=='Concluído'))x.coluna='Verificação'
  else if(['Pronto para Executar','Execução'].includes(x.coluna)&&rows.length){
   if(rows.some(r=>['Bloqueado','Cancelado','Falhado'].includes(r.coluna)))x.coluna='Bloqueado'
   else if(rows.every(r=>['Verificação','Concluído'].includes(r.coluna)))x.coluna='Verificação'
   else if(rows.some(r=>['Execução','Verificação','Concluído'].includes(r.coluna)))x.coluna='Execução'
  }
 }
}

async function rebuildWork610(root,agents){
 const read=async path=>JSON.parse(await readLocal(agents,path))
 const marker=await read('work/layout.json')
 if(marker&&(marker.format!=='zaip-work'||marker.version!==1))throw Error('Work incompatível')
 const stable=value=>JSON.stringify(value,(_,x)=>x&&typeof x==='object'&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x)
 const files=new Map(),pending=[],rows=[]
 let index,hasOld=false,hasNew=false
 async function each(path,fn){
  let folder=agents
  try{for(const part of path.split('/'))folder=await folder.getDirectoryHandle(part)}
  catch(e){if(e.name==='NotFoundError')return;throw e}
  for await(const h of folder.values())if(h.kind==='file'&&h.name.endsWith('.json')){
   const file=path+'/'+h.name
   await fn(JSON.parse(await (await h.getFile()).text()),h,file)
  }
 }
 for(const source of marker?['work','memories']:['memories','work']){
  const data=await read(source+'/journeys/index.json')
  if(data){
   if(data.version!==1||index&&stable(index)!==stable(data))throw Error('Confira as jornadas')
   index=data
  }
  let found=!!data
  await each(source+'/tasks',(card,h,path)=>{
   found=true
   if(h.name!==card.id+'.json')throw Error('Confira o ID de tarefa')
   const previous=files.get(card.id)
   if(previous&&stable(previous.card)!==stable(card))throw Error('Conflito de tarefa')
   if(!previous)files.set(card.id,{card,h,path})
  })
  if(source==='memories')hasOld=found
  else hasNew=found
 }
 for(const {card:c} of files.values()){
  const link=index?.links?.[c.id]
  rows.push({id:c.id,title:c.escopo.slice(0,120),area:c.area,owner:c.owner,executor:c.tentativas.at(-1)?.executor,
   topics:c.topics,deadline:c.deadline||c.prazo||c.due,urgent:c.urgent,depende:c.depende,estado:c.estado,
   journey:link?.journey,subjourney:link?.subjourney,link:link?.status})
 }
 const decisions=new Map()
 for(const area of ['business','product','technology','growth','finance','operations',null]){
  await each(area?'decisions/'+area:'memories/decisions',(doc,h)=>{
   if(doc.kind!=='decisions'||(area&&doc.area!==area)||h.name!==doc.id+'.json')throw Error('Confira a identidade da decisão')
   if(decisions.has(doc.id)&&stable(decisions.get(doc.id))!==stable(doc))throw Error('Decisão divergente em duas pastas')
   decisions.set(doc.id,doc)
  })
 }
 for(const {id,status,title,owner,area,topics,deadline,suggested} of decisions.values()){
  if(status==='pending')pending.push({id,title,owner,area,topics,deadline,suggested:suggested?.kind||String(suggested||'')})
 }
 const choices=Array.from(decisions.values(),({id,title,status,validity,area,owner,approved_by,created_at,approved_at,updated_at,summary,original})=>
  ({id,title,status,validity,area,owner,approved_by,created_at,approved_at,updated_at,text:summary||original||''}))
 const cfg=JSON.parse(await readLocal(root,'.local/zaip-aios/storage.json'))||{}
 const nodes=(index?.journeys||[]).map(({id,name,parent,state})=>({id,name,parent,state}))
 return {files,view:{version:marker?.version,mixed:marker?hasOld:hasNew,nodes,pending,choices,rows,
  provider:cfg.provider||'google',folder:/^[\p{L}\p{N} _.-]{1,120}$/u.test(cfg.meeting_folder||'')?cfg.meeting_folder:'Google Meet',count:cfg.folders?.length||0}}
}

async function rebuildProject(root,report){
 const error=message=>{throw new Error(message)}
 const template=document.querySelector('meta[name="zaip-template"]').content
 const name=decodeURIComponent(location.pathname.split('/').at(-4))
 if(root.name!==name||!(await readLocal(root,'.agents/dashboard/index.html'))?.includes('name="zaip-template" content="'+template+'"'))
  error('Selecione a raiz deste projeto, que contém a pasta .agents.')
 const agents=await root.getDirectoryHandle('.agents')
 const setup=JSON.parse(await readLocal(agents,'zaip-aios/setup.json'))
 if(typeof setup?.enabled!=='boolean')error('Confira o setup deste projeto.')
 for(const file of ['policies/autonomy-policy.json','policies/operations-checkpoint.json']){
  if(await readLocal(agents,file)!==null)error('Este projeto tem controles de operação. Use o setup para validar os dados e preservar o histórico.')
 }
 const before=await readLocal(root,'.local/dashboard/revision.css')
 const current=getComputedStyle(document.documentElement).getPropertyValue('--zaip-revision').trim()
 if(current&&before&&!before.includes(current))error('A pasta ou revisão mudou. Reabra o painel deste projeto.')
 const folders=[],work=new Map(),buckets=new Map(),pending=[]
 const {files,view}=await rebuildWork610(root,agents)
 for(const {h,path} of files.values())pending.push([h,'tasks',path])
 const kinds=['prds','specs','conversations','analyses','deliveries','decisions','receipts']
 async function walk(dir,kind,prefix='',depth=0){
  for await(const h of dir.values()){
   const n=h.name,path=prefix+n
   if(/^[.~]|^(?:node_modules|__pycache__)$|\.(?:key|pem|p12|pfx|kdbx)$/i.test(n))continue
   if(h.kind==='directory'){
    if(kind==='context')folders.push(path)
    else if(kind==='tasks'||depth>=3||!/^\d+$/.test(n))continue
    await walk(h,kind,path+'/',depth+1)
   }else if(kind==='context'||((depth===0||depth===3)&&n.toLowerCase()!=='readme.md'&&n.endsWith(kind==='tasks'?'.json':'.md'))){
    pending.push([h,kind,path])
    if(pending.length%250===0)report('Localizando arquivos · '+pending.length)
   }
  }
 }
 const memories=await agents.getDirectoryHandle('memories')
 for await(const dir of memories.values())if(dir.kind==='directory'&&kinds.includes(dir.name))await walk(dir,dir.name)
 for await(const dir of agents.values())if(dir.name==='context'&&dir.kind==='directory')await walk(dir,'context')
 let count=0
 async function parse([handle,kind,path]){
  const f=await handle.getFile(),at=new Date(f.lastModified).toISOString()
  let x
  if(kind==='context')x={path,at,size:f.size}
  else{
   const file=kind==='tasks'?path:'memories/'+kind+'/'+path
   const body=(await (['tasks','prds','specs'].includes(kind)?f:f.slice(0,16384)).text()).replace(/\r\n/g,'\n')
   x=kind==='tasks'?taskRow(JSON.parse(body),file,at):['prds','specs'].includes(kind)?docRow(kind,file,body,at):memoryRow(kind,file,body.slice(0,4097),at)
   if(x.tipo){
    const id=x.tipo+':'+x.id
    if(work.has(id))error('ID duplicado em '+file)
    work.set(id,x)
   }
  }
  const dt=new Date(x.at)
  if(!Number.isFinite(+dt))error('Data inválida em '+path)
  x._day=x.at.length===10?x.at:new Date(+dt-dt.getTimezoneOffset()*60000).toISOString().slice(0,10)
  const key=(x.tipo||kind)+'|'+x._day.slice(0,7)
  if(!buckets.has(key))buckets.set(key,[])
  buckets.get(key).push(x)
 }
 while(pending.length){
  const batch=pending.splice(-12)
  await Promise.all(batch.map(parse))
  count+=batch.length
  report('Lendo arquivos · '+count+' / '+(count+pending.length),count,count+pending.length)
 }
 rollup(work)
 work.clear()
 const local=await root.getDirectoryHandle('.local',{create:true})
 if(await readLocal(local,'.gitignore')===null)await storeLocal(local,'.gitignore','*\n')
 const cache=await local.getDirectoryHandle('dashboard',{create:true})
 const pages=await cache.getDirectoryHandle('pages',{create:true})
 let done=0
 report('Gerando páginas…')
 const archive=await makePages(pages,buckets,()=>report('Agrupando por mês · '+(++done)+' / '+buckets.size,done,buckets.size))
 report('Salvando o índice em .local/dashboard/…')
 const documents={}
 for(const path of publicTeam.docs){
  documents[path]=(await readLocal(agents,path))!==null
 }
 const projectView={work610:view,folder:root.name,repo:null,context:{folders,files:[]},columns:{},memories:[],documents,
  settings:{version:publicTeam.version,profile:setup.profile,delegate:setup.delegate,stack:null,versions:{},python:'—'},
  warnings:['Prévia reconstruída no navegador. Use o setup para validar aprovações, configurações e dados da operação.'],archive}
 const marker=await readLocal(local,'ensaio-504/ativo.sha256')
 if(marker){
  const simulation=await readLocal(local,'ensaio-504/1000000/model.b64')
  if(!simulation||await digest(bytes(simulation))!==marker.trim())error('Confira o índice da simulação local.')
  projectView.simulation=simulation
 }
 const at=new Date().toISOString()
 const data={projectView,team:publicTeam.team,squads:publicTeam.squads,skills:publicTeam.skills,agents:publicTeam.team.map(x=>x.name),
  enabled:false,projectEnabled:setup.enabled,policyEnabled:false,timezone:'UTC+00:00',at,projectAt:at,security:{},alerts:[],goals:[],reports:{},currency:'BRL',routines:[],events:[],receipts:[],requests:[],business:root.name}
 const raw=bytes(JSON.stringify(data)),parts=[]
 for(let i=0;i<raw.length;i+=175000)parts.push(await putBlock(pages,raw.slice(i,i+175000)))
 const key=await putBlock(pages,bytes(JSON.stringify({schema:1,parts,template})))
 if(!key||parts.includes(null))error('Índice muito grande. Use o setup.')
 if(await readLocal(cache,'revision.css')!==before)error('Outra atualização terminou. Reabra o painel.')
 if(before&&/^:root\{--zaip-revision:r[a-f0-9]{64}\}\s*$/.test(before))await storeLocal(cache,'previous.css',before)
 await storeLocal(cache,'revision.css',':root{--zaip-revision:r'+key+'}\n')
}
function recoveryScreen(node){
 const panel=document.createElement('div')
 panel.className='rebuild'
 node.replaceChildren(panel)
 const add=(tag,value)=>{const el=document.createElement(tag);el.textContent=value;panel.append(el);return el}
 add('strong','Reconstruir dados locais')
 add('p','Selecione a raiz do repositório e autorize o acesso. O painel lê as memórias e o índice do contexto e grava a prévia em .local/dashboard/.')
 const status=add('span',''),progress=add('progress','')
 progress.hidden=true
 const report=(message,n,max)=>{
  status.textContent=message;progress.hidden=false
  if(max){progress.max=max;progress.value=n}else progress.removeAttribute('value')
 }
 if(window.showDirectoryPicker&&window.CompressionStream){
  const button=add('button','Selecionar pasta e reconstruir')
  button.className='primary'
  button.onclick=async()=>{
   button.disabled=true
   try{
    const root=await window.showDirectoryPicker({mode:'readwrite',id:'zaip-project'})
    report('Conferindo o projeto…')
    await rebuildProject(root,report)
    location.reload()
   }catch(e){
    progress.hidden=true;button.disabled=false
    status.textContent=e.name==='AbortError'?'Seleção cancelada.':e.name==='Error'?e.message:'Falha na leitura ou gravação. Confira a pasta, os arquivos e as permissões ou use o setup.'
   }
  }
 }else status.textContent='Abra o arquivo no Chrome ou Edge para selecionar a pasta.'
 add('small','Para a atualização completa, peça ao Codex para reaplicar o setup do ZAIP-AIOS neste projeto.')
}
