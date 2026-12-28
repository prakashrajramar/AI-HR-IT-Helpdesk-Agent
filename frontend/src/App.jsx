import Markdown from 'react-markdown'
import {askHelpdesk} from './chat.mjs'
import {useEffect, useRef, useState} from 'react'
import {Bot, PanelLeft, Plus, Ticket, Moon, Sun, MessageSquare, Mic, ArrowUp, ArrowUpRight, CalendarDays, KeyRound, Laptop, BookOpen, Volume2, X, Trash2} from 'lucide-react'
import './assist.css'

const ticketUrl = 'http://127.0.0.1:8000/tickets'
async function ticketRequest(body) {
  const response = await fetch(ticketUrl, {
    ...(body ? {method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(body)} : {}),
    signal:AbortSignal.timeout(15000)
  })
  if (!response.ok) {
    if(response.status===404) throw Error('Start ticket_app:app on port 8000.')
    const data=await response.json().catch(()=>({}))
    throw Error(typeof data.detail==='string'?data.detail:'Ticket service unavailable.')
  }
  return response.json()
}

const samples = [
  [CalendarDays, 'Sick leave', 'What is the purpose of sick leave?'],
  [KeyRound, 'Password reset', 'How can I request a password reset from IT?'],
  [BookOpen, 'Leave request', 'Can you draft a short leave request for tomorrow?'],
  [Laptop, 'IT support', 'What information should I include in a laptop support ticket?']
]

export default function App(){
  const [dark,theme] = useState(true)
  const [open,sidebar] = useState(innerWidth >= 800)
  const [chats,save] = useState([])
  const [id,select] = useState(null)
  const [draft,edit] = useState('')
  const [tickets,record] = useState([])
  const [issue,describe] = useState('')
  const [status,notice] = useState('')
  const box=useRef(null), modal=useRef(null), end=useRef(null), voice=useRef(null)
  const chat=chats.find(c=>c.id===id)
  useEffect(()=>{end.current?.scrollIntoView({block:'nearest'})},[chat])
  useEffect(()=>{document.title='AssistIQ | Employee helpdesk'
    return ()=>{voice.current?.abort(); window.speechSynthesis?.cancel()}
  },[])

  const [category,choose]=useState('IT')
  const [saving,lock]=useState(false)
  const [feedback,report]=useState('')
  const [loadState,loaded]=useState('loading')
  const generation=useRef(0)
  async function reloadTickets(){
    const key=++generation.current
    loaded('loading')
    try {
      const rows=await ticketRequest()
      if(key===generation.current){record(rows);loaded('ready')}
    } catch {
      if(key===generation.current) loaded('error')
    }
  }
  useEffect(()=>{reloadTickets()},[])
  function showTickets(){
    report('')
    modal.current.showModal()
    reloadTickets()
  }
  async function submit(e){
    e.preventDefault()
    if(saving || issue.trim().length<5) return
    lock(true);report('')
    try {
      const row=await ticketRequest({category,issue:issue.trim()})
      generation.current++
      record(old=>[row,...old.filter(t=>t.ticket_id!==row.ticket_id)])
      describe('')
      report('Saved ticket #'+row.ticket_id)
      reloadTickets()
    } catch(error){
      report(error.message+' Check the list before retrying.')
      reloadTickets()
    } finally {lock(false)}
  }

  function switchChat(next){
    voice.current?.abort()
    window.speechSynthesis?.cancel()
    select(next); edit(''); notice('')
    if(innerWidth<800) sidebar(false)
    box.current.focus()
  }
  const busy = chat?.turns.at(-1)?.pending
  const counter = useRef(0)

  async function send(e) {
    e.preventDefault()
    const question = draft.trim()
    if (!question || voice.current || busy) return

    const command=question.match(/^(?:please\s+)?(?:create|raise|open)\s+(?:(?:a|an)\s+)?(?:(HR|IT)\s+)?(?:support\s+)?ticket\b[\s,:.\-]*(.*)$/i)
    if(command){
      if(saving) return
      const details=command[2].replace(/^for\s+/i,'')
      if(details.length>240){notice('Shorten the issue to 240 characters.');return}
      choose(command[1]?.toUpperCase() || 'IT')
      describe(details);edit('');notice('');showTickets()
      return
    }
    const chatId = id ?? ++counter.current
    const turn = {question, pending:true}
    const next = {
      id:chatId, title:chat?.title ?? question,
      turns:[...(chat?.turns ?? []), turn]
    }
    save(previous => [next, ...previous.filter(c => c.id !== chatId)])
    select(chatId)
    edit('')
    notice('')

    let result
    try {
      result = await askHelpdesk(question)
    } catch (error) {
      result = {error:error.message}
    }
    // Keep delayed replies in the originating conversation, even after switching.
    save(previous => previous.map(c => c.id !== chatId ? c : {
      ...c, turns:c.turns.map(t => t === turn ? {question, ...result} : t)
    }))
  }
  function dictate(){
    if(voice.current){voice.current.stop();return}
    const Speech=window.SpeechRecognition || window.webkitSpeechRecognition
    if(!Speech) return notice('Voice input is unavailable here. Try Chrome or Edge, or type instead.')
    try{
      const rec=new Speech()
      rec.lang='en-IN'
      rec.onresult=e=>edit(e.results[0][0].transcript)
      rec.onerror=e=>notice(e.error==='aborted'?'':'Voice error: '+e.error+'')
      rec.onend=()=>{voice.current=null;notice(s=>s==='Listening…'?'':s)}
      rec.start();voice.current=rec;notice('Listening…')
    }catch{notice('Microphone unavailable. Please type instead.')}
  }
  function read(answer){
    if(!window.speechSynthesis) return notice('Speech output is unavailable here.')
    window.speechSynthesis.cancel()
    window.speechSynthesis.speak(new SpeechSynthesisUtterance(answer))
  }
  return <div className={'desk '+(dark?'night':'')}>
    {open && <>
      <button className="shade" aria-label="Close sidebar" onClick={()=>sidebar(false)}/>
      <aside>
        <div className="flex items-center gap-2 text-xl font-bold"><span className="logo"><Bot/></span>AssistIQ
          <button aria-label="Collapse sidebar" className="ml-auto" onClick={()=>sidebar(false)}><PanelLeft/></button>
        </div>
        <button className="primary mt-6" onClick={()=>switchChat(null)}><Plus/> New chat</button>
        <button onClick={showTickets}><Ticket/> My tickets <span className="ml-auto">{loadState==='ready'?tickets.length:'…'}</span></button>
        <small className="mt-5">RECENT CHATS</small>
        <div className="flex-1 overflow-auto">
          {!chats.length && <p className="text-sm mt-3">Your chats will appear here.</p>}
          {chats.map(c=><div className="flex" key={c.id}>
            <button className={'min-w-0 flex-1 '+(id===c.id?'active':'')} onClick={()=>switchChat(c.id)}><MessageSquare/><span className="truncate">{c.title}</span></button>
            <button aria-label="Delete chat" onClick={()=>{save(chats.filter(x=>x!==c));if(id===c.id)switchChat(null)}}><Trash2/></button>
          </div>)}
        </div>
        <div className="flex items-center gap-3"><b className="logo">PR</b><div>Prakashraj R<p className="text-xs">Demo employee · E102</p></div></div>
      </aside>
    </>}
    <main className="flex flex-col min-w-0 flex-1">
      <header className="flex items-center gap-3 px-4 py-3">
        {!open && <button aria-label="Open sidebar" onClick={()=>sidebar(true)}><PanelLeft/></button>}
        <strong>HR & IT Helpdesk</strong><small className="ml-auto">PREVIEW</small>
        <button aria-label="Switch theme" onClick={()=>theme(!dark)}>{dark?<Sun/>:<Moon/>}</button>
      </header>
      <section className="flex flex-1 min-h-0 overflow-auto">
        <div className="wrap my-auto py-6">
          {!chat ? <>
            <span className="logo big"><Bot size={32}/></span>
            <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight mt-5">Hi, <span>Prakashraj</span></h1>
            <p className="mt-2 mb-6">Ask a general HR or IT question. Try “What is my leave balance?” or open My tickets.</p>
            <div className="grid sm:grid-cols-2 gap-3">
              {samples.map(([Icon,title,q])=><button key={title} className="card" onClick={()=>{edit(q);box.current.focus()}}>
                <div className="flex items-center gap-2"><Icon/>{title}<ArrowUpRight className="ml-auto"/></div><p>{q}</p>
              </button>)}
            </div>
          </> : chat.turns.map(({question,answer,source,pending,error},i)=><article key={i} className="mb-6 break-words">
            <div className="bubble">{question}</div>
            <div className="flex gap-3 mt-5"><span className="logo"><Bot/></span>
              <div className="flex-1 min-w-0"><strong>AssistIQ</strong>{pending ? <p role="status">Getting an answer…</p> : error ?
                  <div role="alert"><p>{error}</p><button onClick={()=>{edit(question);box.current.focus()}}>Edit and retry</button></div>
                  : <div className="mt-2 [&_ol]:list-decimal [&_ul]:list-disc [&_ol]:pl-5 [&_ul]:pl-5 [&_p]:mb-2 whitespace-pre-line">
                      <Markdown skipHtml disallowedElements={['img','a']} unwrapDisallowed>{answer}</Markdown>
                    </div>}
                <div className="flex items-center gap-2 mt-2">{source&&<p className="text-sm">{source}</p>}
                  {answer && <button aria-label="Read answer aloud" onClick={()=>read(answer.replace(/[*#`]/g,''))}><Volume2/></button>}</div>
              </div>
            </div>
          </article>)}
          <div ref={end}/>
        </div>
      </section>
      <footer className="wrap pb-3 pt-2">
        <p role="status" className="text-sm">{status}</p>
        <form onSubmit={send} className="composer flex items-center gap-1">
          <input ref={box} className="flex-1 min-w-0" value={draft} onChange={e=>edit(e.target.value)} aria-label="Question" placeholder="Ask about HR or IT…" maxLength={500}/>
          <button type="button" aria-label="Toggle dictation" onClick={dictate}><Mic/></button>
          <button className="primary" disabled={busy||!draft.trim()||status==='Listening…'} aria-label="Send"><ArrowUp/></button>
        </form>
        <p className="text-xs text-center mt-2">Use fictional data only. Chats clear on refresh. Tickets stay in the demo database.</p>
      </footer>
    </main>
    <dialog ref={modal}>
      <div className="flex items-center justify-between"><strong>My tickets</strong><button aria-label="Close" onClick={()=>modal.current.close()}><X/></button></div>
      <p className="text-sm my-3">E102 · Local demo. No request goes to staff. Leave out passwords and personal details.</p>
      <form onSubmit={submit}>
        <div className="flex gap-2 mb-3">{['IT','HR'].map(c=>
          <button key={c} type="button" disabled={saving} aria-pressed={category===c} className={category===c?'primary':'active'} onClick={()=>choose(c)}>{c} support</button>)}</div>
        <textarea aria-label="Issue" className="composer w-full" rows={3} placeholder="Describe your issue" value={issue} maxLength={240} disabled={saving} onChange={e=>describe(e.target.value)}/>
        <div className="flex justify-between items-center">
          <button className="primary my-3" disabled={saving||issue.trim().length<5}>{saving?'Saving…':'Create ticket'}</button>
          <p className="text-xs">{issue.length}/240</p>
        </div>
        <p role="status">{feedback}</p>
      </form>
      <div className="flex items-center justify-between mt-3"><strong>Ticket history</strong><button disabled={saving} onClick={reloadTickets}>Refresh</button></div>
      {loadState==='error'&&<p role="alert">Could not refresh tickets. Check the backend and database.</p>}
      {loadState==='loading'&&<p>Loading…</p>}
      {loadState==='ready'&&!tickets.length&&<p>No tickets yet.</p>}
      {tickets.map(t=><div key={t.ticket_id} className="py-3 break-words">
        <small>#{t.ticket_id} · {t.category} · {t.status}</small>
        <div>{t.issue}</div><p className="text-xs">{new Date(t.created_at).toLocaleString()}</p>
      </div>)}
    </dialog>
  </div>
}
