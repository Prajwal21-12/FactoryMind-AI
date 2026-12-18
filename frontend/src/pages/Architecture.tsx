import {Panel} from "../components/Panel";
const tech=[["NVIDIA NIM","Optional remote model serving via OpenAI-compatible API","Implemented adapter"],["NeMo","Future agent lifecycle, orchestration and evaluation integration","Planned"],["Nemotron","Configurable reasoning model via NIM","Optional / configurable"],["NVIDIA Embeddings","Remote embedding provider extension; current retrieval uses local lexical scoring","Planned"],["Omniverse","OpenUSD stage can be opened in USD Composer / Kit","Integration approach"],["OpenUSD","USDA stage authoring with pxr when installed","Implemented"],["Isaac Sim","Future physics-based robot and sensor simulation","Planned"]];
export function Architecture(){return <div className="space-y-4"><Panel title="SYSTEM ARCHITECTURE"><pre className="overflow-auto rounded-lg bg-[#070b0e] p-4 text-xs leading-6 text-green-300">{`Factory Simulator → Telemetry → Monitoring Agent
                                  ↓ AnomalyDetected
                           Predictive Agent + RAG
                                  ↓ PredictionReport
                            Decision Agent + Rules
                                  ↓ DecisionReport
                        Execution / Orchestration
                                  ↓
                    Human Approval (critical actions)
                                  ↓
                   Mock CMMS / MES / Robot Controller
                                  ↓
                    SQLite Memory + OpenUSD Export
                                  ↓
                   React Dashboard + 3D Digital Twin`}</pre></Panel><Panel title="NVIDIA TECHNOLOGY MAPPING"><div className="overflow-auto"><table className="w-full text-left text-xs"><thead className="text-industrial-muted"><tr><th className="p-2">Technology</th><th className="p-2">Role</th><th className="p-2">Status</th></tr></thead><tbody>{tech.map(t=><tr key={t[0]} className="border-t border-industrial-border"><td className="p-2 font-semibold">{t[0]}</td><td className="p-2 text-industrial-muted">{t[1]}</td><td className="p-2 text-industrial-green">{t[2]}</td></tr>)}</tbody></table></div></Panel></div>}
