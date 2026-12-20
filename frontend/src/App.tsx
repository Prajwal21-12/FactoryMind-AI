import {useEffect,useState} from "react";
import {Activity,Factory,GitBranch,Workflow,BookOpen,BarChart3,Network,Settings as SettingsIcon,Play,RotateCcw,Download,ShieldCheck} from "lucide-react";
import {motion} from "framer-motion";
import {useFactoryStore} from "./store/factoryStore";
import {connectLive} from "./services/websocket";
import {api,post} from "./services/api";
import type {Snapshot} from "./types";
import {DigitalTwin} from "./pages/DigitalTwin";
import {Orchestration} from "./pages/Orchestration";
import {Workflow as WorkflowPage} from "./pages/Workflow";
import {Knowledge} from "./pages/Knowledge";
import {Analytics} from "./pages/Analytics";
import {Architecture} from "./pages/Architecture";
import {Settings} from "./pages/Settings";
import {Panel} from "./components/Panel";

const nav=[["Digital Twin",Factory],["Agent Orchestration",Network],["Incident Workflow",Workflow],["Knowledge & Memory",BookOpen],["Analytics",BarChart3],["Architecture & NVIDIA",GitBranch],["Settings",SettingsIcon]] as const;
export default function App(){
 const {snapshot,messages,approvals,connected,page,setPage,setSnapshot}=useFactoryStore();
 const [busy,setBusy]=useState(false);const [notice,setNotice]=useState("");
 useEffect(()=>{connectLive();api<Snapshot>("/factory/state").then(setSnapshot).catch(e=>setNotice(String(e)));},[setSnapshot]);
 useEffect(()=>{const timer=setInterval(()=>api<Snapshot>("/factory/state").then(setSnapshot).catch(()=>{}),2000);return()=>clearInterval(timer);},[setSnapshot]);
 async function act(fn:()=>Promise<unknown>,message:string){try{setBusy(true);await fn();setNotice(message);const s=await api<Snapshot>("/factory/state");setSnapshot(s);}catch(e){setNotice(String(e));}finally{setBusy(false);}}
 async function inject(id:string,fault:string){await act(()=>post("/faults/inject",{machine_id:id,fault_type:fault}),`${fault} injected on ${id}`);}
 async function demo(){await act(()=>post("/demo/start"),"Demo incident started: CNC-01 bearing wear.");}
 async function approval(id:string,approved:boolean){await act(()=>post(`/approvals/${id}/${approved?"approve":"reject"}`,{note:"Operator decision from FactoryMind dashboard"}),approved?"Action approved and executed.":"Action rejected and stored in agent memory.");}
 async function exportUsd() {
  try {
    const base = import.meta.env.VITE_API_URL || "";
    const response = await fetch(`${base}/api/digital-twin/export`);

    if (!response.ok) {
      throw new Error(`USD export failed: ${response.status}`);
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "factorymind.usda";
    link.click();

    URL.revokeObjectURL(url);
    setNotice("USD stage exported.");
  } catch (error) {
    setNotice(String(error));
  }
}
 const machines=snapshot?.machines||[];
 let content;
 switch(page){
  case "Digital Twin":content=<DigitalTwin machines={machines} onFault={inject}/>;break;
  case "Agent Orchestration":content=<Orchestration agents={snapshot?.agents||[]} messages={[...messages,...(snapshot?.messages||[]).filter(m=>!messages.some(x=>x.message_id===m.message_id))]}/>;break;
  case "Incident Workflow":content=<WorkflowPage messages={messages}/>;break;
  case "Knowledge & Memory":content=<Knowledge/>;break;
  case "Analytics":content=<Analytics/>;break;
  case "Architecture & NVIDIA":content=<Architecture/>;break;
  default:content=<Settings/>;
 }
 return <div className="min-h-screen bg-industrial-background text-slate-100">
  <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-industrial-border bg-[#0b1116]/95 px-4 backdrop-blur md:px-6">
   <div className="flex items-center gap-3"><div className="rounded-lg bg-industrial-green p-2"><Factory className="h-5 w-5 text-black"/></div><div><div className="font-bold tracking-wide">FactoryMind <span className="text-industrial-green">AI</span></div><div className="text-[9px] tracking-[.2em] text-industrial-muted">INDUSTRIAL INTELLIGENCE PLATFORM</div></div></div>
   <div className="flex items-center gap-3"><span className={`hidden items-center gap-2 text-xs sm:flex ${connected?"text-green-400":"text-amber-400"}`}><span className="h-2 w-2 rounded-full bg-current"/>{connected?"LIVE STREAM":"CONNECTING"}</span><span className="rounded-md border border-industrial-border px-2 py-1 text-[10px] text-industrial-muted">{snapshot?.llm_mode?.toUpperCase()||"OFFLINE"} MODE</span><button aria-label="Run guided demo" onClick={demo} disabled={busy} className="flex items-center gap-2 rounded-md bg-industrial-green px-3 py-2 text-xs font-bold text-black disabled:opacity-50"><Play size={13}/> Demo Mode</button></div>
  </header>
  <div className="flex min-h-[calc(100vh-64px)]">
   <aside className="hidden w-60 shrink-0 border-r border-industrial-border bg-[#0b1116] p-3 lg:block"><p className="mb-3 px-3 pt-3 text-[9px] font-bold tracking-[.22em] text-industrial-muted">CONTROL CENTER</p>{nav.map(([label,Icon])=><button key={label} onClick={()=>setPage(label)} className={`mb-1 flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-xs transition ${page===label?"bg-industrial-green/10 text-industrial-green":"text-slate-400 hover:bg-industrial-elevated hover:text-white"}`}><Icon size={16}/>{label}</button>)}<div className="mt-8 rounded-lg border border-industrial-border p-3"><div className="flex items-center gap-2 text-xs text-industrial-green"><ShieldCheck size={15}/> HUMAN OVERSIGHT</div><p className="mt-2 text-[10px] leading-5 text-industrial-muted">Critical maintenance actions require operator approval before mock execution.</p></div></aside>
   <main className="min-w-0 flex-1 p-4 md:p-6">
    <motion.div key={page} initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} transition={{duration:.2}}>
     <div className="mb-5 flex flex-wrap items-end justify-between gap-3"><div><p className="mb-1 text-[10px] font-bold tracking-[.25em] text-industrial-green">SMART FACTORY CONTROL CENTER</p><h1 className="text-2xl font-bold">{page}</h1><p className="mt-1 text-xs text-industrial-muted">Multi-agent operational intelligence · Simulation tick {snapshot?.tick||0}</p></div><div className="flex flex-wrap gap-2"><button onClick={()=>act(()=>post("/factory/reset"),"Factory simulation reset.")} disabled={busy} className="flex items-center gap-2 rounded-md border border-industrial-border px-3 py-2 text-xs"><RotateCcw size={13}/> Reset</button><button onClick={exportUsd} className="flex items-center gap-2 rounded-md border border-industrial-border px-3 py-2 text-xs"><Download size={13}/> Export USD</button><button onClick={()=>act(()=>post("/faults/random"),"Random chaos event injected.")} disabled={busy} className="flex items-center gap-2 rounded-md border border-industrial-border px-3 py-2 text-xs"><Activity size={13}/> Random chaos</button></div></div>
     {notice&&<button onClick={()=>setNotice("")} className="mb-4 w-full rounded-lg border border-industrial-green/30 bg-industrial-green/10 p-2 text-left text-xs text-industrial-green">{notice} · dismiss</button>}
     {content}
     <div className="mt-6 grid gap-4 xl:grid-cols-[1fr_340px]"><Panel title="OPERATOR APPROVAL QUEUE" action={<span className="text-[10px] text-amber-400">{approvals.length} PENDING</span>}>{approvals.length?approvals.map(a=><div key={a.approval_id} className="mb-3 rounded-lg border border-amber-500/30 bg-amber-500/5 p-3"><div className="flex justify-between text-xs"><b>{a.machine_name} · {a.machine_id}</b><span className="text-amber-400">{a.severity}</span></div><p className="my-2 text-xs">{a.action.title}</p><p className="text-[10px] text-industrial-muted">Failure probability {(a.failure_probability*100).toFixed(0)}% · RUL {a.rul_hours}h · ${a.action.estimated_cost_usd}</p><div className="mt-3 flex gap-2"><button onClick={()=>approval(a.approval_id,true)} className="rounded bg-industrial-green px-3 py-1.5 text-xs font-bold text-black">Approve</button><button onClick={()=>approval(a.approval_id,false)} className="rounded border border-industrial-border px-3 py-1.5 text-xs">Reject</button></div></div>):<p className="text-xs text-industrial-muted">No pending approvals. Critical actions appear here for human review.</p>}</Panel><Panel title="SYSTEM AGENT STATUS"><div className="space-y-3">{(snapshot?.agents||[]).map(a=><div key={a.name} className="flex items-center justify-between text-xs"><span className="capitalize">{a.name} Agent</span><span className="text-industrial-green">{a.status}</span></div>)}<p className="border-t border-industrial-border pt-3 text-[10px] text-industrial-muted">Factory systems and external controllers are simulated. No physical machine is controlled.</p></div></Panel></div>
    </motion.div>
   </main>
  </div>
  <nav className="fixed bottom-0 z-30 flex w-full gap-1 overflow-x-auto border-t border-industrial-border bg-[#0b1116] p-2 lg:hidden">{nav.map(([label,Icon])=><button key={label} onClick={()=>setPage(label)} aria-label={label} className={`flex min-w-[62px] flex-1 flex-col items-center gap-1 rounded p-2 text-[9px] ${page===label?"text-industrial-green":"text-industrial-muted"}`}><Icon size={16}/>{label.split(" ")[0]}</button>)}</nav>
  </div>
}
