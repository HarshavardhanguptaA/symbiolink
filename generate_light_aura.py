import os

code = {}

code["frontend/src/index.css"] = """@import "tailwindcss";

@theme {
  --color-background: #FFFFFF;
  --color-surface: #F7F9F8;
  --color-surface-hover: #F0F4F2;
  --color-surface-raised: #FFFFFF;
  --color-border: #DDE3E1;
  --color-foreground: #17201D;
  --color-secondary: #5F6B67;
  --color-muted: #89938F;
  
  --color-brand: #006B62;
  --color-brand-light: #EAF7F3;
  --color-accent: #10B981;
  --color-accent-hover: #059669;
  
  --color-warning: #C88A00;
  --color-warning-bg: #FFF7E6;
  --color-danger: #C24141;
  --color-danger-bg: #FFF1F1;
  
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

.card-hover {
  transition: all 0.2s ease-in-out;
}
.card-hover:hover {
  transform: translateY(-2px);
  border-color: var(--color-brand);
  box-shadow: 0 10px 30px -10px rgba(0,0,0,0.05);
}

/* Scrollbar */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: var(--color-background);
}
::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background: var(--color-muted);
}

/* React Flow custom styles */
.react-flow__node {
  border-radius: 8px;
}
.react-flow__pane {
  background-color: var(--color-background);
}
.react-flow__controls {
  box-shadow: none !important;
}
.react-flow__controls-button {
  background-color: var(--color-background) !important;
  border-bottom: 1px solid var(--color-border) !important;
  fill: var(--color-foreground) !important;
}
"""

code["frontend/src/types/index.ts"] = """export interface Profile {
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

export interface Product {
  id: string;
  name: string;
  category: string;
  production_volume: number;
  production_unit: string;
  avg_weight: number;
  selling_value: number;
}

export interface RawMaterial {
  id: string;
  name: string;
  grade: string;
  quantity: number;
  unit: string;
  unit_cost: number;
  source_type: string;
  supplier: string;
}

export interface MaterialMapping {
  id: string;
  product_id: string;
  material_id: string;
  quantity: number;
  percentage: number;
}

export interface WasteStream {
  id: string;
  name: string;
  source_process: string;
  material: string;
  quantity: number;
  physical_form: string;
  processing_status: string;
  processing_operations: string[];
  contamination: string;
  mixed_material: string;
  current_recovery: string;
  current_sale_value: number;
  disposal_cost: number;
  transport_cost: number;
  min_viable_qty?: number;
}

export interface IndustryProfileState {
  company_name: string;
  industry_sector: string;
  company_size: string;
  location: string;
  city: string;
  state: string;
  pin_code: string;
  production_capacity: number;
  production_unit: string;
  products: Product[];
  raw_materials: RawMaterial[];
  mappings: MaterialMapping[];
  waste_streams: WasteStream[];
}
"""

code["frontend/src/context/ProfileContext.tsx"] = """import { createContext, useContext, useState, useEffect } from 'react';
import type { ReactNode } from 'react';
import type { IndustryProfileState } from '../types';

const defaultProfile: IndustryProfileState = {
  company_name: '',
  industry_sector: '',
  company_size: '',
  location: '',
  city: '',
  state: '',
  pin_code: '',
  production_capacity: 0,
  production_unit: 'kg/month',
  products: [],
  raw_materials: [],
  mappings: [],
  waste_streams: []
};

interface ProfileContextType {
  profile: IndustryProfileState;
  updateProfile: (updates: Partial<IndustryProfileState>) => void;
  loadDemo: () => void;
  resetProfile: () => void;
}

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

export const ProfileProvider = ({ children }: { children: ReactNode }) => {
  const [profile, setProfile] = useState<IndustryProfileState>(defaultProfile);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem('symbiolink_profile');
    if (saved) {
      try { setProfile(JSON.parse(saved)); } catch (e) {}
    }
    setLoaded(true);
  }, []);

  useEffect(() => {
    if (loaded) {
      localStorage.setItem('symbiolink_profile', JSON.stringify(profile));
    }
  }, [profile, loaded]);

  const updateProfile = (updates: Partial<IndustryProfileState>) => {
    setProfile(prev => ({ ...prev, ...updates }));
  };

  const loadDemo = () => {
    setProfile({
      company_name: 'Kovai Polymer Systems',
      industry_sector: 'Plastic Manufacturing',
      company_size: 'Small',
      location: 'Coimbatore, Tamil Nadu',
      city: 'Coimbatore',
      state: 'Tamil Nadu',
      pin_code: '641014',
      production_capacity: 15400,
      production_unit: 'kg/month',
      products: [
        { id: 'p1', name: 'Automotive Battery Tray', category: 'Automotive Component', production_volume: 3500, production_unit: 'units/month', avg_weight: 2.4, selling_value: 420 },
        { id: 'p2', name: 'Industrial Storage Crate', category: 'Material Handling', production_volume: 3000, production_unit: 'units/month', avg_weight: 1.6, selling_value: 260 },
        { id: 'p3', name: 'Electrical Enclosure', category: 'Electrical Component', production_volume: 2200, production_unit: 'units/month', avg_weight: 1.0, selling_value: 220 }
      ],
      raw_materials: [
        { id: 'm1', name: 'PP', grade: 'Injection Molding Grade', quantity: 7980, unit: 'kg', unit_cost: 125, source_type: 'Virgin', supplier: 'Demo Polymer Supplier A' },
        { id: 'm2', name: 'HDPE', grade: 'Blow Molding Grade', quantity: 4560, unit: 'kg', unit_cost: 118, source_type: 'Virgin', supplier: 'Demo Polymer Supplier B' },
        { id: 'm3', name: 'ABS', grade: 'General Injection Grade', quantity: 2090, unit: 'kg', unit_cost: 155, source_type: 'Virgin', supplier: 'Demo Polymer Supplier C' },
        { id: 'm4', name: 'Colorants & Additives', grade: 'General', quantity: 770, unit: 'kg', unit_cost: 210, source_type: 'Mixed', supplier: 'Demo Additives Supplier' }
      ],
      mappings: [
        { id: 'map1', product_id: 'p1', material_id: 'm1', quantity: 7980, percentage: 95 },
        { id: 'map2', product_id: 'p1', material_id: 'm4', quantity: 420, percentage: 5 },
        { id: 'map3', product_id: 'p2', material_id: 'm2', quantity: 4560, percentage: 95 },
        { id: 'map4', product_id: 'p2', material_id: 'm4', quantity: 240, percentage: 5 },
        { id: 'map5', product_id: 'p3', material_id: 'm3', quantity: 2090, percentage: 95 },
        { id: 'map6', product_id: 'p3', material_id: 'm4', quantity: 110, percentage: 5 }
      ],
      waste_streams: [
        { id: 'w1', name: 'PP Sprues, Runners and Rejected Parts', source_process: 'Injection Molding', material: 'PP', quantity: 500, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: 'Stored for recovery', current_sale_value: 70, disposal_cost: 0, transport_cost: 0 },
        { id: 'w2', name: 'HDPE Trim and Off-spec Parts', source_process: 'Blow Molding', material: 'HDPE', quantity: 350, physical_form: 'Scrap', processing_status: 'PARTIALLY PROCESSED', processing_operations: ['Sorting', 'Grinding'], contamination: 'Low', mixed_material: 'No', current_recovery: 'Sold to recycler', current_sale_value: 55, disposal_cost: 0, transport_cost: 0 },
        { id: 'w3', name: 'ABS Rejected Housings', source_process: 'Injection Molding', material: 'ABS', quantity: 250, physical_form: 'Parts', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: 'Stored', current_sale_value: 65, disposal_cost: 0, transport_cost: 0 },
        { id: 'w4', name: 'Mixed Packaging Scrap', source_process: 'Packaging', material: 'Mixed', quantity: 150, physical_form: 'Scrap', processing_status: 'PARTIALLY PROCESSED', processing_operations: ['Sorting'], contamination: 'Medium', mixed_material: 'Yes', current_recovery: 'Sold to waste collector', current_sale_value: 12, disposal_cost: 0, transport_cost: 0 }
      ]
    });
  };

  const resetProfile = () => setProfile(defaultProfile);

  if (!loaded) return null;

  return (
    <ProfileContext.Provider value={{ profile, updateProfile, loadDemo, resetProfile }}>
      {children}
    </ProfileContext.Provider>
  );
};

export const useProfile = () => {
  const ctx = useContext(ProfileContext);
  if (!ctx) throw new Error("useProfile must be used within ProfileProvider");
  return ctx;
};
"""

code["frontend/src/components/Sidebar.tsx"] = """import { LayoutDashboard, Factory, Box, Recycle, Lightbulb, FileText, Settings, Layers } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useProfile } from '../context/ProfileContext';

export const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { profile } = useProfile();

  const navItems = [
    { name: 'Dashboard', path: '/app', icon: LayoutDashboard },
    { name: 'Industry Profile', path: '/app/profile', icon: Factory },
    { name: 'Products', path: '/app/products', icon: Box },
    { name: 'Materials', path: '/app/materials', icon: Layers },
    { name: 'Waste Streams', path: '/app/waste', icon: Recycle },
    { name: 'Opportunities', path: '/app/opportunities', icon: Lightbulb },
    { name: 'Evidence', path: '/app/evidence', icon: FileText },
  ];

  return (
    <aside className="w-64 border-r border-border bg-background hidden lg:flex flex-col h-screen fixed top-0 left-0">
      <div className="h-16 flex items-center px-6 border-b border-border">
        <Layers className="w-6 h-6 text-brand mr-3" />
        <span className="font-bold text-lg text-foreground tracking-tight">SymbioLink</span>
      </div>
      
      <div className="flex-1 py-6 px-4 space-y-1 overflow-y-auto">
        <div className="text-[11px] font-bold text-muted uppercase tracking-widest mb-4 px-2">Workspace</div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <button
              key={item.name}
              onClick={() => navigate(item.path)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
                isActive ? 'bg-brand-light text-brand' : 'text-secondary hover:bg-surface hover:text-foreground'
              }`}
            >
              <Icon className="w-4 h-4" />
              {item.name}
            </button>
          );
        })}
      </div>

      <div className="p-4 border-t border-border">
        <button className="w-full flex items-center gap-3 px-3 py-2.5 rounded-md text-sm font-medium text-secondary hover:bg-surface hover:text-foreground transition-colors">
          <Settings className="w-4 h-4" />
          Settings
        </button>
        <div className="mt-4 px-3 py-3 bg-surface rounded-md border border-border">
          <div className="text-xs text-muted mb-1 font-medium">Current Profile</div>
          <div className="text-sm font-bold text-foreground truncate">{profile.company_name || 'No Profile'}</div>
          <div className="text-[11px] text-accent mt-1 flex items-center gap-1.5 font-bold uppercase tracking-wide">
            <span className="w-1.5 h-1.5 rounded-full bg-accent"></span> Active Pilot
          </div>
        </div>
      </div>
    </aside>
  );
};
"""

code["frontend/src/components/AppShell.tsx"] = """import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';

export const AppShell = () => {
  return (
    <div className="min-h-screen bg-surface text-foreground font-sans">
      <Sidebar />
      <div className="lg:ml-64 flex flex-col min-h-screen">
        <header className="h-16 border-b border-border bg-background sticky top-0 z-40 flex items-center justify-between px-8 lg:hidden">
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

code["frontend/src/pages/Landing.tsx"] = """import { ArrowRight, Layers } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const Landing = () => {
  const navigate = useNavigate();

  const stages = [
    { num: '01', title: 'Industry Profile', desc: 'Map your products, materials, processes and waste streams.' },
    { num: '02', title: 'Material System', desc: 'Understand what enters, changes and leaves your manufacturing system.' },
    { num: '03', title: 'Opportunity Analysis', desc: 'Evaluate potential transformation pathways.' },
    { num: '04', title: 'Scientific Evidence', desc: 'Connect pathways to available evidence.' },
    { num: '05', title: 'Decision Support', desc: 'Review opportunities with constraints and validation requirements.' },
  ];

  return (
    <div className="min-h-screen bg-background flex flex-col font-sans">
      <header className="h-20 border-b border-border flex items-center justify-between px-8 max-w-[1400px] w-full mx-auto">
        <div className="flex items-center gap-3">
          <Layers className="w-7 h-7 text-brand" />
          <span className="font-bold text-xl tracking-tight text-foreground">SymbioLink</span>
        </div>
        <div className="flex items-center gap-8">
          <button className="text-sm font-medium text-secondary hover:text-foreground transition-colors">How it works</button>
          <button className="text-sm font-medium text-secondary hover:text-foreground transition-colors">Platform</button>
          <button onClick={() => navigate('/onboarding')} className="bg-brand text-white px-5 py-2.5 rounded-md text-sm font-bold hover:bg-brand/90 transition-colors">
            Get Started
          </button>
        </div>
      </header>

      <main className="flex-1 flex flex-col items-center pt-24 px-6 max-w-[1400px] mx-auto w-full">
        <div className="text-center max-w-4xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-8 duration-1000">
          <div className="inline-flex items-center text-[11px] font-bold text-brand tracking-widest uppercase mb-4">
            INDUSTRIAL SYMBIOSIS INTELLIGENCE
          </div>
          
          <h1 className="text-5xl md:text-[64px] font-bold tracking-tight text-foreground leading-[1.1]">
            Turn industrial waste <br className="hidden md:block" />
            <span className="text-brand">into material opportunities.</span>
          </h1>
          
          <p className="text-lg text-secondary max-w-2xl mx-auto leading-relaxed mt-6">
            SymbioLink connects manufacturing context with material knowledge, transformation pathways, potential applications and scientific evidence.
          </p>
          
          <div className="pt-8 flex flex-col sm:flex-row items-center justify-center gap-6">
            <button onClick={() => navigate('/onboarding')} className="w-full sm:w-auto px-8 py-3.5 bg-brand hover:bg-brand/90 text-white font-bold rounded-md transition-all flex items-center justify-center gap-2 text-base">
              Register Your Industry <ArrowRight className="w-5 h-5" />
            </button>
            <button onClick={() => navigate('/app')} className="text-brand font-bold text-base hover:underline transition-all">
              Explore the platform
            </button>
          </div>
        </div>

        <div className="w-full mt-32 animate-in fade-in duration-1000 delay-500 max-w-[1200px] text-left">
          <h3 className="text-[13px] font-bold text-foreground uppercase tracking-widest mb-12">HOW SYMBIOLINK WORKS</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-5 gap-8">
            {stages.map((st, i) => (
              <div key={i} className="flex flex-col border-t border-border pt-4">
                <div className="text-2xl font-bold text-brand mb-2">{st.num}</div>
                <div className="text-base font-bold text-foreground mb-2">{st.title}</div>
                <div className="text-sm text-secondary leading-relaxed">{st.desc}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="w-full mt-32 mb-20 animate-in fade-in duration-1000 delay-700 max-w-[1200px] text-center border border-border p-12 bg-surface rounded-xl">
           <div className="flex flex-col md:flex-row items-center justify-center gap-4 text-sm font-bold text-secondary uppercase tracking-widest">
              <span>RAW MATERIALS</span> <ArrowRight className="w-4 h-4 text-border" />
              <span>MANUFACTURING</span> <ArrowRight className="w-4 h-4 text-border" />
              <span>PRODUCTS</span> <ArrowRight className="w-4 h-4 text-border" />
              <span>WASTE STREAMS</span> <ArrowRight className="w-4 h-4 text-brand" />
              <span className="text-brand">POTENTIAL PATHWAYS</span>
           </div>
        </div>
      </main>
    </div>
  );
};
"""

code["frontend/src/pages/Onboarding.tsx"] = """import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, CheckCircle2, AlertTriangle, Plus, Trash2 } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();
  const { profile, updateProfile, loadDemo } = useProfile();
  const [warnings, setWarnings] = useState<string[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  const handleNext = () => {
    if (currentStep === 1) {
      if (!profile.company_name || !profile.industry_sector || !profile.location) {
        alert("Company Name, Industry Sector, and Location are required.");
        return;
      }
    }
    setCurrentStep(s => s + 1);
  };

  const runReviewValidation = () => {
    const errs = [];
    const warns = [];
    if (!profile.company_name || !profile.industry_sector || !profile.location) errs.push("Industry details incomplete.");
    if (profile.raw_materials.length === 0) errs.push("No waste stream defined");
    if (profile.products.some(p => !p.production_volume)) warns.push("Product missing production volume");
    if (profile.waste_streams.some(w => !w.processing_status)) warns.push("Waste stream missing processing status");
    
    profile.products.forEach(p => {
      const pMaps = profile.mappings.filter(m => m.product_id === p.id);
      const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
      if (pMaps.length > 0 && totalPct !== 100) warns.push(`Product ${p.name} material mapping totals ${totalPct}%`);
    });

    setErrors(errs);
    setWarnings(warns);
  };

  const steps = [
    { id: 1, title: 'Industry' },
    { id: 2, title: 'Products' },
    { id: 3, title: 'Materials' },
    { id: 4, title: 'Mapping' },
    { id: 5, title: 'Waste' },
    { id: 6, title: 'Review' },
  ];

  const renderStep = () => {
    if (currentStep === 1) return (
      <div className="space-y-8">
        <div className="flex justify-between items-start border-b border-border pb-6">
          <div>
            <h2 className="text-3xl font-bold text-foreground mb-2">Tell us about your industry</h2>
            <p className="text-secondary text-sm">Start by defining the facility we will be mapping.</p>
          </div>
          <button onClick={loadDemo} className="text-xs bg-surface border border-border px-3 py-1.5 rounded text-foreground font-medium hover:bg-border transition-colors">Load Demo Industry</button>
        </div>
        
        <div className="space-y-6 max-w-2xl">
          <div className="grid grid-cols-2 gap-6">
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Company Name *</label>
              <input type="text" value={profile.company_name} onChange={e => updateProfile({ company_name: e.target.value })} className="w-full bg-white border border-border text-foreground rounded-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
            </div>
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Industry Sector *</label>
              <select value={profile.industry_sector} onChange={e => updateProfile({ industry_sector: e.target.value })} className="w-full bg-white border border-border text-foreground rounded-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none">
                <option value="">Select...</option>
                <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                <option value="Textile Processing">Textile Processing</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-6">
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Company Size</label>
              <select value={profile.company_size} onChange={e => updateProfile({ company_size: e.target.value })} className="w-full bg-white border border-border text-foreground rounded-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none">
                <option value="">Select...</option>
                <option>Micro</option><option>Small</option><option>Medium</option><option>Large</option>
              </select>
            </div>
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Location *</label>
              <input type="text" value={profile.location} onChange={e => updateProfile({ location: e.target.value })} className="w-full bg-white border border-border text-foreground rounded-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-6">
             <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Monthly Prod Capacity</label>
              <div className="flex">
                <input type="number" value={profile.production_capacity || ''} onChange={e => updateProfile({ production_capacity: Number(e.target.value) })} className="w-full bg-white border border-border border-r-0 text-foreground rounded-l-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
                <span className="bg-surface border border-border rounded-r-md px-3 flex items-center text-xs text-secondary font-medium">kg/mo</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
    if (currentStep === 2) return (
      <div className="space-y-8">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">What do you manufacture?</h2>
           <div className="flex gap-4 text-sm font-medium">
             <span className="text-secondary">PRODUCTS: <span className="text-foreground">{profile.products.length}</span></span>
             <span className="text-secondary">TOTAL PRODUCTION: <span className="text-foreground">{profile.products.reduce((a,b)=>a+(b.production_volume||0),0)} units/month</span></span>
           </div>
        </div>
        <div className="space-y-4 max-w-4xl">
          {profile.products.map(prod => (
             <div key={prod.id} className="bg-white border border-border rounded-md p-5 flex gap-4 items-center">
                <input className="bg-white border border-border rounded p-2 text-sm text-foreground flex-1" value={prod.name} placeholder="Product Name" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, name: e.target.value} : p) })} />
                <input className="bg-white border border-border rounded p-2 text-sm text-foreground flex-1" value={prod.category} placeholder="Category" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, category: e.target.value} : p) })} />
                <input type="number" className="bg-white border border-border rounded p-2 text-sm text-foreground w-28" value={prod.production_volume || ''} placeholder="Vol" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, production_volume: Number(e.target.value)} : p) })} />
                <button onClick={() => updateProfile({ products: profile.products.filter(p => p.id !== prod.id) })} className="text-danger hover:text-red-700 font-medium text-xs px-2">Delete</button>
             </div>
          ))}
          <button onClick={() => updateProfile({ products: [...profile.products, { id: Date.now().toString(), name: '', category: '', production_volume: 0, production_unit: 'units', avg_weight: 0, selling_value: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Product
          </button>
        </div>
      </div>
    );
    if (currentStep === 3) return (
      <div className="space-y-8">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">What enters your factory?</h2>
        </div>
        <div className="space-y-4 max-w-4xl">
          {profile.raw_materials.map(mat => (
             <div key={mat.id} className="bg-white border border-border rounded-md p-5 flex gap-4 items-center">
                <input className="bg-white border border-border rounded p-2 text-sm text-foreground flex-1" value={mat.name} placeholder="Material Name" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, name: e.target.value} : p) })} />
                <input className="bg-white border border-border rounded p-2 text-sm text-foreground flex-1" value={mat.grade} placeholder="Grade" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, grade: e.target.value} : p) })} />
                <input type="number" className="bg-white border border-border rounded p-2 text-sm text-foreground w-28" value={mat.quantity || ''} placeholder="Qty" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, quantity: Number(e.target.value)} : p) })} />
                <select className="bg-white border border-border rounded p-2 text-sm text-foreground w-32" value={mat.source_type} onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, source_type: e.target.value} : p) })}>
                  <option value="Virgin">Virgin</option>
                  <option value="Recycled">Recycled</option>
                  <option value="Mixed">Mixed</option>
                </select>
                <button onClick={() => updateProfile({ raw_materials: profile.raw_materials.filter(p => p.id !== mat.id) })} className="text-danger hover:text-red-700 font-medium text-xs px-2">Delete</button>
             </div>
          ))}
          <button onClick={() => updateProfile({ raw_materials: [...profile.raw_materials, { id: Date.now().toString(), name: '', grade: '', quantity: 0, unit: 'kg', unit_cost: 0, source_type: 'Virgin', supplier: '' }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Raw Material
          </button>
        </div>
      </div>
    );
    if (currentStep === 4) return (
      <div className="space-y-8">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">How do your materials become products?</h2>
        </div>
        <div className="space-y-8 max-w-4xl">
          {profile.products.map(prod => {
            const pMaps = profile.mappings.filter(m => m.product_id === prod.id);
            const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
            return (
            <div key={prod.id} className="bg-white border border-border rounded-md p-6">
              <div className="flex justify-between items-center mb-6">
                 <div>
                   <h4 className="font-bold text-foreground text-lg">{prod.name || 'Unnamed Product'}</h4>
                   <div className="text-xs text-secondary font-medium">PRODUCT</div>
                 </div>
                 {pMaps.length > 0 && totalPct !== 100 && (
                   <span className="text-xs bg-warning-bg text-warning border border-warning px-2 py-1 rounded font-bold">Total ≠ 100%</span>
                 )}
              </div>
              <div className="space-y-3">
                {pMaps.map(map => {
                  const mat = profile.raw_materials.find(r => r.id === map.material_id);
                  return (
                    <div key={map.id} className="flex gap-4 items-center bg-surface border border-border p-3 rounded">
                      <span className="text-sm font-bold text-foreground w-48 truncate">{mat?.name}</span>
                      <div className="flex-1 flex gap-2">
                        <input type="number" className="bg-white border border-border rounded p-1.5 text-sm text-foreground w-20" value={map.quantity} onChange={(e) => updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, quantity: Number(e.target.value)} : m) })}/> <span className="text-xs text-secondary mt-2">kg/mo</span>
                        <input type="number" className="bg-white border border-border rounded p-1.5 text-sm text-foreground w-16 ml-4" value={map.percentage} onChange={(e) => updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, percentage: Number(e.target.value)} : m) })}/> <span className="text-xs text-secondary mt-2">%</span>
                      </div>
                      <button onClick={() => updateProfile({ mappings: profile.mappings.filter(m => m.id !== map.id) })} className="text-danger hover:text-red-700 font-medium text-xs">Remove</button>
                    </div>
                  )
                })}
              </div>
              <div className="flex gap-3 mt-4 items-center">
                <select id={`sel-${prod.id}`} className="bg-white border border-border rounded p-2 text-sm text-foreground w-64 outline-none focus:border-brand">
                  <option value="">Select Material...</option>
                  {profile.raw_materials.map(rm => <option key={rm.id} value={rm.id}>{rm.name}</option>)}
                </select>
                <button onClick={() => {
                  const sel = document.getElementById(`sel-${prod.id}`) as HTMLSelectElement;
                  if (sel.value) {
                    updateProfile({ mappings: [...profile.mappings, { id: Date.now().toString(), product_id: prod.id, material_id: sel.value, quantity: 0, percentage: 0 }] });
                    sel.value = '';
                  }
                }} className="bg-brand text-white font-bold px-4 py-2 rounded text-sm hover:bg-brand/90 transition-colors">+ Add Material</button>
              </div>
            </div>
            )
          })}
          {profile.products.length === 0 && <div className="text-secondary text-sm">Add products first to map them.</div>}
        </div>
      </div>
    );
    if (currentStep === 5) return (
      <div className="space-y-8">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">What leaves your process?</h2>
        </div>
        <div className="space-y-6 max-w-4xl">
          {profile.waste_streams.map(ws => (
            <div key={ws.id} className="bg-white border border-border rounded-md p-6">
              <div className="flex gap-4 items-center mb-6">
                <input className="bg-white border border-border rounded p-2 text-base font-bold text-foreground flex-1" value={ws.name} placeholder="Waste Stream Name" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, name: e.target.value} : p) })} />
                <button onClick={() => updateProfile({ waste_streams: profile.waste_streams.filter(p => p.id !== ws.id) })} className="text-danger hover:text-red-700 font-medium text-xs border border-danger/30 px-3 py-2 rounded">Delete</button>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Source Process</label>
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground" value={ws.source_process} placeholder="e.g. Injection Molding" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, source_process: e.target.value} : p) })} />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Material</label>
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground" value={ws.material} placeholder="e.g. PP" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, material: e.target.value} : p) })} />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Quantity</label>
                  <div className="flex">
                    <input type="number" className="w-full bg-white border border-border border-r-0 rounded-l p-2 text-sm text-foreground" value={ws.quantity || ''} onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, quantity: Number(e.target.value)} : p) })} />
                    <span className="bg-surface border border-border rounded-r px-2 flex items-center text-xs text-secondary">kg</span>
                  </div>
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Status</label>
                  <select className="w-full bg-white border border-border rounded p-2 text-[12px] font-bold text-foreground" value={ws.processing_status} onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, processing_status: e.target.value} : p) })}>
                    <option value="UNPROCESSED">UNPROCESSED</option>
                    <option value="PARTIALLY PROCESSED">PARTIALLY PROCESSED</option>
                    <option value="PROCESSED">PROCESSED</option>
                  </select>
                </div>
              </div>
            </div>
          ))}
          <button onClick={() => updateProfile({ waste_streams: [...profile.waste_streams, { id: Date.now().toString(), name: '', source_process: '', material: '', quantity: 0, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '', current_sale_value: 0, disposal_cost: 0, transport_cost: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Waste Stream
          </button>
        </div>
      </div>
    );
    if (currentStep === 6) {
      if (errors.length === 0 && warnings.length === 0) runReviewValidation();
      return (
      <div className="space-y-8">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">Review your industry profile</h2>
        </div>
        
        <div className="mb-8">
          <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-3">PROFILE READINESS</div>
          {errors.length > 0 ? (
            <div className="bg-danger-bg border border-danger/30 p-4 rounded-md text-danger font-bold flex items-center gap-2">Needs Attention</div>
          ) : warnings.length > 0 ? (
            <div className="bg-warning-bg border border-warning/30 p-4 rounded-md text-warning font-bold flex items-center gap-2">Ready (with warnings)</div>
          ) : (
            <div className="bg-brand-light border border-brand/30 p-4 rounded-md text-brand font-bold flex items-center gap-2"><CheckCircle2 className="w-5 h-5"/> Ready</div>
          )}
        </div>

        <div className="space-y-3 mb-8">
          {errors.length === 0 && <div className="text-sm font-medium text-foreground flex items-center gap-2"><span className="text-accent">✓</span> Industry details complete</div>}
          {errors.map((e,i) => <div key={i} className="text-sm font-medium text-foreground flex items-center gap-2"><span className="text-danger">✕</span> {e}</div>)}
          {warnings.map((e,i) => <div key={i} className="text-sm font-medium text-foreground flex items-center gap-2"><span className="text-warning">⚠</span> {e}</div>)}
        </div>

        <div className="space-y-4 max-w-2xl">
          <div className="bg-white border border-border p-5 rounded-md flex justify-between items-center">
            <div><span className="font-bold text-foreground">Industry</span> <div className="text-sm text-secondary">{profile.company_name} - {profile.industry_sector}</div></div>
            <button onClick={() => setCurrentStep(1)} className="text-brand text-sm font-bold hover:underline">Edit</button>
          </div>
          <div className="bg-white border border-border p-5 rounded-md flex justify-between items-center">
            <div><span className="font-bold text-foreground">Products</span> <div className="text-sm text-secondary">{profile.products.length} registered items</div></div>
            <button onClick={() => setCurrentStep(2)} className="text-brand text-sm font-bold hover:underline">Edit</button>
          </div>
          <div className="bg-white border border-border p-5 rounded-md flex justify-between items-center">
            <div><span className="font-bold text-foreground">Materials</span> <div className="text-sm text-secondary">{profile.raw_materials.length} raw inputs mapped</div></div>
            <button onClick={() => setCurrentStep(3)} className="text-brand text-sm font-bold hover:underline">Edit</button>
          </div>
          <div className="bg-white border border-border p-5 rounded-md flex justify-between items-center">
            <div><span className="font-bold text-foreground">Waste Streams</span> <div className="text-sm text-secondary">{profile.waste_streams.length} streams identified</div></div>
            <button onClick={() => setCurrentStep(5)} className="text-brand text-sm font-bold hover:underline">Edit</button>
          </div>
        </div>
      </div>
    )};
  };

  return (
    <div className="min-h-screen bg-background flex flex-col font-sans">
      <header className="h-16 border-b border-border flex items-center px-8">
        <span className="font-bold text-lg text-foreground tracking-tight">SymbioLink Setup</span>
      </header>

      <div className="border-b border-border bg-surface px-8 py-4">
        <div className="max-w-[1200px] mx-auto flex gap-4 overflow-x-auto">
          {steps.map((step) => (
             <div key={step.id} className="flex items-center gap-2">
                <div className={`text-[11px] font-bold uppercase tracking-widest ${currentStep === step.id ? 'text-brand' : 'text-muted'}`}>{step.id < 10 ? `0${step.id}` : step.id} {step.title}</div>
                {step.id !== 6 && <div className="w-8 h-px bg-border mx-2"></div>}
             </div>
          ))}
        </div>
      </div>

      <div className="flex-1 max-w-[1200px] w-full mx-auto p-8 lg:p-12 mt-4">
        <div className="flex flex-col h-full">
          <div className="flex-1">
            {renderStep()}
          </div>
          
          <div className="mt-16 pt-6 border-t border-border flex justify-between items-center max-w-4xl">
            {currentStep > 1 ? (
              <button onClick={() => setCurrentStep(s => s - 1)} className="px-6 py-2.5 text-secondary hover:text-foreground transition-colors text-sm font-bold flex items-center">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back
              </button>
            ) : <div></div>}
            
            {currentStep < 6 ? (
              <button onClick={handleNext} className="px-8 py-3 bg-brand text-white hover:bg-brand/90 transition-colors rounded-md text-sm font-bold flex items-center">
                Continue <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            ) : (
              <button disabled={errors.length > 0} onClick={() => navigate('/app')} className="px-8 py-3 bg-brand text-white hover:bg-brand/90 transition-colors rounded-md text-sm font-bold flex items-center disabled:opacity-50">
                Create Industry Profile <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/Dashboard.tsx"] = """import { useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Dashboard = () => {
  const navigate = useNavigate();
  const { profile } = useProfile();

  const totalProd = profile.products.reduce((acc, p) => acc + (p.production_volume || 0), 0);
  const totalMat = profile.raw_materials.reduce((acc, m) => acc + (m.quantity || 0), 0);
  const totalWaste = profile.waste_streams.reduce((acc, w) => acc + (w.quantity || 0), 0);

  if (!profile.company_name) {
    return (
      <div className="flex flex-col items-center justify-center py-32 text-center bg-white border border-border rounded-xl">
        <h2 className="text-2xl font-bold text-foreground mb-4">No Profile Active</h2>
        <p className="text-secondary mb-6">Register your industry to see dashboard metrics.</p>
        <button onClick={() => navigate('/onboarding')} className="bg-brand text-white px-6 py-2.5 rounded font-bold hover:bg-brand/90">Register Industry</button>
      </div>
    );
  }

  return (
    <div className="space-y-10 animate-in fade-in duration-500">
      <div>
        <h1 className="text-4xl font-bold text-foreground tracking-tight">{profile.company_name}</h1>
        <p className="text-secondary mt-2 text-sm font-medium">{profile.location} · Your material system</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white border border-border p-6 rounded-md">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Products</div>
           <div className="text-3xl font-bold text-foreground">{profile.products.length}</div>
        </div>
        <div className="bg-white border border-border p-6 rounded-md">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Materials</div>
           <div className="text-3xl font-bold text-foreground">{profile.raw_materials.length}</div>
        </div>
        <div className="bg-white border border-border p-6 rounded-md">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Waste Streams</div>
           <div className="text-3xl font-bold text-foreground">{profile.waste_streams.length}</div>
        </div>
        <div className="bg-white border border-border p-6 rounded-md border-l-4 border-l-warning shadow-sm">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Waste Generated</div>
           <div className="flex items-baseline gap-2">
             <span className="text-3xl font-bold text-foreground">{totalWaste}</span>
             <span className="text-sm font-bold text-secondary">kg/month</span>
           </div>
        </div>
      </div>

      <div className="bg-white border border-border rounded-xl p-10 mt-12">
        <h2 className="text-xl font-bold text-foreground mb-12">MATERIAL SYSTEM</h2>
        
        <div className="flex flex-col md:flex-row justify-between items-center gap-6 relative">
          <div className="hidden md:block absolute top-1/2 left-0 w-full h-px bg-border -z-10 -translate-y-1/2"></div>
          
          <div className="bg-surface border border-border p-8 rounded-md flex flex-col w-full text-center">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">RAW MATERIALS</div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.raw_materials.length} materials</div>
             <div className="text-sm font-bold text-brand">{totalMat} kg/month</div>
          </div>
          
          <div className="bg-surface border border-border p-8 rounded-md flex flex-col w-full text-center">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">MANUFACTURING</div>
             <div className="text-2xl font-bold text-foreground mb-1">{new Set(profile.waste_streams.map(w => w.source_process)).size || 1} processes</div>
             <div className="text-sm font-medium text-muted">active mapping</div>
          </div>
          
          <div className="bg-surface border border-border p-8 rounded-md flex flex-col w-full text-center">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">PRODUCTS</div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.products.length} products</div>
             <div className="text-sm font-bold text-secondary">{totalProd} units/month</div>
          </div>
          
          <div onClick={() => navigate('/app/opportunities')} className="bg-white border border-border p-8 rounded-md flex flex-col w-full text-center card-hover cursor-pointer relative overflow-hidden">
             <div className="absolute top-0 left-0 w-full h-1 bg-brand"></div>
             <div className="text-[11px] font-bold text-brand uppercase tracking-widest mb-4 flex justify-center items-center gap-1">WASTE <ArrowRight className="w-3 h-3"/></div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.waste_streams.length} streams</div>
             <div className="text-sm font-bold text-warning">{totalWaste} kg/month</div>
          </div>
        </div>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/Opportunities.tsx"] = """import { useNavigate } from 'react-router-dom';
import { ArrowRight, Factory, Box } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Opportunities = () => {
  const navigate = useNavigate();
  const { profile } = useProfile();

  if (profile.waste_streams.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-32 text-center bg-white border border-border rounded-xl">
        <h2 className="text-2xl font-bold text-foreground mb-4">No waste streams yet</h2>
        <p className="text-secondary mb-6">Add a waste stream to begin opportunity analysis.</p>
        <button onClick={() => navigate('/app/waste')} className="bg-brand text-white px-6 py-2.5 rounded font-bold">Manage Waste Streams</button>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Industrial Opportunities</h1>
        <p className="text-secondary mt-1">Explore evidence-backed pathways for your material streams.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {profile.waste_streams.map(ws => {
          const runAnalysis = () => {
             navigate('/app/recommendation', { state: { profile: {
               industry: profile.industry_sector,
               process: ws.source_process,
               material: ws.material,
               waste_type: ws.name,
               quantity_kg_month: ws.quantity,
               location: profile.location
             } } });
          };
          return (
            <div key={ws.id} className="bg-white border border-border rounded-md overflow-hidden card-hover group flex flex-col">
              <div className="p-6 border-b border-border bg-surface flex justify-between items-start">
                <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">WASTE STREAM</div>
                <div className="bg-white px-3 py-1.5 rounded border border-border text-xs font-bold text-foreground">
                  {ws.quantity} kg/month
                </div>
              </div>
              
              <div className="p-6 space-y-6 flex-1">
                <h2 className="text-xl font-bold text-foreground">{ws.name}</h2>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-[11px] text-secondary font-bold uppercase tracking-wider mb-1">Process</div>
                    <div className="text-sm text-foreground font-medium flex items-center gap-1.5"><Factory className="w-3 h-3 text-muted" /> {ws.source_process}</div>
                  </div>
                  <div>
                    <div className="text-[11px] text-secondary font-bold uppercase tracking-wider mb-1">Material</div>
                    <div className="text-sm text-foreground font-medium flex items-center gap-1.5"><Box className="w-3 h-3 text-muted" /> {ws.material}</div>
                  </div>
                  <div className="col-span-2">
                    <div className="text-[11px] text-secondary font-bold uppercase tracking-wider mb-1">Status</div>
                    <div className="text-sm font-bold text-foreground">{ws.processing_status}</div>
                  </div>
                </div>
              </div>
              <div className="p-6 pt-0">
                <button onClick={runAnalysis} className="w-full py-3 bg-brand text-white font-bold rounded-md flex items-center justify-center gap-2 hover:bg-brand/90 transition-colors">
                  Analyze Pathway <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/RecommendationView.tsx"] = """import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ExternalLink, CheckCircle2, AlertCircle, AlertTriangle } from 'lucide-react';
import { analyzeWaste } from '../services/api';
import type { Profile, ApiResponse } from '../types';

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
          setError({ status: 404, message: "No viable pathway identified." });
        } else if (err.response?.status === 422) {
          setError({ status: 422, message: "Validation error: invalid input context." });
        } else {
          setError({ status: 500, message: "System error: unable to reach pathway analysis service." });
        }
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [profile, navigate]);

  if (loading) return <div className="py-32 text-center text-secondary font-bold text-lg">Analyzing industrial context...</div>;
  if (error) return (
     <div className="bg-white border border-border p-12 text-center rounded-xl max-w-2xl mx-auto mt-20">
       <div className="text-2xl font-bold text-foreground mb-4">{error.status === 404 ? 'No viable pathway identified' : 'Analysis Error'}</div>
       <p className="text-secondary">{error.message}</p>
       <button onClick={() => navigate('/app/opportunities')} className="mt-8 bg-surface border border-border px-6 py-2 rounded text-foreground font-bold hover:bg-border transition-colors">Back</button>
     </div>
  );
  if (!data || !profile) return null;

  const rec = data.recommendations[0];

  return (
    <div className="space-y-8 animate-in fade-in duration-700 pb-20 max-w-[1200px] mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-foreground mb-2">Opportunity Analysis</h1>
        <div className="text-sm font-bold text-secondary">
          {profile.material} · {profile.process} · {profile.waste_type}
        </div>
      </div>

      {/* Hero */}
      <div className="bg-white border border-border rounded-xl p-10 flex flex-col md:flex-row justify-between items-start gap-10">
          <div className="flex-1">
            <div className="text-[11px] font-bold text-brand tracking-widest uppercase mb-4">
              RECOMMENDED PATHWAY
            </div>
            <h2 className="text-4xl font-bold text-foreground mb-8">{rec.output_material}</h2>
            
            <div className="space-y-6 max-w-xl">
              <div>
                 <div className="text-[11px] text-secondary uppercase tracking-widest font-bold mb-1">Transformation</div>
                 <div className="text-lg font-medium text-foreground">Mechanical re-extrusion / blending with virgin PP</div>
              </div>
              <div className="h-px bg-border w-full"></div>
              <div>
                 <div className="text-[11px] text-secondary uppercase tracking-widest font-bold mb-3">Potential Applications</div>
                 <div className="space-y-2">
                   {rec.applications.map(app => (
                      <div key={app.application_id} className="text-sm text-foreground font-medium bg-surface px-4 py-2 rounded-md border border-border">
                        {app.category}: {app.description}
                      </div>
                   ))}
                 </div>
              </div>
            </div>
          </div>
          
          <div className="flex flex-col items-center bg-brand-light border border-brand/20 p-8 rounded-xl shrink-0 w-64">
            <span className="text-6xl font-bold text-brand">{rec.total_score}</span>
            <span className="text-[10px] text-brand uppercase tracking-widest font-bold mt-4 text-center">MVP heuristic<br/>compatibility assessment</span>
          </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 pt-4">
        <div className="lg:col-span-8 space-y-8">
          
          <section className="bg-white border border-border rounded-xl p-8">
            <h3 className="text-xl font-bold text-foreground mb-8">Scientific Evidence</h3>
            {rec.research_evidence.length === 0 ? (
              <div className="bg-surface border border-border p-10 rounded-md text-center">
                <p className="text-secondary font-medium">No evidence records are currently available.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {rec.research_evidence.map((ev, i) => (
                  <div key={i} className="bg-white border border-border p-6 rounded-md">
                    <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-3 inline-block bg-brand-light px-2 py-1 rounded">
                      {ev.evidence_status}
                    </div>
                    <h4 className="text-base font-bold text-foreground mb-2">{ev.title}</h4>
                    {ev.doi && (
                      <div className="text-xs text-secondary font-mono mb-4">DOI: {ev.doi}</div>
                    )}
                    <a href={ev.url || `https://doi.org/${ev.doi}`} target="_blank" rel="noreferrer" className="inline-flex items-center text-sm font-bold text-brand hover:underline transition-all mt-2">
                      View source <ExternalLink className="w-4 h-4 ml-1.5" />
                    </a>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>

        <div className="lg:col-span-4 space-y-6">
          <div className="bg-white border border-border rounded-xl p-6">
            <h3 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-6">Compatibility Assessment</h3>
            <div className="space-y-4">
              {Object.entries(rec.component_scores).map(([k, v]) => (
                <div key={k} className="flex items-center justify-between border-b border-border pb-3 last:border-0 last:pb-0">
                  <span className="text-sm text-foreground font-medium capitalize">{k.replace('_', ' ')}</span>
                  <div className="flex items-center gap-2 bg-surface px-2 py-1 rounded border border-border">
                    <span className="text-xs font-bold text-foreground">{v}</span>
                    {v > 0.5 ? <CheckCircle2 className="w-3.5 h-3.5 text-accent" /> : <AlertTriangle className="w-3.5 h-3.5 text-warning" />}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {(rec.validation_required || data.evidence_conflicts.length > 0) && (
            <div className="bg-warning-bg border border-warning/30 rounded-xl p-6 relative overflow-hidden">
              <div className="absolute top-0 left-0 w-1 h-full bg-warning"></div>
              <h3 className="text-[11px] font-bold text-warning uppercase tracking-widest mb-4 flex items-center gap-2">
                <AlertCircle className="w-4 h-4" /> Constraints & Validation
              </h3>
              <ul className="space-y-4">
                {rec.validation_required && (
                  <li className="text-sm text-foreground font-medium">
                    Recovered performance can vary significantly with recycled content. Validation required.
                  </li>
                )}
                {data.evidence_conflicts.map((conf, i) => (
                  <li key={i} className="text-sm text-foreground font-medium">
                    <span className="font-bold">Conflict:</span> {conf.description}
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
"""

code["frontend/src/pages/Evidence.tsx"] = """import { ExternalLink, Search, Filter } from 'lucide-react';

export const Evidence = () => {
  const records = [
    { title: "Analysis of Impact and Tensile Properties of Recycled Polypropylene", material: "PP", doi: "10.5923/j.ijme.20170706.03", status: "PEER-REVIEWED", source: "Journal of Mechanical Engineering" },
    { title: "Blending Recycled High-Density Polyethylene HDPE (rHDPE) with Virgin (vHDPE) as an Effective Approach to Improve the Mechanical Properties", material: "HDPE", doi: "10.3390/recycling8010002", status: "PEER-REVIEWED", source: "Recycling" }
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-[1000px]">
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Scientific Evidence</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Scientific evidence records supporting transformation pathways.</p>
      </div>

      <div className="flex gap-4 mb-6">
         <div className="flex-1 bg-white border border-border rounded-md px-4 flex items-center gap-2">
           <Search className="w-4 h-4 text-muted" />
           <input placeholder="Search evidence..." className="w-full py-2.5 text-sm outline-none bg-transparent" />
         </div>
         <button className="bg-white border border-border px-4 py-2.5 rounded-md text-sm font-bold flex items-center gap-2 text-foreground hover:bg-surface transition-colors">
           <Filter className="w-4 h-4" /> Filters
         </button>
      </div>

      <div className="grid gap-6">
        {records.map((r, i) => (
          <div key={i} className="bg-white border border-border p-8 rounded-xl flex flex-col md:flex-row justify-between items-start md:items-center gap-6 card-hover">
            <div className="flex-1">
               <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-3 inline-block px-2 py-1 bg-brand-light rounded">
                 {r.status}
               </div>
               <h3 className="text-lg font-bold text-foreground mb-2 leading-snug">{r.title}</h3>
               <div className="flex items-center gap-6 text-xs text-secondary font-medium mt-4">
                 <span><span className="font-bold text-foreground">Material:</span> {r.material}</span>
                 <span className="font-mono"><span className="font-bold text-foreground font-sans">DOI:</span> {r.doi}</span>
               </div>
            </div>
            <a href={`https://doi.org/${r.doi}`} target="_blank" rel="noreferrer" className="flex items-center gap-2 border-b-2 border-brand pb-1 text-sm text-brand font-bold hover:text-brand-light transition-all shrink-0 uppercase tracking-widest">
               Read Source <ExternalLink className="w-4 h-4" />
            </a>
          </div>
        ))}
      </div>
    </div>
  );
};
"""

code["frontend/tailwind.config.js"] = """/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
"""

import os
for filepath, content in code.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Light AuraGlow-inspired UI generated successfully.")
