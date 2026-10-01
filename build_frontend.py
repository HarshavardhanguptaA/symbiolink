import os

code = {}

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

// New Types for Local State Management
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

code["frontend/src/context/ProfileContext.tsx"] = """import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import type { IndustryProfileState, Product, RawMaterial, MaterialMapping, WasteStream } from '../types';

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

code["frontend/src/components/Sidebar.tsx"] = """import { LayoutDashboard, Factory, Box, Recycle, Lightbulb, FileText, Settings, Layers, Workflow } from 'lucide-react';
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
    <aside className="w-64 border-r border-border bg-surface hidden lg:flex flex-col h-screen fixed top-0 left-0">
      <div className="h-16 flex items-center px-6 border-b border-border">
        <Workflow className="w-6 h-6 text-accent mr-3" />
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
          <div className="text-sm font-bold text-white truncate">{profile.company_name || 'No Profile'}</div>
          <div className="text-xs text-accent mt-1 flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-accent"></span> Active Pilot
          </div>
        </div>
      </div>
    </aside>
  );
};
"""

code["frontend/src/pages/Landing.tsx"] = """import { ArrowRight, Workflow } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const Landing = () => {
  const navigate = useNavigate();

  const stages = [
    { num: '01', title: 'INDUSTRY PROFILE' },
    { num: '02', title: 'MATERIALS' },
    { num: '03', title: 'WASTE STREAMS' },
    { num: '04', title: 'OPPORTUNITY ANALYSIS' },
    { num: '05', title: 'EVIDENCE-BACKED PATHWAYS' },
  ];

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="h-20 border-b border-border flex items-center justify-between px-8 max-w-[1400px] w-full mx-auto">
        <div className="flex items-center gap-3">
          <Workflow className="w-7 h-7 text-accent" />
          <span className="font-bold text-xl tracking-tight text-foreground">SymbioLink</span>
        </div>
        <div className="flex items-center gap-6">
          <button className="text-sm font-medium text-muted hover:text-white transition-colors">How it works</button>
          <button className="text-sm font-medium text-muted hover:text-white transition-colors">Platform</button>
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

        <div className="w-full mt-32 animate-in fade-in duration-1000 delay-500 max-w-5xl">
          <h3 className="text-center text-sm font-bold text-muted uppercase tracking-widest mb-12">How SymbioLink works</h3>
          <div className="flex flex-col md:flex-row justify-between items-center gap-4 relative">
            <div className="hidden md:block absolute top-1/2 left-0 w-full h-[2px] bg-border -z-10 -translate-y-1/2"></div>
            {stages.map((st, i) => (
              <div key={i} className="flex flex-col items-center text-center bg-background px-4 py-2">
                <div className="w-12 h-12 rounded-full border-2 border-border bg-surface flex items-center justify-center text-white font-mono font-bold mb-4 shadow-xl">
                  {st.num}
                </div>
                <div className="text-[11px] font-bold text-muted uppercase tracking-wider max-w-[120px]">{st.title}</div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
};
"""

code["frontend/src/pages/Onboarding.tsx"] = """import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, ArrowLeft, CheckCircle2, Factory, Package, Box, Shuffle, Recycle, FileCheck, Trash2, Plus, AlertTriangle } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();
  const { profile, updateProfile, loadDemo } = useProfile();
  const [warnings, setWarnings] = useState<string[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  // We operate on the central profile, so edits here update state immediately.
  
  const validateStep1 = () => {
    if (!profile.company_name || !profile.industry_sector || !profile.location) {
      alert("Company Name, Industry Sector, and Location are required.");
      return false;
    }
    return true;
  };

  const handleNext = () => {
    if (currentStep === 1 && !validateStep1()) return;
    setCurrentStep(s => s + 1);
  };

  const runReviewValidation = () => {
    const errs = [];
    const warns = [];
    if (!profile.company_name || !profile.industry_sector || !profile.location) errs.push("Industry details incomplete.");
    if (profile.raw_materials.length === 0) errs.push("No raw materials have been added.");
    if (profile.products.some(p => !p.production_volume)) warns.push("Some products are missing production volumes.");
    if (profile.waste_streams.some(w => !w.processing_status)) warns.push("Some waste streams are missing processing status.");
    
    // mapping percentages
    profile.products.forEach(p => {
      const pMaps = profile.mappings.filter(m => m.product_id === p.id);
      const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
      if (pMaps.length > 0 && totalPct !== 100) warns.push(`Product ${p.name} material mapping totals ${totalPct}%`);
    });

    setErrors(errs);
    setWarnings(warns);
  };

  const renderStep = () => {
    if (currentStep === 1) return (
      <div className="space-y-6">
        <div className="flex justify-between">
          <h2 className="text-3xl font-bold text-white tracking-tight mb-2">Create your industry profile</h2>
          <button onClick={loadDemo} className="text-xs bg-surface-raised border border-border px-3 py-1 rounded hover:bg-surface-hover transition-colors text-white">Load Demo Industry</button>
        </div>
        <p className="text-muted text-base mb-8">Define your primary industrial operations and location.</p>
        
        <div className="space-y-5">
          <div className="grid grid-cols-2 gap-5">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Company Name *</label>
              <input type="text" value={profile.company_name} onChange={e => updateProfile({ company_name: e.target.value })} className="w-full bg-surface border border-border text-white rounded-xl p-3 focus:border-accent outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Industry Sector *</label>
              <select value={profile.industry_sector} onChange={e => updateProfile({ industry_sector: e.target.value })} className="w-full bg-surface border border-border text-white rounded-xl p-3 focus:border-accent outline-none">
                <option value="">Select...</option>
                <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                <option value="Textile Processing">Textile Processing</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-5">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Company Size</label>
              <select value={profile.company_size} onChange={e => updateProfile({ company_size: e.target.value })} className="w-full bg-surface border border-border text-white rounded-xl p-3 focus:border-accent outline-none">
                <option value="">Select...</option>
                <option>Micro</option><option>Small</option><option>Medium</option><option>Large</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Location *</label>
              <input type="text" value={profile.location} onChange={e => updateProfile({ location: e.target.value })} className="w-full bg-surface border border-border text-white rounded-xl p-3 focus:border-accent outline-none" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-5">
             <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Monthly Prod Capacity</label>
              <input type="number" value={profile.production_capacity || ''} onChange={e => updateProfile({ production_capacity: Number(e.target.value) })} className="w-full bg-surface border border-border text-white rounded-xl p-3 focus:border-accent outline-none" />
            </div>
          </div>
        </div>
      </div>
    );
    if (currentStep === 2) return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-white tracking-tight mb-2">What do you manufacture?</h2>
        <div className="space-y-4">
          {profile.products.map(prod => (
             <div key={prod.id} className="bg-surface border border-border rounded-xl p-4 flex gap-4 items-center">
                <input className="bg-background border border-border rounded p-2 text-sm text-white flex-1" value={prod.name} placeholder="Product Name" onChange={(e) => {
                  updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, name: e.target.value} : p) })
                }} />
                <input type="number" className="bg-background border border-border rounded p-2 text-sm text-white w-24" value={prod.production_volume || ''} placeholder="Vol" onChange={(e) => {
                  updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, production_volume: Number(e.target.value)} : p) })
                }} />
                <button onClick={() => updateProfile({ products: profile.products.filter(p => p.id !== prod.id) })} className="text-danger hover:text-red-400"><Trash2 className="w-4 h-4"/></button>
             </div>
          ))}
          <button onClick={() => updateProfile({ products: [...profile.products, { id: Date.now().toString(), name: '', category: '', production_volume: 0, production_unit: 'units', avg_weight: 0, selling_value: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-xl text-muted font-medium hover:text-white flex justify-center items-center gap-2">
            <Plus className="w-4 h-4" /> Add Product
          </button>
        </div>
      </div>
    );
    if (currentStep === 3) return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-white tracking-tight mb-2">What enters your factory?</h2>
        <div className="space-y-4">
          {profile.raw_materials.map(mat => (
             <div key={mat.id} className="bg-surface border border-border rounded-xl p-4 flex gap-4 items-center">
                <input className="bg-background border border-border rounded p-2 text-sm text-white flex-1" value={mat.name} placeholder="Material Name" onChange={(e) => {
                  updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, name: e.target.value} : p) })
                }} />
                <input type="number" className="bg-background border border-border rounded p-2 text-sm text-white w-24" value={mat.quantity || ''} placeholder="Qty" onChange={(e) => {
                  updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, quantity: Number(e.target.value)} : p) })
                }} />
                <button onClick={() => updateProfile({ raw_materials: profile.raw_materials.filter(p => p.id !== mat.id) })} className="text-danger hover:text-red-400"><Trash2 className="w-4 h-4"/></button>
             </div>
          ))}
          <button onClick={() => updateProfile({ raw_materials: [...profile.raw_materials, { id: Date.now().toString(), name: '', grade: '', quantity: 0, unit: 'kg', unit_cost: 0, source_type: 'Virgin', supplier: '' }] })} className="w-full border border-dashed border-border py-4 rounded-xl text-muted font-medium hover:text-white flex justify-center items-center gap-2">
            <Plus className="w-4 h-4" /> Add Raw Material
          </button>
        </div>
      </div>
    );
    if (currentStep === 4) return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-white tracking-tight mb-2">How do materials become products?</h2>
        <div className="space-y-6">
          {profile.products.map(prod => (
            <div key={prod.id} className="bg-surface border border-border rounded-xl p-4">
              <h4 className="font-bold text-white mb-4">{prod.name || 'Unnamed Product'}</h4>
              {profile.mappings.filter(m => m.product_id === prod.id).map(map => {
                const mat = profile.raw_materials.find(r => r.id === map.material_id);
                return (
                  <div key={map.id} className="flex gap-4 mb-2 items-center">
                    <span className="text-sm text-muted w-32 truncate">{mat?.name}</span>
                    <input type="number" className="bg-background border border-border rounded p-1 text-sm text-white w-16" value={map.percentage} onChange={(e) => {
                       updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, percentage: Number(e.target.value)} : m) })
                    }}/> <span className="text-xs text-muted">%</span>
                    <button onClick={() => updateProfile({ mappings: profile.mappings.filter(m => m.id !== map.id) })} className="text-danger hover:text-red-400 ml-auto"><Trash2 className="w-4 h-4"/></button>
                  </div>
                )
              })}
              <div className="flex gap-2 mt-4">
                <select id={`sel-${prod.id}`} className="bg-background border border-border rounded p-2 text-sm text-white flex-1 outline-none">
                  <option value="">Select Material</option>
                  {profile.raw_materials.map(rm => <option key={rm.id} value={rm.id}>{rm.name}</option>)}
                </select>
                <button onClick={() => {
                  const sel = document.getElementById(`sel-${prod.id}`) as HTMLSelectElement;
                  if (sel.value) {
                    updateProfile({ mappings: [...profile.mappings, { id: Date.now().toString(), product_id: prod.id, material_id: sel.value, quantity: 0, percentage: 0 }] });
                    sel.value = '';
                  }
                }} className="bg-surface-raised border border-border px-3 py-1 rounded text-white text-sm">Add</button>
              </div>
            </div>
          ))}
          {profile.products.length === 0 && <div className="text-muted">Add products first to map them.</div>}
        </div>
      </div>
    );
    if (currentStep === 5) return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-white tracking-tight mb-2">What leaves your process?</h2>
        <div className="space-y-4">
          {profile.waste_streams.map(ws => (
            <div key={ws.id} className="bg-surface border border-border rounded-xl p-4 space-y-4">
              <div className="flex gap-4 items-center">
                <input className="bg-background border border-border rounded p-2 text-sm text-white flex-1" value={ws.name} placeholder="Waste Stream Name" onChange={(e) => {
                  updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, name: e.target.value} : p) })
                }} />
                <button onClick={() => updateProfile({ waste_streams: profile.waste_streams.filter(p => p.id !== ws.id) })} className="text-danger hover:text-red-400"><Trash2 className="w-4 h-4"/></button>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs text-muted">Material</label>
                  <input className="w-full bg-background border border-border rounded p-2 text-sm text-white" value={ws.material} placeholder="e.g. PP" onChange={(e) => {
                    updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, material: e.target.value} : p) })
                  }} />
                </div>
                <div>
                  <label className="text-xs text-muted">Process</label>
                  <input className="w-full bg-background border border-border rounded p-2 text-sm text-white" value={ws.source_process} placeholder="e.g. Injection Molding" onChange={(e) => {
                    updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, source_process: e.target.value} : p) })
                  }} />
                </div>
                <div>
                  <label className="text-xs text-muted">Qty (kg/mo)</label>
                  <input type="number" className="w-full bg-background border border-border rounded p-2 text-sm text-white" value={ws.quantity || ''} onChange={(e) => {
                    updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, quantity: Number(e.target.value)} : p) })
                  }} />
                </div>
                <div>
                  <label className="text-xs text-muted">Status</label>
                  <select className="w-full bg-background border border-border rounded p-2 text-sm text-white" value={ws.processing_status} onChange={(e) => {
                    updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, processing_status: e.target.value} : p) })
                  }}>
                    <option value="UNPROCESSED">UNPROCESSED</option>
                    <option value="PARTIALLY PROCESSED">PARTIALLY PROCESSED</option>
                    <option value="PROCESSED">PROCESSED</option>
                  </select>
                </div>
              </div>
            </div>
          ))}
          <button onClick={() => updateProfile({ waste_streams: [...profile.waste_streams, { id: Date.now().toString(), name: '', source_process: '', material: '', quantity: 0, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '', current_sale_value: 0, disposal_cost: 0, transport_cost: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-xl text-muted font-medium hover:text-white flex justify-center items-center gap-2">
            <Plus className="w-4 h-4" /> Add Waste Stream
          </button>
        </div>
      </div>
    );
    if (currentStep === 6) {
      if (errors.length === 0 && warnings.length === 0) runReviewValidation(); // run on first render
      return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-white tracking-tight mb-2">Review your industry profile</h2>
        
        <div className="mb-8">
          {errors.length > 0 ? (
            <div className="bg-danger/10 border border-danger p-4 rounded-xl text-danger font-medium flex items-center gap-2"><AlertTriangle className="w-5 h-5"/> PROFILE NEEDS ATTENTION</div>
          ) : (
            <div className="bg-accent/10 border border-accent p-4 rounded-xl text-accent font-medium flex items-center gap-2"><CheckCircle2 className="w-5 h-5"/> PROFILE READY</div>
          )}
        </div>

        {errors.length > 0 && (
          <div className="space-y-2 mb-6">
            <div className="text-sm font-bold text-danger uppercase">Errors:</div>
            {errors.map((e,i) => <div key={i} className="text-sm text-danger">- {e}</div>)}
          </div>
        )}
        {warnings.length > 0 && (
          <div className="space-y-2 mb-6">
            <div className="text-sm font-bold text-warning uppercase">Warnings:</div>
            {warnings.map((e,i) => <div key={i} className="text-sm text-warning">- {e}</div>)}
          </div>
        )}

        <div className="space-y-4">
          <div className="bg-surface border border-border p-4 rounded-xl flex justify-between">
            <div><span className="font-bold text-white">Industry:</span> {profile.company_name} - {profile.industry_sector}</div>
            <button onClick={() => setCurrentStep(1)} className="text-accent text-sm font-bold hover:underline">Edit</button>
          </div>
          <div className="bg-surface border border-border p-4 rounded-xl flex justify-between">
            <div><span className="font-bold text-white">Products:</span> {profile.products.length}</div>
            <button onClick={() => setCurrentStep(2)} className="text-accent text-sm font-bold hover:underline">Edit</button>
          </div>
          <div className="bg-surface border border-border p-4 rounded-xl flex justify-between">
            <div><span className="font-bold text-white">Materials:</span> {profile.raw_materials.length}</div>
            <button onClick={() => setCurrentStep(3)} className="text-accent text-sm font-bold hover:underline">Edit</button>
          </div>
          <div className="bg-surface border border-border p-4 rounded-xl flex justify-between">
            <div><span className="font-bold text-white">Waste Streams:</span> {profile.waste_streams.length}</div>
            <button onClick={() => setCurrentStep(5)} className="text-accent text-sm font-bold hover:underline">Edit</button>
          </div>
        </div>
      </div>
    )};
  };

  const getSidePanel = () => {
    return { title: "Why map your industry?", desc: "Your material profile helps us understand how your manufacturing system produces and consumes materials, allowing precise opportunity matching." };
  };

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="h-16 border-b border-border flex items-center px-8">
        <span className="font-bold text-lg text-white">SymbioLink Setup</span>
      </header>

      <div className="flex-1 max-w-[1200px] w-full mx-auto p-8 grid grid-cols-1 lg:grid-cols-12 gap-12 mt-8">
        <div className="lg:col-span-3 hidden lg:block space-y-6">
          <div className="text-xs font-bold text-muted uppercase tracking-wider mb-6">Profile Progress</div>
          <div className="space-y-1">
            {[{id:1,t:'Industry',i:Factory},{id:2,t:'Products',i:Package},{id:3,t:'Materials',i:Box},{id:4,t:'Mapping',i:Shuffle},{id:5,t:'Waste',i:Recycle},{id:6,t:'Review',i:FileCheck}].map((step) => {
              const Icon = step.i;
              const isActive = currentStep === step.id;
              const isPast = currentStep > step.id;
              return (
                <div key={step.id} className={`flex items-center gap-3 p-3 rounded-lg transition-all ${isActive ? 'bg-surface border border-border' : ''}`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${isActive ? 'bg-accent/10 text-accent' : isPast ? 'bg-surface text-white' : 'bg-surface text-muted'}`}>
                    {isPast ? <CheckCircle2 className="w-4 h-4" /> : <Icon className="w-4 h-4" />}
                  </div>
                  <span className={`text-sm font-medium ${isActive ? 'text-white' : isPast ? 'text-gray-300' : 'text-muted'}`}>{step.t}</span>
                </div>
              );
            })}
          </div>
        </div>

        <div className="lg:col-span-6 flex flex-col">
          <div className="flex-1">
            {renderStep()}
          </div>
          
          <div className="mt-12 pt-6 border-t border-border flex justify-between items-center">
            {currentStep > 1 ? (
              <button onClick={() => setCurrentStep(s => s - 1)} className="px-6 py-2.5 text-muted hover:text-white transition-colors text-sm font-medium flex items-center">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back
              </button>
            ) : <div></div>}
            
            {currentStep < 6 ? (
              <button onClick={handleNext} className="px-6 py-2.5 bg-white text-black hover:bg-gray-200 transition-colors rounded-lg text-sm font-bold flex items-center">
                Continue <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            ) : (
              <button disabled={errors.length > 0} onClick={() => navigate('/app')} className="px-8 py-3 bg-accent text-background hover:bg-accent-hover transition-colors rounded-lg text-sm font-bold flex items-center disabled:opacity-50">
                Create Industry Profile <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            )}
          </div>
        </div>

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

code["frontend/src/pages/Dashboard.tsx"] = """import { useNavigate } from 'react-router-dom';
import { ArrowRight, Box, Recycle, ArchiveRestore, LayoutDashboard } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Dashboard = () => {
  const navigate = useNavigate();
  const { profile } = useProfile();

  const totalProd = profile.products.reduce((acc, p) => acc + (p.production_volume || 0), 0);
  const totalMat = profile.raw_materials.reduce((acc, m) => acc + (m.quantity || 0), 0);
  const totalWaste = profile.waste_streams.reduce((acc, w) => acc + (w.quantity || 0), 0);
  const totalRecovered = profile.waste_streams.filter(w => w.current_recovery && w.current_recovery.toLowerCase() !== 'stored').reduce((acc, w) => acc + (w.quantity || 0), 0);

  const stats = [
    { label: 'Products', value: profile.products.length, unit: '', icon: Box },
    { label: 'Materials', value: profile.raw_materials.length, unit: '', icon: ArchiveRestore },
    { label: 'Waste Streams', value: profile.waste_streams.length, unit: '', icon: Recycle, highlight: true },
    { label: 'Waste Generated', value: totalWaste, unit: 'kg/mo', icon: Recycle },
  ];

  if (!profile.company_name) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <LayoutDashboard className="w-16 h-16 text-muted mb-6" />
        <h2 className="text-2xl font-bold text-white mb-4">No Profile Active</h2>
        <p className="text-muted mb-6">Register your industry to see dashboard metrics.</p>
        <button onClick={() => navigate('/onboarding')} className="bg-accent text-background px-6 py-2 rounded font-bold">Register Industry</button>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h1 className="text-3xl font-bold text-white tracking-tight">Your material system</h1>
        <p className="text-muted mt-1">{profile.company_name} · {profile.location} · {profile.industry_sector}</p>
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

      <div className="bg-surface border border-border rounded-2xl p-8 mt-12">
        <h2 className="text-xl font-bold text-white mb-8">System Material Flow</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 relative">
          <div className="hidden md:block absolute top-1/2 left-0 w-full h-[2px] bg-border -z-10 -translate-y-1/2"></div>
          
          <div className="bg-background border border-border p-6 rounded-xl flex flex-col shadow-xl">
             <div className="text-[10px] font-bold text-muted uppercase tracking-widest mb-2">RAW MATERIALS</div>
             <div className="text-2xl font-bold text-white">{profile.raw_materials.length}</div>
             <div className="text-sm text-accent">{totalMat} kg/month</div>
          </div>
          
          <div className="bg-background border border-border p-6 rounded-xl flex flex-col shadow-xl">
             <div className="text-[10px] font-bold text-muted uppercase tracking-widest mb-2">MANUFACTURING</div>
             <div className="text-2xl font-bold text-white">{new Set(profile.waste_streams.map(w => w.source_process)).size || 1}</div>
             <div className="text-sm text-muted">active processes</div>
          </div>
          
          <div className="bg-background border border-border p-6 rounded-xl flex flex-col shadow-xl">
             <div className="text-[10px] font-bold text-muted uppercase tracking-widest mb-2">PRODUCTS</div>
             <div className="text-2xl font-bold text-white">{profile.products.length}</div>
             <div className="text-sm text-muted">{totalProd} units/month</div>
          </div>
          
          <div onClick={() => navigate('/app/waste')} className="bg-surface-raised border border-warning/50 p-6 rounded-xl flex flex-col shadow-xl cursor-pointer hover:bg-surface-hover transition-colors">
             <div className="text-[10px] font-bold text-warning uppercase tracking-widest mb-2 flex justify-between">WASTE STREAMS <ArrowRight className="w-3 h-3"/></div>
             <div className="text-2xl font-bold text-white">{profile.waste_streams.length}</div>
             <div className="text-sm text-warning">{totalWaste} kg/month</div>
          </div>
        </div>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/Opportunities.tsx"] = """import { useNavigate } from 'react-router-dom';
import { ArrowRight, Factory, Box, Activity } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Opportunities = () => {
  const navigate = useNavigate();
  const { profile } = useProfile();

  if (profile.waste_streams.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <h2 className="text-2xl font-bold text-white mb-4">No waste streams yet</h2>
        <p className="text-muted mb-6">Add a waste stream to begin opportunity analysis.</p>
        <button onClick={() => navigate('/app/waste')} className="bg-accent text-background px-6 py-2 rounded font-bold">Manage Waste Streams</button>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h1 className="text-3xl font-bold text-white tracking-tight">Industrial Opportunities</h1>
        <p className="text-muted mt-1">Explore evidence-backed pathways for your material streams.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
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
            <div key={ws.id} className="bg-surface border border-border rounded-2xl overflow-hidden card-hover group">
              <div className="p-6 border-b border-border bg-surface-raised flex justify-between items-start">
                <div>
                  <h2 className="text-xl font-bold text-white">{ws.name}</h2>
                </div>
                <div className="bg-background px-3 py-1.5 rounded-lg border border-border text-sm font-medium text-white">
                  {ws.quantity} kg/mo
                </div>
              </div>
              
              <div className="p-6 space-y-6">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs text-muted uppercase tracking-wider mb-1 flex items-center gap-1.5"><Factory className="w-3 h-3" /> Process</div>
                    <div className="text-sm text-gray-300 font-medium">{ws.source_process}</div>
                  </div>
                  <div>
                    <div className="text-xs text-muted uppercase tracking-wider mb-1 flex items-center gap-1.5"><Box className="w-3 h-3" /> Material</div>
                    <div className="text-sm text-gray-300 font-medium">{ws.material}</div>
                  </div>
                </div>
                
                <div className="bg-background border border-border rounded-xl p-4">
                  <div className="text-xs font-bold text-muted uppercase tracking-wider mb-2 flex items-center gap-1.5"><Activity className="w-3 h-3" /> Status</div>
                  <div className="font-medium text-white">{ws.processing_status}</div>
                </div>
                
                <button onClick={runAnalysis} className="w-full py-3.5 bg-white text-black font-bold rounded-xl flex items-center justify-center gap-2 hover:bg-gray-200 transition-colors">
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

code["frontend/src/pages/Evidence.tsx"] = """import { FileText, ExternalLink } from 'lucide-react';

export const Evidence = () => {
  const records = [
    { title: "Analysis of Impact and Tensile Properties of Recycled Polypropylene", material: "PP", doi: "10.5923/j.ijme.20170706.03", status: "PEER-REVIEWED" },
    { title: "Blending Recycled High-Density Polyethylene HDPE (rHDPE) with Virgin (vHDPE) as an Effective Approach to Improve the Mechanical Properties", material: "HDPE", doi: "10.3390/recycling8010002", status: "PEER-REVIEWED" }
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h1 className="text-3xl font-bold text-white tracking-tight">Evidence Library</h1>
        <p className="text-muted mt-1">Scientific evidence records supporting transformation pathways.</p>
      </div>

      <div className="grid gap-6">
        {records.map((r, i) => (
          <div key={i} className="bg-surface border border-border p-6 rounded-xl flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
            <div className="flex-1">
               <div className="text-[10px] font-bold text-accent tracking-widest uppercase mb-2 inline-block px-2 py-1 bg-accent/10 border border-accent/20 rounded">
                 [{r.status}]
               </div>
               <h3 className="text-lg font-bold text-white mb-2">{r.title}</h3>
               <div className="flex items-center gap-4 text-sm text-muted font-mono">
                 <span>Material: {r.material}</span>
                 <span>DOI: {r.doi}</span>
               </div>
            </div>
            <a href={`https://doi.org/${r.doi}`} target="_blank" rel="noreferrer" className="flex items-center gap-2 bg-background border border-border px-4 py-2 rounded-lg text-sm text-white font-medium hover:bg-surface-raised transition-colors shrink-0">
               Read source <ExternalLink className="w-4 h-4" />
            </a>
          </div>
        ))}
      </div>
    </div>
  );
};
"""

code["frontend/src/App.tsx"] = """import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppShell } from './components/AppShell';
import { Landing } from './pages/Landing';
import { Onboarding } from './pages/Onboarding';
import { Dashboard } from './pages/Dashboard';
import { Opportunities } from './pages/Opportunities';
import { RecommendationView } from './pages/RecommendationView';
import { Evidence } from './pages/Evidence';
import { ProfileProvider } from './context/ProfileContext';

function App() {
  return (
    <ProfileProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/onboarding" element={<Onboarding />} />
          
          <Route path="/app" element={<AppShell />}>
            <Route index element={<Dashboard />} />
            <Route path="opportunities" element={<Opportunities />} />
            <Route path="recommendation" element={<RecommendationView />} />
            <Route path="evidence" element={<Evidence />} />
            
            {/* Fallback CRUD pages routing to onboarding to reuse forms for now */}
            <Route path="profile" element={<Navigate to="/onboarding" replace />} />
            <Route path="products" element={<Navigate to="/onboarding" replace />} />
            <Route path="materials" element={<Navigate to="/onboarding" replace />} />
            <Route path="waste" element={<Navigate to="/onboarding" replace />} />
          </Route>
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ProfileProvider>
  );
}

export default App;
"""

import os
for filepath, content in code.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Functional app generated successfully.")
