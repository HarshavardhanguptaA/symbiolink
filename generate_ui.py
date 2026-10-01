import os

files = {
    "frontend/src/index.css": """@import "tailwindcss";

@theme {
  --color-background: #0f1115;
  --color-surface: #181a1f;
  --color-surface-hover: #22252a;
  --color-border: #2a2d35;
  --color-foreground: #f8fafc;
  --color-muted: #94a3b8;
  --color-accent: #10b981;
  --color-accent-hover: #059669;
  --color-danger: #ef4444;
  --color-warning: #f59e0b;
}

body {
  background-color: var(--color-background);
  color: var(--color-foreground);
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
  margin: 0;
}
""",

    "frontend/src/types/index.ts": """export interface Profile {
  industry: string;
  process: string;
  material: string;
  waste_type: string;
  quantity_kg_month: number;
  location: string;
}

export interface Application {
  application_id: string;
  category: string;
  description: string;
  overall_status: string;
}

export interface Evidence {
  title: string;
  doi?: string;
  url?: string;
  hybrid_score?: number;
  evidence_status: string;
  normalized_extraction: {
    material: string;
    waste: string;
    treatment: string;
    transformation: string;
    output_material: string;
    property_changes: string[];
    constraints: string[];
    application: string;
  };
}

export interface Recommendation {
  pathway_id: string;
  output_material: string;
  applications: Application[];
  component_scores: Record<string, number>;
  total_score: number;
  constraint_status: string;
  research_evidence: Evidence[];
  validation_required: boolean;
}

export interface ApiResponse {
  input_profile: Profile;
  deterministic_match: {
    candidates: Recommendation[];
    excluded_pathways: any[];
  };
  research: {
    research_available: boolean;
    status: string;
    papers_considered: number;
  };
  recommendations: Recommendation[];
  evidence_conflicts: any[];
  requires_review: boolean;
}
""",

    "frontend/src/services/api.ts": """import axios from 'axios';
import type { Profile, ApiResponse } from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const analyzeWaste = async (profile: Profile): Promise<ApiResponse> => {
  const response = await axios.post(`${API_BASE}/api/recommend`, profile);
  return response.data;
};
""",

    "frontend/src/App.tsx": """import { useState } from 'react';
import type { Profile, ApiResponse } from './types';
import { analyzeWaste } from './services/api';
import { Header } from './components/Header';
import { InputForm } from './components/InputForm';
import { LoadingState } from './components/LoadingState';
import { ErrorState } from './components/ErrorState';
import { EmptyState } from './components/EmptyState';
import { RecommendationPage } from './pages/RecommendationPage';

function App() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<{status: number, message: string} | null>(null);
  const [data, setData] = useState<ApiResponse | null>(null);

  const handleSubmit = async (p: Profile) => {
    setLoading(true);
    setError(null);
    setData(null);
    setProfile(p);
    
    try {
      const res = await analyzeWaste(p);
      setData(res);
    } catch (err: any) {
      if (err.response && err.response.status === 404) {
        setError({ status: 404, message: "No viable pathway found" });
      } else if (err.response && err.response.status === 422) {
        setError({ status: 422, message: "Invalid input profile provided." });
      } else {
        setError({ status: 500, message: err.message || 'Backend unavailable.' });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 w-full max-w-[1400px] mx-auto px-6 py-12">
        {!profile && !loading && !error && !data && (
          <InputForm onSubmit={handleSubmit} />
        )}

        {loading && <LoadingState />}

        {error && error.status === 404 && (
          <EmptyState onReset={() => { setError(null); setProfile(null); }} />
        )}

        {error && error.status !== 404 && (
          <ErrorState message={error.message} onRetry={() => { setError(null); setProfile(null); }} />
        )}

        {data && profile && (
          <RecommendationPage data={data} profile={profile} onReset={() => {
            setData(null);
            setProfile(null);
          }} />
        )}
      </main>
    </div>
  );
}

export default App;
""",

    "frontend/src/components/Header.tsx": """import { Layers } from 'lucide-react';

export const Header = () => {
  return (
    <header className="w-full border-b border-border bg-surface sticky top-0 z-50">
      <div className="max-w-[1400px] mx-auto px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Layers className="w-6 h-6 text-accent" />
          <div>
            <h1 className="font-bold text-lg leading-tight tracking-wide">SymbioLink</h1>
            <p className="text-[10px] text-muted tracking-widest uppercase">Industrial Symbiosis Intelligence</p>
          </div>
        </div>
        <div className="hidden md:flex items-center gap-6 text-sm font-medium text-muted">
          <span className="hover:text-foreground cursor-pointer transition-colors">Knowledge Base</span>
          <span className="hover:text-foreground cursor-pointer transition-colors">Evidence Engine</span>
          <span className="bg-background border border-border px-3 py-1 rounded-full text-xs text-foreground">
            Pilot: Plastics
          </span>
        </div>
      </div>
    </header>
  );
};
""",

    "frontend/src/components/InputForm.tsx": """import { useState } from 'react';
import type { Profile } from '../types';
import { ArrowRight } from 'lucide-react';

interface Props {
  onSubmit: (p: Profile) => void;
}

export const InputForm = ({ onSubmit }: Props) => {
  const [profile, setProfile] = useState<Profile>({
    industry: 'Plastic Manufacturing',
    process: 'Injection Molding',
    material: 'PP',
    waste_type: 'Sprues, runners and rejected parts',
    quantity_kg_month: 500,
    location: 'Coimbatore, Tamil Nadu'
  });

  const handleChange = (e: any) => {
    const { name, value } = e.target;
    setProfile(prev => ({ ...prev, [name]: name === 'quantity_kg_month' ? Number(value) : value }));
  };

  return (
    <div className="w-full max-w-4xl mx-auto mt-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="mb-12 text-center space-y-4">
        <div className="text-accent text-xs font-bold tracking-widest uppercase mb-4">Industrial Material Intelligence</div>
        <h2 className="text-4xl md:text-5xl font-extrabold tracking-tight text-white leading-tight">
          Turn manufacturing waste <br className="hidden md:block" />
          <span className="text-muted">into evidence-backed opportunities.</span>
        </h2>
        <p className="text-muted text-lg max-w-2xl mx-auto">
          SymbioLink maps your material, process and waste context against transformation pathways, applications and scientific evidence.
        </p>
      </div>

      <div className="bg-surface border border-border p-8 rounded-2xl shadow-2xl">
        <div className="mb-8 border-b border-border pb-4">
          <h3 className="text-xl font-bold text-white">Waste Context</h3>
          <p className="text-sm text-muted">Describe the material stream you want to evaluate.</p>
        </div>

        <form onSubmit={(e) => { e.preventDefault(); onSubmit(profile); }} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Industry</label>
              <select name="industry" value={profile.industry} onChange={handleChange} className="w-full bg-background border border-border text-foreground rounded-lg p-3 focus:outline-none focus:border-accent transition-colors">
                <option value="Plastic Manufacturing">Plastic Manufacturing</option>
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Process</label>
              <select name="process" value={profile.process} onChange={handleChange} className="w-full bg-background border border-border text-foreground rounded-lg p-3 focus:outline-none focus:border-accent transition-colors">
                <option value="Injection Molding">Injection Molding</option>
                <option value="Extrusion">Extrusion</option>
                <option value="Blow Molding">Blow Molding</option>
                <option value="Film Blowing">Film Blowing</option>
                <option value="Extrusion Compounding">Extrusion Compounding</option>
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Material</label>
              <select name="material" value={profile.material} onChange={handleChange} className="w-full bg-background border border-border text-foreground rounded-lg p-3 focus:outline-none focus:border-accent transition-colors">
                <option value="PP">PP</option>
                <option value="PET">PET</option>
                <option value="HDPE">HDPE</option>
                <option value="LDPE">LDPE</option>
                <option value="LLDPE">LLDPE</option>
                <option value="ABS">ABS</option>
                <option value="PVC">PVC</option>
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Waste Type</label>
              <select name="waste_type" value={profile.waste_type} onChange={handleChange} className="w-full bg-background border border-border text-foreground rounded-lg p-3 focus:outline-none focus:border-accent transition-colors">
                <option value="Sprues, runners and rejected parts">Sprues, runners and rejected parts</option>
                <option value="Films and flexible packaging">Films and flexible packaging</option>
                <option value="Bottles and rigid containers">Bottles and rigid containers</option>
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Quantity (kg/month)</label>
              <input type="number" name="quantity_kg_month" value={profile.quantity_kg_month} onChange={handleChange} className="w-full bg-background border border-border text-foreground rounded-lg p-3 focus:outline-none focus:border-accent transition-colors" />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Location</label>
              <input type="text" name="location" value={profile.location} onChange={handleChange} className="w-full bg-background border border-border text-foreground rounded-lg p-3 focus:outline-none focus:border-accent transition-colors" />
            </div>
          </div>
          
          <div className="pt-6 text-center">
            <button type="submit" className="w-full md:w-auto px-12 py-4 bg-accent hover:bg-accent-hover text-background font-bold rounded-xl transition-all flex items-center justify-center gap-2 mx-auto">
              Analyze Waste <ArrowRight className="w-5 h-5" />
            </button>
            <p className="text-xs text-muted mt-4">Analysis combines structured industrial knowledge with available scientific evidence.</p>
          </div>
        </form>
      </div>
    </div>
  );
};
""",

    "frontend/src/components/LoadingState.tsx": """export const LoadingState = () => {
  return (
    <div className="flex flex-col items-center justify-center py-32 space-y-8 animate-in fade-in duration-500">
      <div className="relative w-24 h-24">
        <div className="absolute inset-0 rounded-full border-t-2 border-accent animate-spin"></div>
        <div className="absolute inset-2 rounded-full border-r-2 border-muted animate-spin opacity-50" style={{ animationDirection: 'reverse', animationDuration: '1.5s' }}></div>
      </div>
      <div className="text-center space-y-2">
        <h3 className="text-xl font-bold text-white">Analyzing material stream...</h3>
        <div className="text-sm text-muted space-y-1">
          <p className="animate-pulse">01 Matching industrial context</p>
          <p className="animate-pulse delay-150">02 Checking transformation pathways</p>
          <p className="animate-pulse delay-300">03 Reviewing scientific evidence</p>
        </div>
      </div>
    </div>
  );
};
""",

    "frontend/src/components/EmptyState.tsx": """import { ShieldX } from 'lucide-react';

export const EmptyState = ({ onReset }: { onReset: () => void }) => {
  return (
    <div className="bg-surface border border-border rounded-2xl p-12 text-center max-w-2xl mx-auto mt-16 animate-in fade-in zoom-in duration-500">
      <ShieldX className="w-16 h-16 text-muted mx-auto mb-6" />
      <h2 className="text-2xl font-bold text-white mb-4">No viable pathway identified</h2>
      <p className="text-muted mb-8 text-lg">
        The current SymbioLink knowledge base and evidence set do not support a recommendation for this input.
      </p>
      <div className="bg-background border border-border rounded-lg p-4 mb-8 text-sm text-gray-400">
        This does not mean the material has no possible reuse pathway. It means the current evidence and knowledge base did not support a recommendation.
      </div>
      <button onClick={onReset} className="px-8 py-3 bg-surface hover:bg-background border border-border text-white rounded-lg transition-colors font-medium">
        Start Another Analysis
      </button>
    </div>
  );
};
""",

    "frontend/src/components/ErrorState.tsx": """import { AlertTriangle } from 'lucide-react';

export const ErrorState = ({ message, onRetry }: { message: string, onRetry: () => void }) => {
  return (
    <div className="bg-surface border border-danger/30 rounded-2xl p-12 text-center max-w-2xl mx-auto mt-16">
      <AlertTriangle className="w-16 h-16 text-danger mx-auto mb-6" />
      <h2 className="text-2xl font-bold text-white mb-4">Analysis Error</h2>
      <p className="text-danger mb-8">{message}</p>
      <button onClick={onRetry} className="px-8 py-3 bg-surface hover:bg-background border border-border text-white rounded-lg transition-colors font-medium">
        Go Back
      </button>
    </div>
  );
};
""",

    "frontend/src/components/EvidenceFlow.tsx": """import { Background, Controls, ReactFlow, MarkerType } from '@xyflow/react';
import type { Node, Edge } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import type { Profile, Recommendation } from '../types';

export const EvidenceFlow = ({ profile, rec }: { profile: Profile, rec: Recommendation }) => {
  const nodeStyle = {
    background: 'var(--color-surface)',
    color: '#fff',
    border: '1px solid var(--color-border)',
    borderRadius: '8px',
    padding: '16px',
    fontSize: '14px',
    width: 220,
    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.5)',
  };

  const getEvidenceTitle = () => {
    if (rec.research_evidence.length > 0) return rec.research_evidence[0].title;
    return "No live evidence found";
  };

  const nodes: Node[] = [
    { 
      id: '1', 
      position: { x: 50, y: 50 }, 
      data: { label: <div className="text-center"><div className="text-xs text-muted mb-2 font-bold tracking-wider">1. WASTE STREAM</div><div className="font-medium text-white">{profile.material}<br/>{profile.waste_type}</div></div> }, 
      style: nodeStyle 
    },
    { 
      id: '2', 
      position: { x: 350, y: 50 }, 
      data: { label: <div className="text-center"><div className="text-xs text-muted mb-2 font-bold tracking-wider">2. TRANSFORMATION</div><div className="font-medium text-white">{rec.pathway_id}</div></div> }, 
      style: nodeStyle 
    },
    { 
      id: '3', 
      position: { x: 650, y: 50 }, 
      data: { label: <div className="text-center"><div className="text-xs text-muted mb-2 font-bold tracking-wider">3. OUTPUT MATERIAL</div><div className="font-medium text-white">{rec.output_material}</div></div> }, 
      style: nodeStyle 
    },
    { 
      id: '4', 
      position: { x: 950, y: 50 }, 
      data: { label: <div className="text-center"><div className="text-xs text-muted mb-2 font-bold tracking-wider">4. APPLICATION</div><div className="font-medium text-white">{rec.applications[0]?.category || "General"}</div></div> }, 
      style: nodeStyle 
    },
    { 
      id: '5', 
      position: { x: 1250, y: 50 }, 
      data: { label: <div className="text-center"><div className="text-xs text-muted mb-2 font-bold tracking-wider">5. EVIDENCE</div><div className="font-medium text-accent">{rec.research_evidence.length > 0 ? "Peer-Reviewed Study" : "Heuristic Base"}</div><div className="text-xs text-muted mt-2 truncate px-2">{getEvidenceTitle()}</div></div> }, 
      style: nodeStyle 
    }
  ];

  const edgeStyle = {
    stroke: 'var(--color-muted)',
    strokeWidth: 2,
  };

  const markerEnd = {
    type: MarkerType.ArrowClosed,
    color: 'var(--color-muted)',
  };

  const edges: Edge[] = [
    { id: 'e1-2', source: '1', target: '2', animated: true, style: edgeStyle, markerEnd },
    { id: 'e2-3', source: '2', target: '3', animated: true, style: edgeStyle, markerEnd },
    { id: 'e3-4', source: '3', target: '4', animated: true, style: edgeStyle, markerEnd },
    { id: 'e4-5', source: '4', target: '5', animated: true, style: edgeStyle, markerEnd },
  ];

  return (
    <div className="h-[300px] w-full rounded-xl overflow-hidden bg-background border border-border">
      <ReactFlow nodes={nodes} edges={edges} fitView minZoom={0.5} maxZoom={1.5} nodesDraggable={false}>
        <Background color="#2a2d35" gap={16} size={1} />
        <Controls showInteractive={false} className="bg-surface border-border fill-white" />
      </ReactFlow>
    </div>
  );
};
""",

    "frontend/src/pages/RecommendationPage.tsx": """import { ArrowLeft, ArrowRight, ExternalLink, CheckCircle2, AlertCircle } from 'lucide-react';
import type { ApiResponse, Profile } from '../types';
import { EvidenceFlow } from '../components/EvidenceFlow';

export const RecommendationPage = ({ data, profile, onReset }: { data: ApiResponse, profile: Profile, onReset: () => void }) => {
  const rec = data.recommendations[0];
  
  if (!rec) return null;

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      <div className="flex items-center gap-4 text-muted mb-8">
        <button onClick={onReset} className="hover:text-white transition-colors flex items-center text-sm font-medium">
          <ArrowLeft className="w-4 h-4 mr-2" /> New Analysis
        </button>
        <span className="text-border">/</span>
        <span className="text-white font-medium">Analysis Result</span>
      </div>

      <div className="text-sm text-muted bg-surface inline-block px-4 py-2 rounded-full border border-border mb-4">
        {profile.industry} · {profile.process} · {profile.material}
      </div>

      {/* Recommendation Hero */}
      <div className="bg-surface border border-border rounded-2xl p-8 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-accent/5 rounded-full blur-3xl -mr-20 -mt-20 pointer-events-none"></div>
        
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-8 relative z-10">
          <div>
            <div className="text-xs font-bold text-accent tracking-widest uppercase mb-3">Recommended Pathway</div>
            <h2 className="text-4xl font-bold text-white mb-2">{rec.output_material}</h2>
            <div className="text-sm text-muted font-mono bg-background border border-border px-3 py-1 rounded inline-block">
              {rec.pathway_id}
            </div>
            
            <div className="mt-8 space-y-2 border-l-2 border-border pl-4">
              <p className="text-sm text-muted uppercase tracking-wider font-bold">Transformation</p>
              <p className="text-lg text-white">Mechanical re-extrusion / blending</p>
            </div>
          </div>
          
          <div className="flex flex-col items-center justify-center bg-background border border-border rounded-full w-40 h-40 shrink-0">
            <span className="text-4xl font-black text-white">{rec.total_score}</span>
            <span className="text-[10px] text-muted tracking-wide uppercase mt-1">Score</span>
            <span className="text-xs text-muted text-center leading-tight mt-2 px-2">MVP heuristic<br/>compatibility</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          
          {/* Applications */}
          <section className="bg-surface border border-border rounded-2xl p-8">
            <h3 className="text-xl font-bold text-white mb-6">Potential Applications</h3>
            <div className="grid gap-4 md:grid-cols-2">
              {rec.applications.map(app => (
                <div key={app.application_id} className="bg-background border border-border p-5 rounded-xl hover:border-border/80 transition-colors">
                  <h4 className="text-white font-medium mb-2">{app.category}</h4>
                  <p className="text-sm text-muted leading-relaxed">{app.description}</p>
                </div>
              ))}
            </div>
          </section>

          {/* Evidence Flow */}
          <section className="bg-surface border border-border rounded-2xl p-8">
            <div className="mb-6">
              <h3 className="text-xl font-bold text-white mb-1">Evidence Pathway</h3>
              <p className="text-sm text-muted">How the recommendation connects waste, transformation, application and evidence.</p>
            </div>
            <EvidenceFlow profile={profile} rec={rec} />
          </section>

          {/* Evidence */}
          <section className="bg-surface border border-border rounded-2xl p-8">
            <h3 className="text-xl font-bold text-white mb-6">Scientific Evidence</h3>
            {rec.research_evidence.length === 0 ? (
              <div className="bg-background border border-border p-6 rounded-xl text-center">
                <p className="text-muted">No scientific evidence retrieved for this pathway.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {rec.research_evidence.map((ev, i) => (
                  <div key={i} className="bg-background border border-border p-6 rounded-xl relative group">
                    <div className="text-[10px] font-bold text-accent tracking-widest uppercase mb-3 border border-accent/20 bg-accent/5 inline-block px-2 py-1 rounded">
                      [{ev.evidence_status}]
                    </div>
                    <h4 className="text-lg font-medium text-white mb-3 leading-snug pr-8">{ev.title}</h4>
                    {ev.doi && (
                      <div className="text-sm text-muted mb-4 font-mono">DOI: {ev.doi}</div>
                    )}
                    <a href={ev.url || `https://doi.org/${ev.doi}`} target="_blank" rel="noreferrer" className="inline-flex items-center text-sm font-medium text-accent hover:text-accent-hover transition-colors">
                      View source <ExternalLink className="w-4 h-4 ml-1" />
                    </a>
                  </div>
                ))}
              </div>
            )}
          </section>

        </div>

        <div className="space-y-8">
          {/* Compatibility */}
          <section className="bg-surface border border-border rounded-2xl p-8">
            <h3 className="text-lg font-bold text-white mb-6">Compatibility Assessment</h3>
            <div className="space-y-4">
              {Object.entries(rec.component_scores).map(([k, v]) => (
                <div key={k} className="flex items-center justify-between">
                  <span className="text-sm text-muted capitalize">{k.replace('_', ' ')} Match</span>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-mono text-white">{v}</span>
                    {v > 0.5 ? <CheckCircle2 className="w-4 h-4 text-accent" /> : <AlertCircle className="w-4 h-4 text-warning" />}
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-6 pt-4 border-t border-border flex justify-between items-center">
              <span className="text-sm font-bold text-white">Overall Score</span>
              <span className="font-mono text-accent font-bold">{rec.total_score}</span>
            </div>
            <div className="mt-4 text-[10px] text-muted text-center uppercase tracking-wider">
              MVP heuristic compatibility assessment
            </div>
          </section>

          {/* Constraints */}
          {(rec.validation_required || data.evidence_conflicts.length > 0) && (
            <section className="bg-background border border-warning/30 rounded-2xl p-6 relative overflow-hidden">
              <div className="absolute top-0 left-0 w-1 h-full bg-warning"></div>
              <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                <AlertCircle className="w-5 h-5 text-warning" /> Constraints & Validation
              </h3>
              <ul className="space-y-4">
                {rec.validation_required && (
                  <li className="text-sm text-gray-300 bg-surface border border-border p-4 rounded-lg">
                    <span className="text-warning font-bold uppercase text-xs block mb-1">Requires Validation</span>
                    Recovered performance can vary with recycled content and application requirements.
                  </li>
                )}
                {data.evidence_conflicts.map((conf, i) => (
                  <li key={i} className="text-sm text-gray-300 bg-surface border border-border p-4 rounded-lg">
                    <span className="text-warning font-bold uppercase text-xs block mb-1">Evidence Warning</span>
                    {conf.description}
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      </div>
    </div>
  );
};
"""
}

for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
print("Files generated successfully.")
