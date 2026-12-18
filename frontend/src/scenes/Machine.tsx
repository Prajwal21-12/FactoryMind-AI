import {useMemo} from "react";
import {Text} from "@react-three/drei";
import type {Machine as MachineType} from "../types";
export function MachineMesh({machine,onSelect}:{machine:MachineType;onSelect:()=>void}){
 const color=machine.status==="critical"?"#ef4444":machine.status==="degraded"?"#f59e0b":"#76b900";
 const dimensions=useMemo<[number,number,number]>(()=>machine.kind==="robot"?[1.0,1.8,1.0]:machine.kind==="conveyor"?[2.2,.45,1.0]:[1.6,1.1,1.4],[machine.kind]);
 return <group position={[machine.x,0,machine.z]} onClick={(e)=>{e.stopPropagation();onSelect()}}>
  <mesh position={[0,dimensions[1]/2,0]} castShadow receiveShadow><boxGeometry args={dimensions}/><meshStandardMaterial color="#27343c" metalness={.72} roughness={.35}/></mesh>
  <mesh position={[0,dimensions[1]+.08,0]}><boxGeometry args={[dimensions[0]*.75,.08,dimensions[2]*.75]}/><meshStandardMaterial color={color} emissive={color} emissiveIntensity={machine.status==="running"?.25:1.2}/></mesh>
  <mesh position={[0,dimensions[1]+.38,0]}><sphereGeometry args={[machine.status==="critical"?.2:.12,16,16]}/><meshBasicMaterial color={color}/></mesh>
  <Text position={[0,dimensions[1]+.72,0]} fontSize={.24} color="#e8f1f5" anchorX="center">{machine.machine_id}</Text>
  {machine.status!=="running"&&<mesh position={[0,.08,0]} rotation={[-Math.PI/2,0,0]}><ringGeometry args={[1.05,1.16,48]}/><meshBasicMaterial color={color} transparent opacity={.8}/></mesh>}
 </group>
}
