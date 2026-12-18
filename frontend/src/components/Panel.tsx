import type {ReactNode} from "react";
export function Panel({title,children,action}:{title:string;children:ReactNode;action?:ReactNode}){
 return <section className="rounded-xl border border-industrial-border bg-industrial-surface p-4 shadow-xl shadow-black/10"><div className="mb-4 flex items-center justify-between"><h3 className="text-sm font-semibold tracking-wide">{title}</h3>{action}</div>{children}</section>
}
export function Stat({label,value,unit="",tone="text-white"}:{label:string;value:string|number;unit?:string;tone?:string}){
 return <div className="rounded-lg border border-industrial-border bg-industrial-elevated p-3"><p className="text-[10px] uppercase tracking-widest text-industrial-muted">{label}</p><p className={`mt-2 text-2xl font-bold ${tone}`}>{value}<span className="ml-1 text-xs font-normal text-industrial-muted">{unit}</span></p></div>
}
