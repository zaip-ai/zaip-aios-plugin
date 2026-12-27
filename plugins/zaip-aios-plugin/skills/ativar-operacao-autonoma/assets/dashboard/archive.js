// O HTML público só lê páginas locais imutáveis. Nenhum script de dados roda no painel.
const cachePath='../../.local/dashboard/',cachePages=new Map()
const failText='Dados locais indisponíveis ou inconsistentes. Reaplique o setup do ZAIP-AIOS nesta pasta para reconstruir o painel.'
async function unzip(data,raw=false){
 const bytes=Uint8Array.from(atob(data),x=>x.charCodeAt(0))
 const res=new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')))
 return raw?res.arrayBuffer():res.json()
}
const simulationPath='../../.local/ensaio-504/1000000/.local/dashboard/'
const rowSources=new WeakMap()
async function readPage(id,raw=false,base=cachePath){
 const cacheKey=base+id
 if(!/^[a-f0-9]{64}$/.test(id))throw Error('Invalid part')
 if(!raw&&cachePages.has(cacheKey))return cachePages.get(cacheKey)
 const promise=new Promise((resolve,reject)=>{
  const frame=document.createElement('iframe')
  frame.hidden=true;frame.sandbox='allow-scripts'
  const clear=()=>{clearTimeout(timer);window.removeEventListener('message',receive);frame.remove()}
  const timer=setTimeout(()=>{clear();reject(Error('Missing part'))},8000)
  async function receive(event){
   if(event.source!==frame.contentWindow||event.origin!=='null')return
   clear()
   try{
    if(typeof event.data!=='string'||event.data.length>262144)throw Error('Invalid payload')
    const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(event.data))
    if([...new Uint8Array(hash)].map(x=>x.toString(16).padStart(2,'0')).join('')!==id)throw Error('Invalid digest')
    resolve(await unzip(event.data,raw))
   }catch(e){reject(e)}
  }
  window.addEventListener('message',receive)
  frame.src=base+'pages/'+id+'.html';document.body.append(frame)
 })
 if(!raw){
  cachePages.set(cacheKey,promise)
  if(cachePages.size>24)cachePages.delete(cachePages.keys().next().value)
 }
 try{return await promise}catch(e){cachePages.delete(cacheKey);throw e}
}
async function boot(){
 let rev=getComputedStyle(document.documentElement).getPropertyValue('--zaip-revision').trim()
 if(!/^r[a-f0-9]{64}$/.test(rev))throw Error('Missing cache')
 const manifest=await readPage(rev.slice(1))
 if(manifest.schema!==1)throw Error('Unknown cache')
 const buffers=[]
 // Count the manifest, each verified part, local indexing and the initial render.
 bootProgress.max=manifest.parts.length+3
 let done=1
 updateStartup(done,bootText('Lendo dados locais…','Reading local data…'))
 for(let i=0;i<manifest.parts.length;i+=4){
  buffers.push(...await Promise.all(manifest.parts.slice(i,i+4).map(async id=>{
   const part=await readPage(id,true)
   updateStartup(++done)
   return part
  })))
 }
 bootLabel.textContent=bootText('Organizando registros…','Organizing records…')
 const snapshot=await new Response(new Blob(buffers)).json()
 const panel=snapshot.projectView
 for(const source of [panel.archive,snapshot.operationsArchive,panel.simulation]){
  if(!source)continue
  const model=await unzip(source)
  model.simulation=source===panel.simulation
  if(model.simulation&&model.groups.some(([,month,days])=>month>='2026-12'||days.some(([day])=>day>='2026-12-01')))throw Error('Invalid simulation dates')
  if(model.simulation&&model.examples){
   const demo=model.examples
   if(demo.goals.some(g=>g.last>='2026-12-01')||demo.events.some(x=>x.at>='2026-12-01')||
      Object.values(demo.reports).some(r=>r.days.some(x=>x.day>='2026-12-01')))throw Error('Invalid example dates')
   panel.examples=demo
  }
  for(const [i,[kind,month,days,pages]] of model.groups.entries()){
   const group={kind,month,pages,model,aux:model.aux?.[i]}
   // Older receipt indexes group by day and state only.
   if(kind==='receipt')group.byRoutine=days[0]?.length===4
   for(const [day,...fields] of days){
    const n=fields.pop()
    const r={at:day,_group:group,_weight:n,_key:JSON.stringify([day,...fields])}
    if(kind==='context')panel.context.files.push({...r,path:fields[0]})
    else if(kind==='event')snapshot.events.push({...r,kind:fields[0],owner:fields[1],routine:fields[2]})
    else if(kind==='receipt')snapshot.receipts.push({...r,updated:day,state:fields[0],routine:fields[1]})
    else if(['task','spec','prd'].includes(kind)){
     const [coluna,spec]=fields
     if(!Object.hasOwn(panel.columns,coluna))panel.columns[coluna]=[]
     panel.columns[coluna].push({...r,tipo:kind,coluna,spec})
    }else panel.memories.push({...r,kind})
   }
  }
 }
 updateStartup(++done,bootText('Montando o painel…','Building dashboard…'))
 return {snapshot,rev}
}
const {snapshot,rev}=await boot().catch(()=>{
 loader.lang='pt-BR'
 recoveryScreen(loader)
 return new Promise(()=>{}) // Keep the recovery screen until the new revision reloads.
})
const weight=rows=>rows.reduce((n,r)=>n+(r._weight||1),0)
const archived=rows=>rows.some(r=>r._group)
function keyOf(g,x){
 const fields=g.kind==='event'?[x.kind,x.owner??null,x.routine??null]:g.kind==='receipt'?(g.byRoutine?[x.state,x.routine??null]:[x.state]):
  g.kind==='context'?[x.path.split('/')[0]]:[x.coluna??null,!!x.spec]
 return JSON.stringify([x._day,...fields])
}
// Só lê as partições representadas nas linhas filtradas. Intercala páginas por data.
async function* scan(rows,progress,valid=()=>true){
 const wanted=new Map(),plain=[]
 for(const r of rows){
  if(!r._group){plain.push(r);continue}
  if(!wanted.has(r._group))wanted.set(r._group,new Set())
  wanted.get(r._group).add(r._key)
 }
 const pages=[]
 for(const [g,set] of wanted){
  let lo='9999',hi=''
  for(const k of set){const day=JSON.parse(k)[0];if(day<lo)lo=day;if(day>hi)hi=day}
  for(const [key,start,end] of g.pages)if(end<=hi&&start>=lo&&(!g.matches||g.matches.has(key)))pages.push({start,key,g,set})
 }
 pages.sort((a,b)=>b.start.localeCompare(a.start))
 const streams=[]
 if(plain.length)streams.push(plain.sort(sortDate).reverse())
 let pos=0
 if(progress)progress.max=pages.length||1
 while(valid()&&(pos<pages.length||streams.length)){
  let best=0
  for(let j=1;j<streams.length;j++)if(sortDate(streams[j].at(-1),streams[best].at(-1))<0)best=j
  const top=streams[best]?.at(-1)
  if(pos<pages.length&&(!top||pages[pos].start>=(top._day||calendar(updated(top))))){
   const {key,g,set}=pages[pos++]
   const part=(await modelPage(g.model,key)).filter((x,i)=>(!g.matches||g.matches.get(key)[i])&&set.has(keyOf(g,x)))
   if(progress)progress.value=pos
   if(part.length)streams.push(part.reverse())
   continue
  }
  yield streams[best].pop()
  if(!streams[best].length)streams.splice(best,1)
 }
}
function pageError(node,retry){
 node.replaceChildren()
 text(node,t(failText,'Local data unavailable. Run setup again to rebuild the dashboard.'),'warn')
 if(retry)btn(node,t('Tentar novamente','Retry'),retry)
}
function paged(node,rows,size,paint,test=null,more=true){
 const host=box(node,'archivePages')
 const valid=()=>host.isConnected
 const progress=el(host,'progress')
 progress.setAttribute('aria-label',t('Lendo páginas','Reading pages'))
 const cursor=scan(rows,progress,valid)
 let pending
 async function step(){
  progress.hidden=false
  try{
   const batch=[]
   if(pending)batch.push(pending)
   pending=null
   while(batch.length<=size){
    const item=await cursor.next()
    if(item.done||!valid())break
    if(!test||test(item.value))batch.push(item.value)
    if(!more&&batch.length===size)break
   }
   if(!valid())return
   if(batch.length>size)pending=batch.pop()
   progress.hidden=true
   if(batch.length)paint(host,batch)
   else empty(host)
   if(pending&&more){
    const b=btn(host,t('Mostrar mais','Show more'),()=>{b.remove();step()})
   }
  }catch{pageError(host,()=>{host.remove();paged(node,rows,size,paint,test,more)})}
 }
 step()
}
function shard(token){
 let n=0
 for(const byte of new TextEncoder().encode(token))n=(n*31+byte)&255
 return n
}
async function modelPage(model,key){
 const rows=await readPage(key,false,model.simulation?simulationPath:cachePath)
 for(const row of rows)rowSources.set(row,model)
 return rows
}
async function linked(model,tokens,kind,valid=()=>true){
 const hits=new Set(),result=[],pages=[]
 for(const part of new Set([...tokens].map(shard))){
  const suffixes=[...tokens].filter(k=>shard(k)===part).map(k=>k.match(/[0-9]+$/)?.[0])
  for(const [i,id] of (model.links[part]||[]).entries()){
   const bounds=model.ranges?.[part]?.[i]
   if(!bounds||suffixes.some(x=>!x||x.length>15||(+x>=bounds[0]&&+x<=bounds[1])))pages.push(id)
  }
 }
 // Filter the index before reading data. Preserve index order, even when
 // several hits share a page or I/O completes out of order.
 const base=model.simulation?simulationPath:cachePath
 for(let i=0;i<pages.length;i+=5){
  if(!valid())return []
  const batch=await Promise.all(pages.slice(i,i+5).map(id=>readPage(id,false,base)))
  const slots=new Map()
  for(const links of batch)for(const [token,g,p,idx] of links){
   if(!tokens.has(token)||(kind&&model.groups[g][0]!==kind))continue
   const address=g+':'+p+':'+idx
   if(hits.has(address))continue
   hits.add(address)
   const key=model.groups[g][3][p][0]
   if(!slots.has(key))slots.set(key,[])
   slots.get(key).push([result.length,idx])
   result.push(null)
  }
  const keys=[...slots.keys()]
  for(let j=0;j<keys.length;j+=5){
   if(!valid())return []
   await Promise.all(keys.slice(j,j+5).map(async key=>{
    const rows=await modelPage(model,key)
    for(const [slot,idx] of slots.get(key))result[slot]=rows[idx]
   }))
  }
 }
 return result
}

const hydrated=new WeakSet()
async function loadTrace(row,valid){
  const model=rowSources.get(row)
  const keys=new Set(),chats=new Set()
  if(row.tipo==='task'){
   keys.add('mem:'+row.id)
   for(const id of row.depende||[])keys.add('task:'+id)
  }else keys.add('children:'+row.id)
  if(row.spec)keys.add('spec:'+row.spec)
  if(row.prd)keys.add('prd:'+row.prd)
  if(row.chat)chats.add('chat:'+row.chat)
  const first=await linked(model,keys,null,valid)
  const extra=new Set()
  for(const x of first){
   if(row.tipo==='prd'&&x.tipo==='spec')extra.add('children:'+x.id)
   if(x.prd)extra.add('prd:'+x.prd)
   if(x.chat&&x.task===row.id)chats.add('chat:'+x.chat)
  }
  // The task needs only the conversation itself. Its full thread is loaded
  // on demand in conversationLinks, not for every task sharing that chat.
  const [parents,threads]=await Promise.all([
   linked(model,extra,null,valid),linked(model,chats,'conversations',valid)
  ])
  if(!valid())return
  const found=[row,...first,...parents,...threads]
  for(const x of found){
   if(x.tipo){
    linkedWork.set(x.tipo+':'+x.id,x)
    if(x.tipo==='task')taskById.set(x.id,x)
   }else if(x.file)linkedMemory.set(x.file,x)
   const id=x.task||(x.tipo==='task'&&x.id)
   if(x.chat&&id){
    if(!chatTasks.has(x.chat))chatTasks.set(x.chat,new Set())
    chatTasks.get(x.chat).add(id)
   }
  }
  hydrated.add(row)
}
