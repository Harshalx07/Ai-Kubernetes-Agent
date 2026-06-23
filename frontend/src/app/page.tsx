"use client";

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { insforge } from '@/lib/insforge';
import { LogOut, Activity, Search, AlertTriangle, CheckCircle, ChevronRight, Terminal } from 'lucide-react';
import axios from 'axios';

// A simple utility to generate a unique ID
function generateId() {
  return Math.random().toString(36).substring(2, 15);
}

export default function Dashboard() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  
  const [isInvestigating, setIsInvestigating] = useState(false);
  const [progress, setProgress] = useState<{step: string, status: string}[]>([]);
  const [diagnosis, setDiagnosis] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  
  const [clusters, setClusters] = useState<string[]>([]);
  const [selectedCluster, setSelectedCluster] = useState<string>('');

  useEffect(() => {
    // Check auth
    insforge.auth.getCurrentUser().then(({ data }) => {
      if (!data.user) {
        router.push('/login');
      } else {
        setUser(data.user);
        loadHistory();
        loadClusters();
      }
      setLoading(false);
    });
  }, [router]);

  const loadClusters = async () => {
    try {
      const res = await axios.get('http://localhost:8000/clusters');
      if (res.data.clusters && res.data.clusters.length > 0) {
        setClusters(res.data.clusters);
        setSelectedCluster(res.data.clusters[0]);
      }
    } catch (err) {
      console.error("Failed to load clusters", err);
    }
  };

  const loadHistory = async () => {
    const { data } = await insforge.database
      .from('investigations')
      .select('*')
      .order('created_at', { ascending: false });
    if (data) setHistory(data);
  };

  const handleLogout = async () => {
    await insforge.auth.signOut();
    router.push('/login');
  };

  const startInvestigation = async () => {
    setIsInvestigating(true);
    setProgress([]);
    setDiagnosis(null);
    
    const investigationId = generateId();
    const channelName = `investigation:${investigationId}`;

    // Subscribe to realtime progress
    insforge.realtime.on('progress', (payload: any) => {
      setProgress(prev => {
        // Replace if exists, otherwise append
        const exists = prev.find(p => p.step === payload.step);
        if (exists) {
          return prev.map(p => p.step === payload.step ? payload : p);
        }
        return [...prev, payload];
      });
    });

    await insforge.realtime.connect();
    await insforge.realtime.subscribe(channelName);

    try {
      // Trigger the backend API
      const res = await axios.post('http://localhost:8000/investigate', {
        investigation_id: investigationId,
        cluster_name: selectedCluster
      });

      const finalDiagnosis = res.data.diagnosis;
      
      const normalizedDiagnosis = {
        root_cause: finalDiagnosis.root_cause || "Unknown Error",
        explanation: finalDiagnosis.explanation || "No explanation provided.",
        fix: finalDiagnosis.fix || finalDiagnosis.suggested_fix || "No fix suggested.",
        kubectl_command: finalDiagnosis.kubectl_command || "",
        namespace: finalDiagnosis.namespace,
        confidence: finalDiagnosis.confidence || 0
      };
      
      setDiagnosis(normalizedDiagnosis);

      // Save to history via InsForge Database SDK
      if (user) {
        await insforge.database.from('investigations').insert({
          user_id: user.id,
          root_cause: normalizedDiagnosis.root_cause,
          explanation: normalizedDiagnosis.explanation,
          fix: normalizedDiagnosis.fix,
          kubectl_command: normalizedDiagnosis.kubectl_command,
          namespace: normalizedDiagnosis.namespace || 'unknown',
          confidence: normalizedDiagnosis.confidence || 0,
          status: 'completed'
        });
        loadHistory();
      }

    } catch (err: any) {
      console.error("Investigation failed:", err);
      setProgress(prev => [...prev, { step: "Error", status: "failed" }]);
    } finally {
      setIsInvestigating(false);
      insforge.realtime.unsubscribe(channelName);
    }
  };

  if (loading) return <div className="min-h-screen bg-zinc-950 text-zinc-100 flex items-center justify-center">Loading...</div>;
  if (!user) return null;

  return (
    <div className="min-h-screen bg-[#030712] text-zinc-100 font-sans selection:bg-cyan-500/30 relative overflow-x-hidden">
      
      {/* Animated Glowing Orbs Background */}
      <div className="fixed top-[-20%] left-[-10%] w-[60vw] h-[60vw] bg-cyan-600/10 rounded-full mix-blend-screen filter blur-[100px] animate-pulse pointer-events-none" style={{ animationDuration: '7s' }} />
      <div className="fixed bottom-[-20%] right-[-10%] w-[50vw] h-[50vw] bg-violet-600/10 rounded-full mix-blend-screen filter blur-[120px] animate-pulse pointer-events-none" style={{ animationDuration: '10s', animationDelay: '2s' }} />
      
      {/* Noise overlay for texture */}
      <div className="fixed inset-0 opacity-[0.03] pointer-events-none" style={{ backgroundImage: 'url("https://grainy-gradients.vercel.app/noise.svg")' }}></div>

      <div className="max-w-7xl mx-auto space-y-10 px-6 sm:px-10 pb-12 pt-8 relative z-10">
        
        {/* Futuristic Header */}
        <header className="flex items-center justify-between pb-6 border-b border-white/5">
          <div className="flex items-center space-x-5 group">
            <div className="relative">
              <div className="absolute inset-0 bg-cyan-400 blur-md opacity-40 group-hover:opacity-70 transition-opacity duration-500 rounded-full"></div>
              <div className="relative p-3 bg-zinc-950 border border-white/10 text-cyan-400 rounded-2xl">
                <Activity className="w-7 h-7" />
              </div>
            </div>
            <div>
              <h1 className="text-3xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white via-cyan-100 to-cyan-400 drop-shadow-sm">
                Antigravity K8s
              </h1>
              <p className="text-sm font-medium text-cyan-400/60 uppercase tracking-widest mt-0.5">Autonomous Investigator</p>
            </div>
          </div>
          <button 
            onClick={handleLogout}
            className="flex items-center space-x-2 text-sm font-medium text-zinc-400 hover:text-white bg-white/5 hover:bg-white/10 px-5 py-2.5 rounded-xl transition-all border border-white/5 hover:border-white/10 hover:shadow-[0_0_15px_rgba(255,255,255,0.05)]"
          >
            <LogOut className="w-4 h-4" />
            <span>Disconnect</span>
          </button>
        </header>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-10">
          
          {/* Main Action Area */}
          <div className="xl:col-span-8 space-y-8">
            
            {/* The Control Center Card */}
            <div className="relative p-10 rounded-3xl overflow-hidden group border border-white/10 shadow-2xl bg-zinc-950/40 backdrop-blur-xl">
              {/* Card gradient effect */}
              <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/5 via-violet-500/5 to-transparent opacity-50 group-hover:opacity-100 transition-opacity duration-1000" />
              
              <div className="relative z-10 flex flex-col items-center justify-center text-center space-y-8">
                
                <div className="relative">
                  <div className="absolute inset-0 bg-cyan-500 blur-xl opacity-20 animate-pulse"></div>
                  <div className="relative p-6 bg-zinc-900/80 border border-white/10 rounded-full shadow-2xl">
                    <Search className="w-12 h-12 text-cyan-400" />
                  </div>
                </div>

                <div>
                  <h2 className="text-3xl font-bold tracking-tight text-white mb-4">Initialize Diagnostics</h2>
                  <p className="text-zinc-400 max-w-lg mx-auto text-base leading-relaxed">
                    Deploy the AI agent into your cluster to instantly analyze metrics, logs, and events to discover the true root cause of any failure.
                  </p>
                </div>

                {clusters.length > 0 && (
                  <div className="w-full max-w-md pt-2">
                    <label className="block text-xs font-bold text-cyan-500 uppercase tracking-widest mb-3 text-left pl-1">Target Cluster Environment</label>
                    <div className="relative group/select">
                      <select
                        value={selectedCluster}
                        onChange={(e) => setSelectedCluster(e.target.value)}
                        disabled={isInvestigating}
                        className="w-full appearance-none px-6 py-4 bg-black/40 border border-white/10 rounded-2xl focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 focus:outline-none text-zinc-100 text-lg font-medium transition-all cursor-pointer disabled:opacity-50 hover:bg-black/60 shadow-inner"
                      >
                        {clusters.map((c) => (
                          <option key={c} value={c} className="bg-zinc-900">{c}</option>
                        ))}
                      </select>
                      <div className="absolute inset-y-0 right-0 flex items-center pr-5 pointer-events-none">
                        <ChevronRight className="w-5 h-5 text-zinc-500 rotate-90 group-hover/select:text-cyan-400 transition-colors" />
                      </div>
                    </div>
                  </div>
                )}

                <button
                  onClick={startInvestigation}
                  disabled={isInvestigating}
                  className="relative w-full max-w-md mt-4 group overflow-hidden rounded-2xl p-[1px] transition-all duration-300 hover:shadow-[0_0_40px_rgba(6,182,212,0.3)] disabled:hover:shadow-none disabled:opacity-70"
                >
                  <span className="absolute inset-0 bg-gradient-to-r from-cyan-500 via-blue-500 to-violet-500 opacity-80 group-hover:opacity-100 transition-opacity duration-300"></span>
                  <div className="relative px-8 py-5 bg-black/80 rounded-2xl transition-all duration-300 group-hover:bg-black/40">
                    <div className="flex items-center justify-center space-x-3 text-lg font-bold text-white tracking-wide">
                      {isInvestigating ? (
                        <>
                          <Activity className="w-6 h-6 text-cyan-400 animate-spin" style={{ animationDuration: '3s' }} />
                          <span className="bg-clip-text text-transparent bg-gradient-to-r from-cyan-200 to-white">Analyzing Cluster State...</span>
                        </>
                      ) : (
                        <>
                          <Terminal className="w-6 h-6 text-cyan-400" />
                          <span>Engage Investigation</span>
                        </>
                      )}
                    </div>
                  </div>
                </button>
              </div>
            </div>

            {/* Live Progress Terminal */}
            {progress.length > 0 && !diagnosis && (
              <div className="rounded-3xl border border-white/10 bg-[#0a0a0a]/80 backdrop-blur-xl overflow-hidden shadow-2xl">
                <div className="bg-black/50 px-6 py-4 border-b border-white/5 flex items-center space-x-3">
                  <div className="flex space-x-2">
                    <div className="w-3 h-3 rounded-full bg-red-500/80"></div>
                    <div className="w-3 h-3 rounded-full bg-yellow-500/80"></div>
                    <div className="w-3 h-3 rounded-full bg-green-500/80"></div>
                  </div>
                  <span className="text-xs font-mono text-zinc-500 flex-1 text-center pr-8">agent-execution-stream</span>
                </div>
                <div className="p-8 space-y-5 font-mono text-sm">
                  {progress.map((p, i) => (
                    <div key={i} className="flex items-start space-x-4 animate-in fade-in slide-in-from-bottom-2 duration-500">
                      <div className="flex-shrink-0 mt-0.5">
                        {p.status === 'in_progress' ? (
                          <div className="w-4 h-4 rounded-full border-2 border-cyan-500 border-t-transparent animate-spin"></div>
                        ) : p.status === 'failed' ? (
                          <AlertTriangle className="w-4 h-4 text-red-500" />
                        ) : (
                          <CheckCircle className="w-4 h-4 text-emerald-500" />
                        )}
                      </div>
                      <span className={`${p.status === 'in_progress' ? 'text-cyan-400' : p.status === 'failed' ? 'text-red-400' : 'text-emerald-400'}`}>
                        &gt; {p.step}
                        {p.status === 'in_progress' && <span className="animate-pulse">_</span>}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Stunning Diagnosis Result */}
            {diagnosis && (
              <div className="animate-in zoom-in-95 fade-in duration-500">
                <div className={`relative p-8 md:p-10 rounded-3xl backdrop-blur-xl border shadow-[0_0_50px_rgba(0,0,0,0.5)] overflow-hidden ${diagnosis.root_cause.includes('healthy') ? 'bg-emerald-950/20 border-emerald-500/30' : 'bg-rose-950/20 border-rose-500/30'}`}>
                  
                  {/* Subtle glowing background based on status */}
                  <div className={`absolute top-0 right-0 w-96 h-96 rounded-full mix-blend-screen filter blur-[100px] opacity-20 pointer-events-none ${diagnosis.root_cause.includes('healthy') ? 'bg-emerald-500' : 'bg-rose-500'}`} />

                  <div className="relative z-10 space-y-10">
                    
                    {/* Diagnosis Header */}
                    <div className="space-y-6">
                      <div className="flex flex-wrap gap-3">
                        <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-bold tracking-widest uppercase border ${diagnosis.root_cause.includes('healthy') ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-rose-500/10 text-rose-400 border-rose-500/20'}`}>
                          {diagnosis.root_cause.includes('healthy') ? 'System Healthy' : 'Critical Issue'}
                        </span>
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold tracking-widest uppercase bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                          Confidence: {diagnosis.confidence}%
                        </span>
                        {diagnosis.namespace && (
                          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold tracking-widest uppercase bg-white/5 text-zinc-300 border border-white/10">
                            NS: {diagnosis.namespace}
                          </span>
                        )}
                      </div>
                      
                      <h3 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-white leading-tight">
                        {diagnosis.root_cause}
                      </h3>
                    </div>

                    {/* Explanation */}
                    <div className="space-y-4">
                      <div className="flex items-center space-x-3 text-zinc-400">
                        <div className="w-8 h-[1px] bg-zinc-700"></div>
                        <h4 className="text-sm font-bold uppercase tracking-widest text-zinc-300">Detailed Explanation</h4>
                      </div>
                      <p className="text-lg text-zinc-300 leading-relaxed font-light pl-11">
                        {diagnosis.explanation}
                      </p>
                    </div>

                    {/* Fix & Prevention */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-4">
                      {diagnosis.fix && (
                        <div className="bg-gradient-to-br from-blue-950/40 to-cyan-950/20 p-6 rounded-2xl border border-cyan-500/20 shadow-inner">
                          <h4 className="text-sm font-bold uppercase tracking-widest text-cyan-400 mb-4 flex items-center space-x-2">
                            <CheckCircle className="w-4 h-4" />
                            <span>Suggested Fix</span>
                          </h4>
                          <p className="text-zinc-200 leading-relaxed text-sm">
                            {diagnosis.fix}
                          </p>
                        </div>
                      )}
                      
                      {diagnosis.prevention && (
                        <div className="bg-gradient-to-br from-violet-950/40 to-purple-950/20 p-6 rounded-2xl border border-violet-500/20 shadow-inner">
                          <h4 className="text-sm font-bold uppercase tracking-widest text-violet-400 mb-4 flex items-center space-x-2">
                            <Activity className="w-4 h-4" />
                            <span>Prevention Strategy</span>
                          </h4>
                          <p className="text-zinc-200 leading-relaxed text-sm">
                            {diagnosis.prevention}
                          </p>
                        </div>
                      )}
                    </div>

                    {/* Command Codeblock */}
                    {diagnosis.kubectl_command && (
                      <div className="pt-6">
                        <h4 className="text-xs font-bold text-emerald-400 uppercase tracking-widest mb-3 pl-1">Executable Command</h4>
                        <div className="relative group/code">
                          <div className="absolute inset-0 bg-emerald-500/20 blur-md opacity-0 group-hover/code:opacity-100 transition-opacity duration-500 rounded-xl"></div>
                          <div className="relative bg-[#050505] p-5 rounded-xl border border-emerald-500/30 overflow-x-auto shadow-2xl">
                            <code className="font-mono text-sm text-emerald-400 whitespace-pre-wrap leading-relaxed">
                              {diagnosis.kubectl_command}
                            </code>
                          </div>
                        </div>
                      </div>
                    )}
                    
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Majestic History Sidebar */}
          <div className="xl:col-span-4 space-y-6">
            <div className="flex items-center justify-between px-2">
              <h3 className="text-xl font-bold text-white tracking-tight">Agent History</h3>
              <span className="text-xs font-bold bg-white/10 text-zinc-300 px-3 py-1 rounded-full">
                {history.length} Runs
              </span>
            </div>
            
            <div className="space-y-4 max-h-[80vh] overflow-y-auto pr-2 custom-scrollbar pb-10">
              {history.length === 0 ? (
                <div className="p-10 border border-dashed border-white/10 rounded-3xl text-center flex flex-col items-center justify-center space-y-4">
                  <div className="p-4 bg-white/5 rounded-full">
                    <Activity className="w-6 h-6 text-zinc-600" />
                  </div>
                  <span className="text-sm font-medium text-zinc-500">No telemetry recorded yet</span>
                </div>
              ) : (
                history.map((run) => (
                  <div key={run.id} className="relative group p-6 bg-zinc-900/40 backdrop-blur-sm border border-white/5 rounded-3xl hover:bg-zinc-800/60 hover:border-white/10 transition-all duration-300 cursor-pointer overflow-hidden">
                    <div className="absolute top-0 left-0 w-1 h-full bg-gradient-to-b from-cyan-500 to-transparent opacity-50 group-hover:opacity-100 transition-opacity" />
                    
                    <div className="flex justify-between items-start mb-4">
                      <span className="text-xs font-bold text-zinc-500 uppercase tracking-widest">
                        {new Date(run.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}
                        <span className="mx-1.5 opacity-50">•</span>
                        {new Date(run.created_at).toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })}
                      </span>
                      <span className="text-xs font-extrabold bg-cyan-500/10 text-cyan-400 px-2 py-1 rounded border border-cyan-500/20 shadow-sm">
                        {run.confidence}%
                      </span>
                    </div>
                    
                    <p className="text-sm font-medium text-zinc-300 line-clamp-3 leading-relaxed mb-5 group-hover:text-white transition-colors">
                      {run.root_cause}
                    </p>
                    
                    <div className="flex items-center text-xs font-bold uppercase tracking-widest text-zinc-500 group-hover:text-cyan-400 transition-colors">
                      <span>View analysis</span>
                      <ChevronRight className="w-4 h-4 ml-1 transform group-hover:translate-x-1.5 transition-transform" />
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

        </div>
      </div>
      
      {/* Global styles for scrollbar and animations */}
      <style dangerouslySetInnerHTML={{__html: `
        .custom-scrollbar::-webkit-scrollbar {
          width: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(255, 255, 255, 0.1);
          border-radius: 10px;
        }
        .custom-scrollbar:hover::-webkit-scrollbar-thumb {
          background: rgba(255, 255, 255, 0.2);
        }
      `}} />
    </div>
  );
}

