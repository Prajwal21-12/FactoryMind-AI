import {Canvas} from "@react-three/fiber";
import {OrbitControls,ContactShadows,Environment,Grid} from "@react-three/drei";
import {Suspense} from "react";
import {MachineMesh} from "./Machine";
import type {Machine} from "../types";
export function FactoryScene({machines,onSelect,lowQuality=false}:{machines:Machine[];onSelect:(m:Machine)=>void;lowQuality?:boolean}){
 return <div className="h-full min-h-[430px] w-full overflow-hidden rounded-xl bg-[#080e12]">
  <Canvas shadows={!lowQuality} camera={{position:[16,17,23],fov:43}} dpr={lowQuality?1:[1,1.5]}>
   <color attach="background" args={["#080e12"]}/><fog attach="fog" args={["#080e12",28,65]}/>
   <ambientLight intensity={.8}/><directionalLight position={[8,18,10]} intensity={2.1} castShadow={!lowQuality}/>
   <Suspense fallback={null}><Environment preset="city"/></Suspense>
   <Grid args={[50,50]} cellSize={1} cellThickness={.45} sectionSize={5} sectionThickness={1} fadeDistance={45} infiniteGrid position={[0,-.03,5]}/>
   {machines.map(m=><MachineMesh key={m.machine_id} machine={m} onSelect={()=>onSelect(m)}/>)}
   <ContactShadows position={[0,-.02,5]} opacity={.35} scale={40} blur={2.5}/>
   <OrbitControls makeDefault maxPolarAngle={Math.PI/2.05} minDistance={9} maxDistance={45}/>
  </Canvas>
 </div>
}
