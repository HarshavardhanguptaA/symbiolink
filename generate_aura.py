import os

files = {}

files["frontend/src/index.css"] = """@import "tailwindcss";

@theme {
  --color-background: #09090b;
  --color-surface: #121214;
  --color-surface-hover: #18181b;
  --color-surface-raised: #1c1c1f;
  --color-border: #27272a;
  --color-foreground: #fafafa;
  --color-muted: #a1a1aa;
  --color-accent: #10b981;
  --color-accent-hover: #059669;
  --color-danger: #ef4444;
  --color-warning: #f59e0b;
  
  --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
}

body {
  background-color: var(--color-background);
  color: var(--color-foreground);
  font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased;
  margin: 0;
  overflow-x: hidden;
}

.glass-panel {
  background: rgba(18, 18, 20, 0.6);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--color-border);
}

.card-hover {
  transition: all 0.2s ease-in-out;
}
.card-hover:hover {
  transform: translateY(-2px);
  border-color: #3f3f46;
  box-shadow: 0 10px 30px -10px rgba(0,0,0,0.5);
}

/* Scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
::-webkit-scrollbar-track {
  background: var(--color-background);
}
::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
  background: #3f3f46;
}

/* React Flow custom styles */
.react-flow__node {
  border-radius: 12px;
}
.react-flow__pane {
  background-color: var(--color-background);
}
.react-flow__controls {
  box-shadow: none !important;
}
.react-flow__controls-button {
  background-color: var(--color-surface) !important;
  border-bottom: 1px solid var(--color-border) !important;
  fill: var(--color-foreground) !important;
}
"""

files["frontend/src/types/index.ts"] = """export interface Profile {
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
"""

files["frontend/src/services/api.ts"] = """import axios from 'axios';
import type { Profile, ApiResponse } from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const analyzeWaste = async (profile: Profile): Promise<ApiResponse> => {
  const response = await axios.post(`${API_BASE}/api/recommend`, profile);
  return response.data;
};
"""

files["frontend/src/components/Sidebar.tsx"] = """import { LayoutDashboard, Factory, Box, Recycle, Lightbulb, FileText, Settings, Layers } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';

export const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const navItems = [
    { name: 'Dashboard', path: '/app', icon: LayoutDashboard },
    { name: 'Industry Profile', path: '#', icon: Factory },
    { name: 'Products', path: '#', icon: Box },
    { name: 'Waste Streams', path: '#', icon: Recycle },
    { name: 'Opportunities', path: '/app/opportunities', icon: Lightbulb },
    { name: 'Evidence', path: '/app/evidence', icon: FileText },
  ];

  return (
    <aside className="w-64 border-r border-border bg-surface hidden lg:flex flex-col h-screen fixed top-0 left-0">
      <div className="h-16 flex items-center px-6 border-b border-border">
        <Layers className="w-6 h-6 text-accent mr-3" />
        <span className="font-bold text-lg tracking-wide text-foreground">SymbioLink</span>
      </div>
      
      <div className="flex-1 py-6 px-4 space-y-1 overflow-y-auto">
        <div className="text-xs font-bold text-muted uppercase tracking-wider mb-4 px-2">Workspace</div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <button
              key={item.name}
              onClick={() => navigate(item.path)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive ? 'bg-surface-raised text-white border border-border' : 'text-muted hover:text-white hover:bg-surface-hover border border-transparent'
              }`}
            >
              <Icon className="w-4 h-4" />
              {item.name}
            </button>
          );
        })}
      </div>

      <div className="p-4 border-t border-border">
        <button className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-muted hover:text-white hover:bg-surface-hover transition-colors">
          <Settings className="w-4 h-4" />
          Settings
        </button>
        <div className="mt-4 px-3 py-3 bg-surface-raised rounded-lg border border-border">
          <div className="text-xs text-muted mb-1">Current Profile</div>
          <div className="text-sm font-bold text-white truncate">Plastic Manufacturing</div>
          <div className="text-xs text-accent mt-1 flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-accent"></span> Active Pilot
          </div>
        </div>
      </div>
    </aside>
  );
};
"""

files["frontend/src/components/AppShell.tsx"] = """import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';

export const AppShell = () => {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <Sidebar />
      <div className="lg:ml-64 flex flex-col min-h-screen">
        <header className="h-16 border-b border-border bg-surface/50 backdrop-blur-md sticky top-0 z-40 flex items-center justify-between px-8 lg:hidden">
          <div className="font-bold text-lg tracking-wide text-foreground">SymbioLink</div>
        </header>
        <main className="flex-1 p-6 md:p-10 max-w-[1400px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
"""

files["frontend/src/pages/Landing.tsx"] = """import { ArrowRight, Layers } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { ReactFlow, Background, MarkerType } from '@xyflow/react';

export const Landing = () => {
  const navigate = useNavigate();

  const nodes = [
    { id: '1', position: { x: 50, y: 100 }, data: { label: 'RAW MATERIAL' }, style: { background: '#18181b', color: '#a1a1aa', border: '1px solid #27272a', borderRadius: '8px', padding: '12px', fontSize: '11px', fontWeight: 'bold' } },
    { id: '2', position: { x: 250, y: 100 }, data: { label: 'MANUFACTURING' }, style: { background: '#18181b', color: '#a1a1aa', border: '1px solid #27272a', borderRadius: '8px', padding: '12px', fontSize: '11px', fontWeight: 'bold' } },
    { id: '3', position: { x: 450, y: 100 }, data: { label: 'PRODUCT' }, style: { background: '#18181b', color: '#a1a1aa', border: '1px solid #27272a', borderRadius: '8px', padding: '12px', fontSize: '11px', fontWeight: 'bold' } },
    { id: '4', position: { x: 250, y: 220 }, data: { label: 'WASTE' }, style: { background: '#1c1c1f', color: '#f59e0b', border: '1px solid #f59e0b40', borderRadius: '8px', padding: '12px', fontSize: '11px', fontWeight: 'bold' } },
    { id: '5', position: { x: 450, y: 220 }, data: { label: 'TRANSFORMATION' }, style: { background: '#1c1c1f', color: '#fafafa', border: '1px solid #27272a', borderRadius: '8px', padding: '12px', fontSize: '11px', fontWeight: 'bold' } },
    { id: '6', position: { x: 650, y: 220 }, data: { label: 'NEW APPLICATION' }, style: { background: '#052e16', color: '#10b981', border: '1px solid #10b98140', borderRadius: '8px', padding: '12px', fontSize: '11px', fontWeight: 'bold' } }
  ];

  const edges = [
    { id: 'e1-2', source: '1', target: '2', markerEnd: { type: MarkerType.ArrowClosed, color: '#3f3f46' }, style: { stroke: '#3f3f46' } },
    { id: 'e2-3', source: '2', target: '3', markerEnd: { type: MarkerType.ArrowClosed, color: '#3f3f46' }, style: { stroke: '#3f3f46' } },
    { id: 'e2-4', source: '2', target: '4', markerEnd: { type: MarkerType.ArrowClosed, color: '#f59e0b80' }, style: { stroke: '#f59e0b80' }, animated: true },
    { id: 'e4-5', source: '4', target: '5', markerEnd: { type: MarkerType.ArrowClosed, color: '#3f3f46' }, style: { stroke: '#3f3f46' } },
    { id: 'e5-6', source: '5', target: '6', markerEnd: { type: MarkerType.ArrowClosed, color: '#10b981' }, style: { stroke: '#10b981' }, animated: true }
  ];

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="h-20 border-b border-border flex items-center justify-between px-8 max-w-[1400px] w-full mx-auto">
        <div className="flex items-center gap-3">
          <Layers className="w-7 h-7 text-accent" />
          <span className="font-bold text-xl tracking-tight text-foreground">SymbioLink</span>
        </div>
        <div className="flex items-center gap-6">
          <button className="text-sm font-medium text-muted hover:text-white transition-colors">Sign In</button>
          <button onClick={() => navigate('/onboarding')} className="bg-white text-black px-5 py-2.5 rounded-lg text-sm font-bold hover:bg-gray-200 transition-colors">
            Get Started
          </button>
        </div>
      </header>

      <main className="flex-1 flex flex-col items-center pt-24 px-6 max-w-[1400px] mx-auto w-full">
        <div className="text-center max-w-4xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-8 duration-1000">
          <div className="inline-flex items-center border border-border bg-surface px-4 py-1.5 rounded-full text-[11px] font-bold text-accent tracking-widest uppercase mb-4">
            Industrial Symbiosis Intelligence
          </div>
          
          <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-white leading-[1.1]">
            Turn industrial waste <br className="hidden md:block" />
            <span className="text-muted">into material opportunities.</span>
          </h1>
          
          <p className="text-lg md:text-xl text-muted max-w-2xl mx-auto leading-relaxed">
            SymbioLink connects your manufacturing context with material knowledge, transformation pathways, applications and scientific evidence.
          </p>
          
          <div className="pt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
            <button onClick={() => navigate('/onboarding')} className="w-full sm:w-auto px-8 py-4 bg-accent hover:bg-accent-hover text-background font-bold rounded-xl transition-all flex items-center justify-center gap-2 text-base">
              Register Your Industry <ArrowRight className="w-5 h-5" />
            </button>
            <button onClick={() => navigate('/app')} className="w-full sm:w-auto px-8 py-4 bg-surface border border-border hover:bg-surface-hover text-white font-bold rounded-xl transition-all text-base">
              Explore Platform
            </button>
          </div>
        </div>

        <div className="w-full h-[400px] mt-24 border border-border rounded-2xl overflow-hidden glass-panel relative animate-in fade-in duration-1000 delay-500">
          <div className="absolute top-6 left-6 z-10">
            <div className="text-xs font-bold text-white tracking-widest uppercase">Material System Topology</div>
            <div className="text-xs text-muted mt-1">Example workflow mapping</div>
          </div>
          <ReactFlow nodes={nodes} edges={edges} fitView minZoom={0.5} maxZoom={1.5} nodesDraggable={false} panOnDrag={false}>
            <Background color="#27272a" gap={20} size={1} />
          </ReactFlow>
        </div>
      </main>
    </div>
  );
};
"""

files["frontend/src/pages/Onboarding.tsx"] = """import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, ArrowLeft, CheckCircle2, Factory, Package, Box, Shuffle, Recycle, FileCheck } from 'lucide-react';

const steps = [
  { id: 1, title: 'Industry', icon: Factory },
  { id: 2, title: 'Products', icon: Package },
  { id: 3, title: 'Materials', icon: Box },
  { id: 4, title: 'Mapping', icon: Shuffle },
  { id: 5, title: 'Waste', icon: Recycle },
  { id: 6, title: 'Review', icon: FileCheck },
];

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <div className="space-y-6">
            <h2 className="text-3xl font-bold text-white tracking-tight mb-2">Create your industry profile</h2>
            <p className="text-muted text-base mb-8">Define your primary industrial operations and location.</p>
            
            <div className="space-y-5">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Industry Sector</label>
                <select className="w-full bg-surface border border-border text-white rounded-xl p-3.5 focus:border-accent focus:ring-1 focus:ring-accent outline-none transition-all">
                  <option>Plastic Manufacturing</option>
                  <option>Textile Processing</option>
                  <option>Metal Fabrication</option>
                </select>
              </div>
              
              <div className="grid grid-cols-2 gap-5">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Company Name</label>
                  <input type="text" placeholder="e.g. Acme Plastics" className="w-full bg-surface border border-border text-white rounded-xl p-3.5 focus:border-accent outline-none transition-all placeholder:text-gray-600" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Location</label>
                  <input type="text" defaultValue="Coimbatore, Tamil Nadu" className="w-full bg-surface border border-border text-white rounded-xl p-3.5 focus:border-accent outline-none transition-all placeholder:text-gray-600" />
                </div>
              </div>
            </div>
          </div>
        );
      case 5:
        return (
          <div className="space-y-6">
            <h2 className="text-3xl font-bold text-white tracking-tight mb-2">What leaves your process?</h2>
            <p className="text-muted text-base mb-8">Define your industrial waste streams.</p>
            
            <div className="bg-surface border border-border rounded-xl p-6 relative overflow-hidden group">
              <div className="absolute top-0 left-0 w-1 h-full bg-warning"></div>
              <div className="grid grid-cols-2 gap-5 mb-5">
                <div>
                  <label className="block text-xs font-bold text-muted uppercase tracking-wider mb-2">Waste Name</label>
                  <input type="text" defaultValue="Sprues & Runners" className="w-full bg-background border border-border text-white rounded-lg p-2.5 text-sm outline-none" />
                </div>
                <div>
                  <label className="block text-xs font-bold text-muted uppercase tracking-wider mb-2">Source Process</label>
                  <select className="w-full bg-background border border-border text-white rounded-lg p-2.5 text-sm outline-none">
                    <option>Injection Molding</option>
                    <option>Extrusion</option>
                  </select>
                </div>
              </div>
              
              <div className="grid grid-cols-3 gap-5 mb-5">
                <div>
                  <label className="block text-xs font-bold text-muted uppercase tracking-wider mb-2">Material</label>
                  <select className="w-full bg-background border border-border text-white rounded-lg p-2.5 text-sm outline-none">
                    <option>PP</option>
                    <option>PET</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold text-muted uppercase tracking-wider mb-2">Quantity</label>
                  <div className="flex">
                    <input type="number" defaultValue={500} className="w-full bg-background border border-border border-r-0 text-white rounded-l-lg p-2.5 text-sm outline-none" />
                    <span className="bg-surface-raised border border-border rounded-r-lg px-3 flex items-center text-xs text-muted">kg/mo</span>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-bold text-muted uppercase tracking-wider mb-2">Processing Status</label>
                  <select className="w-full bg-background border border-border text-white rounded-lg p-2.5 text-sm outline-none">
                    <option>UNPROCESSED</option>
                    <option>PARTIALLY PROCESSED</option>
                  </select>
                </div>
              </div>
            </div>
            
            <button className="w-full border border-dashed border-border text-muted py-4 rounded-xl hover:text-white hover:border-gray-500 transition-colors text-sm font-medium">
              + Add Waste Stream
            </button>
          </div>
        );
      case 6:
        return (
          <div className="space-y-8 text-center py-10">
            <div className="w-20 h-20 bg-accent/10 rounded-full flex items-center justify-center mx-auto mb-6">
              <CheckCircle2 className="w-10 h-10 text-accent" />
            </div>
            <h2 className="text-3xl font-bold text-white tracking-tight">Profile Complete</h2>
            <p className="text-muted text-lg max-w-md mx-auto">
              Your industrial material system has been mapped. SymbioLink is now ready to identify opportunities.
            </p>
          </div>
        );
      default:
        return (
          <div className="space-y-6">
            <h2 className="text-3xl font-bold text-white tracking-tight mb-2">Step {currentStep}</h2>
            <p className="text-muted text-base mb-8">This step is mocked for the UI preview.</p>
            <div className="h-48 border border-dashed border-border rounded-xl flex items-center justify-center text-muted">
              Interactive interface goes here
            </div>
          </div>
        );
    }
  };

  const getSidePanel = () => {
    if (currentStep === 1) return { title: "Why map your industry?", desc: "Your material profile helps us understand how your manufacturing system produces and consumes materials, allowing precise opportunity matching." };
    if (currentStep === 5) return { title: "Why detail waste?", desc: "The physical form and contamination level of waste determine its viable transformation pathways." };
    return { title: "Contextual Help", desc: "Detailed mapping yields better evidence-backed recommendations." };
  };

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="h-16 border-b border-border flex items-center px-8">
        <span className="font-bold text-lg text-white">SymbioLink Setup</span>
      </header>

      <div className="flex-1 max-w-[1200px] w-full mx-auto p-8 grid grid-cols-1 lg:grid-cols-12 gap-12 mt-8">
        
        {/* Left Sidebar - Progress */}
        <div className="lg:col-span-3 hidden lg:block space-y-6">
          <div className="text-xs font-bold text-muted uppercase tracking-wider mb-6">Profile Progress</div>
          <div className="space-y-1">
            {steps.map((step) => {
              const Icon = step.icon;
              const isActive = currentStep === step.id;
              const isPast = currentStep > step.id;
              
              return (
                <div key={step.id} className={`flex items-center gap-3 p-3 rounded-lg transition-all ${isActive ? 'bg-surface border border-border' : ''}`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${isActive ? 'bg-accent/10 text-accent' : isPast ? 'bg-surface text-white' : 'bg-surface text-muted'}`}>
                    {isPast ? <CheckCircle2 className="w-4 h-4" /> : <Icon className="w-4 h-4" />}
                  </div>
                  <span className={`text-sm font-medium ${isActive ? 'text-white' : isPast ? 'text-gray-300' : 'text-muted'}`}>{step.title}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Center - Form Area */}
        <div className="lg:col-span-6 flex flex-col">
          <div className="flex-1">
            {renderStepContent()}
          </div>
          
          <div className="mt-12 pt-6 border-t border-border flex justify-between items-center">
            {currentStep > 1 ? (
              <button onClick={() => setCurrentStep(s => s - 1)} className="px-6 py-2.5 text-muted hover:text-white transition-colors text-sm font-medium flex items-center">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back
              </button>
            ) : <div></div>}
            
            {currentStep < 6 ? (
              <button onClick={() => setCurrentStep(s => s + 1)} className="px-6 py-2.5 bg-white text-black hover:bg-gray-200 transition-colors rounded-lg text-sm font-bold flex items-center">
                Continue <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            ) : (
              <button onClick={() => navigate('/app')} className="px-8 py-3 bg-accent text-background hover:bg-accent-hover transition-colors rounded-lg text-sm font-bold flex items-center">
                Enter Dashboard <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            )}
          </div>
        </div>

        {/* Right - Context Panel */}
        <div className="lg:col-span-3 hidden lg:block">
          <div className="bg-surface border border-border rounded-xl p-6 sticky top-8">
            <div className="text-xs font-bold text-accent tracking-wider uppercase mb-3">Info</div>
            <h3 className="text-sm font-bold text-white mb-2">{getSidePanel().title}</h3>
            <p className="text-sm text-muted leading-relaxed">{getSidePanel().desc}</p>
          </div>
        </div>

      </div>
    </div>
  );
};
"""

files["frontend/src/pages/Dashboard.tsx"] = """import { useNavigate } from 'react-router-dom';
import { ArrowRight, Activity, Box, Recycle, ArchiveRestore } from 'lucide-react';
import { ReactFlow, Background, MarkerType } from '@xyflow/react';

export const Dashboard = () => {
  const navigate = useNavigate();

  const stats = [
    { label: 'Production', value: '12.4', unit: 't / month', icon: Box },
    { label: 'Materials', value: '18.2', unit: 't / month', icon: ArchiveRestore },
    { label: 'Waste', value: '2.1', unit: 't / month', icon: Recycle, highlight: true },
    { label: 'Recovered', value: '1.3', unit: 't / month', icon: Activity },
  ];

  const nodes = [
    { id: '1', position: { x: 50, y: 150 }, data: { label: 'Virgin PP\n15 t/mo' }, style: { background: '#18181b', color: '#fff', border: '1px solid #27272a', borderRadius: '8px', padding: '12px', fontSize: '12px' } },
    { id: '2', position: { x: 300, y: 150 }, data: { label: 'Injection Molding' }, style: { background: '#1c1c1f', color: '#fff', border: '1px solid #3f3f46', borderRadius: '8px', padding: '16px', fontSize: '14px', fontWeight: 'bold' } },
    { id: '3', position: { x: 550, y: 50 }, data: { label: 'Automotive Parts\n12.4 t/mo' }, style: { background: '#18181b', color: '#fff', border: '1px solid #27272a', borderRadius: '8px', padding: '12px', fontSize: '12px' } },
    { id: '4', position: { x: 550, y: 250 }, data: { label: 'Sprues & Runners\n500 kg/mo' }, style: { background: '#27272a', color: '#f59e0b', border: '1px solid #f59e0b40', borderRadius: '8px', padding: '12px', fontSize: '12px', fontWeight: 'bold', cursor: 'pointer' } },
  ];

  const edges = [
    { id: 'e1-2', source: '1', target: '2', markerEnd: { type: MarkerType.ArrowClosed, color: '#52525b' }, style: { stroke: '#52525b' } },
    { id: 'e2-3', source: '2', target: '3', markerEnd: { type: MarkerType.ArrowClosed, color: '#52525b' }, style: { stroke: '#52525b' } },
    { id: 'e2-4', source: '2', target: '4', animated: true, markerEnd: { type: MarkerType.ArrowClosed, color: '#f59e0b' }, style: { stroke: '#f59e0b' } },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h1 className="text-3xl font-bold text-white tracking-tight">Your material system</h1>
        <p className="text-muted mt-1">ABC Plastics Pvt Ltd · Coimbatore, Tamil Nadu</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat, i) => {
          const Icon = stat.icon;
          return (
            <div key={i} className={`bg-surface border p-6 rounded-2xl ${stat.highlight ? 'border-warning/50 shadow-[0_0_15px_rgba(245,158,11,0.05)]' : 'border-border'}`}>
              <div className="flex justify-between items-start mb-4">
                <div className="text-sm font-medium text-muted uppercase tracking-wider">{stat.label}</div>
                <Icon className={`w-5 h-5 ${stat.highlight ? 'text-warning' : 'text-gray-500'}`} />
              </div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-bold text-white">{stat.value}</span>
                <span className="text-sm text-muted">{stat.unit}</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="bg-surface border border-border rounded-2xl p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-bold text-white">System Topology</h2>
          <button className="text-sm font-medium text-white bg-surface-raised border border-border px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors">
            Edit Mapping
          </button>
        </div>
        <div className="h-[400px] bg-background border border-border rounded-xl relative overflow-hidden">
          <ReactFlow 
            nodes={nodes} 
            edges={edges} 
            fitView 
            onNodeClick={(_, node) => { if(node.id === '4') navigate('/app/opportunities'); }}
            className="cursor-pointer"
          >
            <Background color="#27272a" gap={20} size={1} />
          </ReactFlow>
        </div>
      </div>
    </div>
  );
};
"""

files["frontend/src/pages/Opportunities.tsx"] = """import { useNavigate } from 'react-router-dom';
import { ArrowRight, Factory, Box, Activity, AlertCircle } from 'lucide-react';
import type { Profile } from '../types';

export const Opportunities = () => {
  const navigate = useNavigate();

  // Mocking the profile that will be sent to the API in the next step
  const mockProfile: Profile = {
    industry: 'Plastic Manufacturing',
    process: 'Injection Molding',
    material: 'PP',
    waste_type: 'Sprues, runners and rejected parts',
    quantity_kg_month: 500,
    location: 'Coimbatore, Tamil Nadu'
  };

  const handleExplore = () => {
    // Navigate to recommendation view and pass the profile state
    navigate('/app/recommendation', { state: { profile: mockProfile } });
  };

  const handlePetExplore = () => {
    const petProfile = { ...mockProfile, material: 'PET' };
    navigate('/app/recommendation', { state: { profile: petProfile } });
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h1 className="text-3xl font-bold text-white tracking-tight">Industrial Opportunities</h1>
        <p className="text-muted mt-1">Explore evidence-backed pathways for your material streams.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* PP Card */}
        <div className="bg-surface border border-border rounded-2xl overflow-hidden card-hover group">
          <div className="p-6 border-b border-border bg-surface-raised flex justify-between items-start">
            <div>
              <div className="text-xs font-bold text-accent tracking-widest uppercase mb-1">High Potential</div>
              <h2 className="text-xl font-bold text-white">PP Sprues & Runners</h2>
            </div>
            <div className="bg-background px-3 py-1.5 rounded-lg border border-border text-sm font-medium text-white">
              500 kg/mo
            </div>
          </div>
          
          <div className="p-6 space-y-6">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <div className="text-xs text-muted uppercase tracking-wider mb-1 flex items-center gap-1.5"><Factory className="w-3 h-3" /> Process</div>
                <div className="text-sm text-gray-300 font-medium">Injection Molding</div>
              </div>
              <div>
                <div className="text-xs text-muted uppercase tracking-wider mb-1 flex items-center gap-1.5"><Box className="w-3 h-3" /> Material</div>
                <div className="text-sm text-gray-300 font-medium">Polypropylene (PP)</div>
              </div>
            </div>
            
            <div className="bg-background border border-border rounded-xl p-4">
              <div className="text-xs font-bold text-muted uppercase tracking-wider mb-2 flex items-center gap-1.5"><Activity className="w-3 h-3" /> Top Discovered Pathway</div>
              <div className="font-medium text-white">Mechanical Re-extrusion</div>
              <div className="text-sm text-muted mt-1">Output: Recycled PP for structural applications</div>
            </div>
            
            <button onClick={handleExplore} className="w-full py-3.5 bg-white text-black font-bold rounded-xl flex items-center justify-center gap-2 group-hover:bg-gray-200 transition-colors">
              Analyze Pathway <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* PET Card - Error Demo */}
        <div className="bg-surface border border-border rounded-2xl overflow-hidden opacity-75 card-hover group">
          <div className="p-6 border-b border-border bg-surface-raised flex justify-between items-start">
            <div>
              <div className="text-xs font-bold text-muted tracking-widest uppercase mb-1">Pending Evidence</div>
              <h2 className="text-xl font-bold text-white">PET Off-spec Parts</h2>
            </div>
            <div className="bg-background px-3 py-1.5 rounded-lg border border-border text-sm font-medium text-white">
              150 kg/mo
            </div>
          </div>
          
          <div className="p-6 space-y-6">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <div className="text-xs text-muted uppercase tracking-wider mb-1 flex items-center gap-1.5"><Factory className="w-3 h-3" /> Process</div>
                <div className="text-sm text-gray-300 font-medium">Injection Molding</div>
              </div>
              <div>
                <div className="text-xs text-muted uppercase tracking-wider mb-1 flex items-center gap-1.5"><Box className="w-3 h-3" /> Material</div>
                <div className="text-sm text-gray-300 font-medium">PET</div>
              </div>
            </div>
            
            <div className="bg-background border border-dashed border-border rounded-xl p-4 flex items-center gap-3">
              <AlertCircle className="w-5 h-5 text-warning shrink-0" />
              <div className="text-sm text-muted">Analysis currently unsupported by knowledge base. Click to verify.</div>
            </div>
            
            <button onClick={handlePetExplore} className="w-full py-3.5 bg-surface-raised border border-border text-white font-bold rounded-xl flex items-center justify-center gap-2 group-hover:bg-surface-hover transition-colors">
              Check Status <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>

      </div>
    </div>
  );
};
"""

files["frontend/src/pages/RecommendationView.tsx"] = """import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ArrowLeft, ExternalLink, CheckCircle2, AlertCircle, AlertTriangle } from 'lucide-react';
import { analyzeWaste } from '../services/api';
import type { Profile, ApiResponse } from '../types';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import { EmptyState } from '../components/EmptyState';
import { EvidenceFlow } from '../components/EvidenceFlow';

export const RecommendationView = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const profile = location.state?.profile as Profile;

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<{status: number, message: string} | null>(null);
  const [data, setData] = useState<ApiResponse | null>(null);

  useEffect(() => {
    if (!profile) {
      navigate('/app/opportunities');
      return;
    }

    const fetchData = async () => {
      try {
        const res = await analyzeWaste(profile);
        setData(res);
      } catch (err: any) {
        if (err.response?.status === 404) {
          setError({ status: 404, message: "No viable pathway found" });
        } else {
          setError({ status: 500, message: err.message });
        }
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [profile, navigate]);

  if (loading) return <LoadingState />;
  if (error && error.status === 404) return <EmptyState onReset={() => navigate('/app/opportunities')} />;
  if (error) return <ErrorState message={error.message} onRetry={() => navigate('/app/opportunities')} />;
  if (!data || !profile) return null;

  const rec = data.recommendations[0];

  return (
    <div className="space-y-8 animate-in fade-in duration-700 pb-20">
      <div className="flex items-center gap-3 text-sm font-medium mb-6">
        <button onClick={() => navigate('/app/opportunities')} className="text-muted hover:text-white transition-colors flex items-center">
          <ArrowLeft className="w-4 h-4 mr-1.5" /> Back to Opportunities
        </button>
        <span className="text-border">/</span>
        <span className="text-white">Opportunity Analysis</span>
      </div>

      <div className="inline-flex items-center text-xs font-mono text-muted bg-surface border border-border px-3 py-1.5 rounded-full mb-2">
        {profile.industry} · {profile.process} · {profile.material}
      </div>

      {/* Hero */}
      <div className="bg-surface border border-border rounded-3xl p-8 md:p-12 relative overflow-hidden shadow-2xl">
        <div className="absolute top-0 right-0 w-96 h-96 bg-accent/10 rounded-full blur-[100px] -mr-20 -mt-20 pointer-events-none"></div>
        
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-10 relative z-10">
          <div className="flex-1">
            <div className="text-[11px] font-bold text-accent tracking-widest uppercase mb-4 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-accent animate-pulse"></span> Recommended Pathway
            </div>
            <h2 className="text-4xl md:text-5xl font-extrabold text-white mb-3 tracking-tight">{rec.output_material}</h2>
            <div className="text-sm text-muted font-mono bg-background border border-border px-3 py-1 rounded-md inline-block">
              {rec.pathway_id}
            </div>
            
            <div className="mt-10 p-5 bg-background/50 border border-border rounded-xl max-w-xl backdrop-blur-sm">
              <p className="text-[11px] text-muted uppercase tracking-wider font-bold mb-1">Transformation Process</p>
              <p className="text-lg font-medium text-white">Mechanical re-extrusion / blending</p>
            </div>
          </div>
          
          <div className="flex flex-col items-center justify-center bg-surface-raised border border-border rounded-full w-48 h-48 shrink-0 shadow-xl relative">
            <svg className="absolute inset-0 w-full h-full transform -rotate-90">
              <circle cx="96" cy="96" r="88" stroke="var(--color-border)" strokeWidth="4" fill="none" />
              <circle cx="96" cy="96" r="88" stroke="var(--color-accent)" strokeWidth="4" fill="none" strokeDasharray="553" strokeDashoffset={553 - (553 * rec.total_score)} strokeLinecap="round" className="transition-all duration-1000 ease-out" />
            </svg>
            <span className="text-5xl font-black text-white">{rec.total_score}</span>
            <span className="text-xs text-muted uppercase tracking-wider font-bold mt-2 text-center">Compatibility<br/>Score</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 pt-4">
        
        {/* Left Column */}
        <div className="lg:col-span-8 space-y-8">
          
          <section className="bg-surface border border-border rounded-2xl p-8">
            <h3 className="text-2xl font-bold text-white mb-6">Evidence Pathway</h3>
            <div className="mb-8 text-muted text-sm max-w-2xl">Visualizing the flow from waste stream through transformation to final application, backed by scientific evidence.</div>
            <EvidenceFlow profile={profile} rec={rec} />
          </section>

          <section className="bg-surface border border-border rounded-2xl p-8">
            <h3 className="text-2xl font-bold text-white mb-6">Potential Applications</h3>
            <div className="grid gap-4 md:grid-cols-2">
              {rec.applications.map(app => (
                <div key={app.application_id} className="bg-background border border-border p-6 rounded-xl hover:border-gray-600 transition-colors">
                  <h4 className="text-white font-bold mb-2">{app.category}</h4>
                  <p className="text-sm text-muted leading-relaxed">{app.description}</p>
                </div>
              ))}
            </div>
          </section>

          <section className="bg-surface border border-border rounded-2xl p-8">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-2xl font-bold text-white">Scientific Evidence</h3>
              {data.research.research_available === false && (
                <span className="text-xs font-medium bg-warning/10 text-warning border border-warning/20 px-3 py-1 rounded-full">Live API Rate Limited</span>
              )}
            </div>
            
            {rec.research_evidence.length === 0 ? (
              <div className="bg-background border border-border p-10 rounded-xl text-center">
                <FileText className="w-12 h-12 text-border mx-auto mb-4" />
                <p className="text-muted text-lg">No scientific evidence currently available for this specific pathway.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {rec.research_evidence.map((ev, i) => (
                  <div key={i} className="bg-background border border-border p-6 rounded-xl card-hover relative group">
                    <div className="flex justify-between items-start gap-4">
                      <div>
                        <div className="text-[10px] font-bold text-accent tracking-widest uppercase mb-3 inline-block">
                          {ev.evidence_status}
                        </div>
                        <h4 className="text-lg font-bold text-white mb-2 leading-snug">{ev.title}</h4>
                        {ev.doi && (
                          <div className="text-sm text-muted font-mono mb-4">DOI: {ev.doi}</div>
                        )}
                      </div>
                    </div>
                    <div className="pt-4 mt-4 border-t border-border flex justify-between items-center">
                      <div className="text-xs text-muted font-medium">Source Quality: High</div>
                      <a href={ev.url || `https://doi.org/${ev.doi}`} target="_blank" rel="noreferrer" className="inline-flex items-center text-sm font-bold text-white hover:text-accent transition-colors">
                        Read full paper <ExternalLink className="w-4 h-4 ml-1.5" />
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>

        {/* Right Sidebar */}
        <div className="lg:col-span-4 space-y-6">
          
          <div className="bg-surface border border-border rounded-2xl p-6 shadow-lg">
            <h3 className="text-sm font-bold text-muted uppercase tracking-wider mb-6">Compatibility Assessment</h3>
            <div className="space-y-4">
              {Object.entries(rec.component_scores).map(([k, v]) => (
                <div key={k} className="flex items-center justify-between group">
                  <span className="text-sm text-gray-300 capitalize">{k.replace('_', ' ')} Match</span>
                  <div className="flex items-center gap-3 bg-background px-3 py-1.5 rounded-lg border border-border">
                    <span className="text-sm font-mono font-medium text-white">{v}</span>
                    {v > 0.5 ? <CheckCircle2 className="w-4 h-4 text-accent" /> : <AlertTriangle className="w-4 h-4 text-warning" />}
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-6 pt-4 border-t border-border text-center text-xs text-muted">
              Based on MVP heuristic matching logic.
            </div>
          </div>

          {(rec.validation_required || data.evidence_conflicts.length > 0) && (
            <div className="bg-surface border border-warning/30 rounded-2xl p-6 relative overflow-hidden shadow-lg">
              <div className="absolute top-0 left-0 w-1 h-full bg-warning"></div>
              <h3 className="text-sm font-bold text-white uppercase tracking-wider mb-5 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-warning" /> Constraints
              </h3>
              <ul className="space-y-4">
                {rec.validation_required && (
                  <li className="text-sm text-gray-300 bg-background border border-border p-4 rounded-xl">
                    <span className="text-warning font-bold uppercase text-[10px] tracking-wider block mb-1">Strict Requirement</span>
                    Recovered performance can vary significantly with recycled content. Validation required.
                  </li>
                )}
                {data.evidence_conflicts.map((conf, i) => (
                  <li key={i} className="text-sm text-gray-300 bg-background border border-border p-4 rounded-xl">
                    <span className="text-warning font-bold uppercase text-[10px] tracking-wider block mb-1">Evidence Conflict</span>
                    {conf.description}
                  </li>
                ))}
              </ul>
            </div>
          )}

        </div>
      </div>
    </div>
  );
};

// Mock icon for evidence empty state since it's not imported at top
import { FileText } from 'lucide-react';
"""

files["frontend/src/App.tsx"] = """import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppShell } from './components/AppShell';
import { Landing } from './pages/Landing';
import { Onboarding } from './pages/Onboarding';
import { Dashboard } from './pages/Dashboard';
import { Opportunities } from './pages/Opportunities';
import { RecommendationView } from './pages/RecommendationView';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/onboarding" element={<Onboarding />} />
        
        <Route path="/app" element={<AppShell />}>
          <Route index element={<Dashboard />} />
          <Route path="opportunities" element={<Opportunities />} />
          <Route path="recommendation" element={<RecommendationView />} />
          <Route path="evidence" element={<div className="p-8 text-center text-muted">Evidence Library (Coming Soon)</div>} />
        </Route>
        
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
"""

import os
for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("AuraGlow-inspired UI generated successfully.")
