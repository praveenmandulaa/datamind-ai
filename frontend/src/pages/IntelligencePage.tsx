import axios from 'axios';
import { useEffect, useState } from 'react';
import api from '../services/api';
import { datasetService } from '../services/datasetService';
import type { Dataset, Workspace } from '../types/dataset';
import IntelligenceResults, { Metrics, ReportText } from '../components/IntelligenceResults';

function errorMessage(e: unknown): string {
  if (axios.isAxiosError(e)) {
    const detail = e.response?.data?.detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) return detail.map(d=>`${d.loc?.join('.') ?? 'Input'}: ${d.msg}`).join('; ');
  }
  return e instanceof Error ? e.message : String(e);
}
type Result = Record<string, unknown>;
export default function IntelligencePage({ mode }: { mode: string }) {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [workspace, setWorkspace] = useState('');
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [id, setId] = useState('');
  const [target, setTarget] = useState('');
  const [features, setFeatures] = useState<string[]>([]);
  const [date, setDate] = useState('');
  const [horizon,setHorizon] = useState(14);
  const [task, setTask] = useState('REGRESSION');
  const [algorithm, setAlgorithm] = useState('forest');
  const [strategy, setStrategy] = useState('median');
  const [conversation, setConversation] = useState<{question:string;answer:string}[]>([]);
  const [question, setQuestion] = useState('');
  const [share, setShare] = useState(false);
  const [result, setResult] = useState<Result | null>(null);
  const [models, setModels] = useState<Result[]>([]);
  const [modelId, setModelId] = useState('');
  const [input, setInput] = useState('{}');
  const [files, setFiles] = useState<File[]>([]);
  const [statuses, setStatuses] = useState<Record<string,string>>({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const columns = datasets.find(d=>d.id===id)?.version?.profile.columns ?? [];
  const control='premium-control';
  const action='primary-action';
  async function run(fn:()=>Promise<void>) { setBusy(true); setError(''); try { await fn(); } catch(e) { setError(errorMessage(e)); } finally { setBusy(false); } }
  async function choose(w:string) { sessionStorage.setItem('datamind.workspace',w); setWorkspace(w); setId(''); setResult(null); setConversation([]); setModels([]); setModelId(''); setDatasets(w ? await datasetService.list(w):[]); }
  useEffect(()=>{ let active=true; datasetService.workspaces().then(async ws=>{if(!active)return;setWorkspaces(ws);const w=ws.find(x=>x.id===sessionStorage.getItem('datamind.workspace'))?.id ?? ws[0]?.id ?? '';if(w){const ds=await datasetService.list(w);if(active){setWorkspace(w);setDatasets(ds);}}}).catch(e=>{if(active)setError(errorMessage(e));});return()=>{active=false;};},[]);
  async function upload() { const next={...statuses}; for(const f of files) { if(next[f.name]==='Complete') continue; next[f.name]='Uploading'; setStatuses({...next}); try { if(!/\.(csv|xlsx)$/i.test(f.name)||f.size>20*1024*1024) throw Error('Invalid file'); await datasetService.upload(workspace,f.name,f,'Batch upload'); next[f.name]='Complete'; } catch(e) { next[f.name]=axios.isAxiosError(e)&&e.response?.status===409?'Conflict: name already exists; rename file or use existing dataset':'Failed: '+errorMessage(e); } setStatuses({...next}); } setDatasets(await datasetService.list(workspace)); }
  async function execute() { let response; const base=`/intelligence/${id}`; if(mode==='Cleaning') { response=await api.post(`${base}/clean`,{strategy,duplicates:true},{responseType:'blob'}); const url=URL.createObjectURL(response.data); const a=document.createElement('a'); a.href=url; a.download='cleaned.csv'; a.click(); URL.revokeObjectURL(url); return; } if(mode==='Data Analytics') response=await api.get(`${base}/analysis`); else if(mode==='Model Training') response=await api.post(`${base}/train`,{target,features:features.filter(c=>c!==target),task,algorithm},{timeout:180000}); else if(mode==='Forecasting') response=await api.post(`${base}/forecast`,{date,target,horizon}); else if(mode==='AI Assistant') response=await api.post(`${base}/ask`,{question,share_summary:share},{timeout:60000}); else if(mode==='Model Registry') { const {data}=await api.get(`/intelligence/registry/${workspace}`); setModels(data); return; } if(response) { setResult(response.data); if(mode==='AI Assistant') setConversation(old=>[...old,{question,answer:String(response.data.answer)}]); } }
  return <div className="space-y-5"><section className="premium-hero"><p className="text-sm">DATAMIND AI / INTELLIGENCE</p><h1 className="mt-2 text-3xl font-bold">{mode}</h1><p className="mt-2">Explore data and build reproducible business insights.</p></section><section className="premium-panel space-y-4"><button disabled={busy} className={action} onClick={()=>void run(async()=>setWorkspaces(await datasetService.workspaces()))}>Load workspaces</button><div className="flex flex-wrap gap-3"><select disabled={busy} className={control} value={workspace} onChange={e=>void run(()=>choose(e.target.value))}><option value="">Choose workspace</option>{workspaces.map(w=><option key={w.id} value={w.id}>{w.name}</option>)}</select>{!['Batch Upload','Model Registry'].includes(mode)&&<select disabled={busy} className={control} value={id} onChange={e=>{setId(e.target.value);setTarget('');setFeatures([]);setDate('');setResult(null);setConversation([]);}}><option value="">Choose dataset</option>{datasets.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select>}</div>
  {mode==='Batch Upload'?<><input type="file" multiple accept=".csv,.xlsx" disabled={busy} onChange={e=>{setFiles(Array.from(e.target.files??[]).slice(0,10));setStatuses({});}}/><div>{files.map(f=><p key={f.name}>{f.name} — {statuses[f.name]??'Pending'}</p>)}</div><button className={action} disabled={busy||!workspace||!files.length} onClick={()=>void run(upload)}>Upload / retry files</button></>:<>
  {mode==='Cleaning'&&<select className={control} value={strategy} onChange={e=>setStrategy(e.target.value)}><option value="median">Median / mode imputation</option><option value="mode">Mode imputation</option><option value="drop">Drop incomplete rows</option></select>}
  {['Model Training','Forecasting'].includes(mode)&&<div className="flex flex-wrap gap-3"><select className={control} value={target} onChange={e=>setTarget(e.target.value)}><option value="">Target column</option>{columns.filter(c=>mode!=='Forecasting'||['integer','numeric'].includes(c.data_type)).map(c=><option key={c.name}>{c.name}</option>)}</select>{mode==='Forecasting'?<><select className={control} value={date} onChange={e=>setDate(e.target.value)}><option value="">Date column</option>{columns.filter(c=>c.data_type==='datetime').map(c=><option key={c.name}>{c.name}</option>)}</select><label>Days <input className={control} type='number' min={1} max={90} value={horizon} onChange={e=>setHorizon(Number(e.target.value))}/></label></>:<><select className={control} value={task} onChange={e=>setTask(e.target.value)}><option>REGRESSION</option><option>CLASSIFICATION</option></select><select className={control} value={algorithm} onChange={e=>setAlgorithm(e.target.value)}><option value="forest">Random forest</option><option value="linear">Linear / logistic</option><option value="xgboost">XGBoost</option></select><div className="w-full">Features (exclude identifiers and leakage): {columns.filter(c=>c.name!==target).map(c=><label className="mr-4 inline-block" key={c.name}><input type="checkbox" checked={features.includes(c.name)} onChange={e=>setFeatures(old=>e.target.checked?[...old,c.name]:old.filter(x=>x!==c.name))}/> {c.name}</label>)}</div></>}</div>}
  {mode==='AI Assistant'&&<><div className="flex flex-wrap gap-2">{['Assess dataset quality','Summarize business insights','Explain limitations and next steps'].map(q=><button key={q} className="secondary-action" disabled={busy} onClick={()=>setQuestion(q)}>{q}</button>)}</div><textarea rows={4} className={control+' w-full'} value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask about aggregate statistics"/><label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={share} onChange={e=>setShare(e.target.checked)}/> Allow aggregate statistics to be sent to configured LLM</label></>}
  <button className={action} disabled={busy||!(mode==='Model Registry'?workspace:id)||(mode==='Forecasting'&&(!date||!target||horizon<1||horizon>90))||(mode==='Model Training'&&(!target||!features.some(c=>c!==target)))||(mode==='AI Assistant'&&!question.trim())} onClick={()=>void run(execute)}>{busy?'Processing…':mode==='Cleaning'?'Download cleaned CSV':mode==='Model Registry'?'Load models':'Run '+mode}</button></>}
  {busy&&<p role="status" className="text-sm text-emerald-700">Processing your request…</p>}{error&&<p role="alert" className="text-red-700">{error}</p>}</section>
  {models.length>0&&<section className="premium-panel space-y-3"><h2 className="font-bold">Registered models · compare metrics for equivalent tasks and datasets</h2>{models.map(m=><button key={String(m.id)} className={control+' block w-full text-left'} onClick={()=>{setModelId(String(m.id)); const s=m.schema as {features:string[]};setInput(JSON.stringify(Object.fromEntries(s.features.map(c=>[c,''])),null,2));}}><strong>{String(m.name)}</strong><p>{String(m.task)}</p><Metrics values={(m.metrics ?? {}) as Result}/></button>)}{modelId&&<><textarea className={control+' w-full'} rows={8} value={input} onChange={e=>setInput(e.target.value)}/><button className={action} disabled={busy} onClick={()=>void run(async()=>setResult((await api.post(`/intelligence/predict/${modelId}`,JSON.parse(input))).data))}>Predict</button></>}</section>}
  {mode==='AI Assistant'&&conversation.length>0&&<section className="premium-panel space-y-4"><h2 className="font-bold">Session conversation</h2>{conversation.slice(0,-1).map((turn,i)=><div key={i} className="space-y-2"><div className="chat-question">{turn.question}</div><ReportText text={turn.answer}/></div>)}<div className="chat-question">{conversation[conversation.length-1].question}</div><p className="text-xs text-slate-500">Questions are answered independently from dataset aggregates; prior turns are not sent to the provider.</p></section>}
  {result&&<IntelligenceResults result={result}/>}</div>;
}
