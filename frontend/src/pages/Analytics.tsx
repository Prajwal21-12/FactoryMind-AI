import {useEffect,useState} from "react";
import {Bar,BarChart,CartesianGrid,ResponsiveContainer,Tooltip,XAxis,YAxis} from "recharts";
import {api} from "../services/api";
import {Panel,Stat} from "../components/Panel";
export function Analytics(){
 const [data,setData]=useState({oee_estimate:0,average_health:0,critical_machines:0,degraded_machines:0,machine_count:0,tick:0});
 useEffect(()=>{const load=()=>api<typeof data>("/analytics").then(setData).catch(()=>{});load();const id=setInterval(load,3000);return()=>clearInterval(id)},[]);
 const chart=[{name:"Healthy",count:Math.max(0,data.machine_count-data.critical_machines-data.degraded_machines)},{name:"Degraded",count:data.degraded_machines},{name:"Critical",count:data.critical_machines}];
 return <div className="space-y-4"><div className="grid grid-cols-2 gap-3 xl:grid-cols-4"><Stat label="OEE proxy" value={data.oee_estimate} unit="%"/><Stat label="Average health" value={data.average_health} unit="%"/><Stat label="Critical assets" value={data.critical_machines} tone="text-red-400"/><Stat label="Simulation ticks" value={data.tick}/></div><Panel title="MACHINE CONDITION DISTRIBUTION"><div className="h-72"><ResponsiveContainer width="100%" height="100%"><BarChart data={chart}><CartesianGrid strokeDasharray="3 3" stroke="#25333d"/><XAxis dataKey="name" stroke="#91a0aa"/><YAxis stroke="#91a0aa"/><Tooltip contentStyle={{background:"#10171d",border:"1px solid #25333d"}}/><Bar dataKey="count" fill="#76b900" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer></div><p className="text-xs text-industrial-muted">OEE proxy is the mean simulated machine health score, not a standards-compliant OEE calculation. MTBF, MTTR and downtime avoided require validated historical operating data.</p></Panel></div>
}
