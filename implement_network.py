import os
import json

code = {}

code["frontend/src/types.ts"] = """export interface Product {
  id: string;
  name: string;
  category: string;
  production_volume: number;
  production_unit: string;
  avg_weight?: number;
  selling_value?: number;
}

export interface RawMaterial {
  id: string;
  name: string;
  grade: string;
  quantity: number;
  unit: string;
  unit_cost?: number;
  source_type: string;
  supplier?: string;
}

export interface ProductMaterialMapping {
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
  current_sale_value?: number;
  disposal_cost?: number;
  transport_cost?: number;
}

export interface MaterialDemand {
  id: string;
  material: string;
  required_quantity_min: number;
  required_quantity_max: number;
  unit: string;
  acceptable_forms: string[];
  acceptable_processing_states: string[];
  max_contamination: string;
  intended_application: string;
  processing_requirements: string[];
  notes?: string;
}

export interface IndustryProfileState {
  company_name: string;
  industry_sector: string;
  company_size: string;
  location: string;
  production_capacity: number;
  production_unit: string;
  products: Product[];
  raw_materials: RawMaterial[];
  mappings: ProductMaterialMapping[];
  waste_streams: WasteStream[];
  material_demands: MaterialDemand[];
}

export interface ApiResponse {
  industry: string;
  process: string;
  material: string;
  waste_type: string;
  quantity_kg_month: number;
  location: string;
  recommendations: any[];
  evidence_conflicts: any[];
}
"""

code["frontend/src/context/ProfileContext.tsx"] = """import { createContext, useContext, useState, useEffect } from 'react';
import type { IndustryProfileState, Product, RawMaterial, ProductMaterialMapping, WasteStream, MaterialDemand } from '../types';
import { generateId } from '../utils/id';

interface ProfileContextType {
  profile: IndustryProfileState;
  updateProfile: (updates: Partial<IndustryProfileState>) => void;
  loadDemo: () => void;
  publishToNetwork: () => Promise<void>;
}

const emptyState: IndustryProfileState = {
  company_name: '',
  industry_sector: '',
  company_size: '',
  location: '',
  production_capacity: 0,
  production_unit: 'kg/month',
  products: [],
  raw_materials: [],
  mappings: [],
  waste_streams: [],
  material_demands: []
};

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

export const ProfileProvider = ({ children }: { children: React.ReactNode }) => {
  const [profile, setProfile] = useState<IndustryProfileState>(() => {
    const saved = localStorage.getItem('symbiolink_profile');
    if (saved) {
      const p = JSON.parse(saved);
      if (!p.material_demands) p.material_demands = [];
      return p;
    }
    return emptyState;
  });

  useEffect(() => {
    localStorage.setItem('symbiolink_profile', JSON.stringify(profile));
  }, [profile]);

  const updateProfile = (updates: Partial<IndustryProfileState>) => {
    setProfile(prev => ({ ...prev, ...updates }));
  };

  const publishToNetwork = async () => {
    try {
      const payload = {
        facility_id: generateId(),
        ...profile,
        network_visibility: 'public_demo'
      };
      await fetch('/api/network/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    } catch (err) {
      console.warn("Could not publish to network, continuing locally.", err);
    }
  };

  const loadDemo = () => {
    const p1id = generateId(); const p2id = generateId(); const p3id = generateId();
    const m1id = generateId(); const m2id = generateId(); const m3id = generateId();
    
    setProfile({
      company_name: 'Kovai Polymer Systems',
      industry_sector: 'Plastic Manufacturing',
      company_size: 'Small',
      location: 'Coimbatore, Tamil Nadu',
      production_capacity: 8700,
      production_unit: 'units/month',
      products: [
        { id: p1id, name: 'Automotive Battery Tray', category: 'Automotive Component', production_volume: 3500, production_unit: 'units' },
        { id: p2id, name: 'Industrial Storage Crate', category: 'Material Handling', production_volume: 3000, production_unit: 'units' },
        { id: p3id, name: 'Electrical Enclosure', category: 'Electrical Component', production_volume: 2200, production_unit: 'units' }
      ],
      raw_materials: [
        { id: m1id, name: 'PP', grade: 'Injection Grade', quantity: 4000, unit: 'kg', source_type: 'Virgin' },
        { id: m2id, name: 'HDPE', grade: 'Standard', quantity: 3000, unit: 'kg', source_type: 'Virgin' },
        { id: m3id, name: 'ABS', grade: 'High Impact', quantity: 1000, unit: 'kg', source_type: 'Virgin' }
      ],
      mappings: [
        { id: generateId(), product_id: p1id, material_id: m1id, quantity: 3000, percentage: 100 },
        { id: generateId(), product_id: p2id, material_id: m2id, quantity: 2500, percentage: 100 },
        { id: generateId(), product_id: p3id, material_id: m3id, quantity: 800, percentage: 100 }
      ],
      waste_streams: [
        { id: generateId(), name: 'PP Sprues, Runners and Rejected Parts', source_process: 'Injection Molding', material: 'PP', quantity: 500, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '' },
        { id: generateId(), name: 'HDPE Trim and Off-spec Parts', source_process: 'Blow Molding', material: 'HDPE', quantity: 350, physical_form: 'Scrap', processing_status: 'PARTIALLY PROCESSED', processing_operations: ['Shredded'], contamination: 'Low', mixed_material: 'No', current_recovery: '' },
        { id: generateId(), name: 'ABS Rejected Housings', source_process: 'Injection Molding', material: 'ABS', quantity: 250, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '' }
      ],
      material_demands: [
        { id: generateId(), material: 'Recycled HDPE', required_quantity_min: 300, required_quantity_max: 600, unit: 'kg', acceptable_forms: ['Regrind', 'Pellets'], acceptable_processing_states: ['Processed', 'Pelletized'], max_contamination: 'Low', intended_application: 'Industrial molded components', processing_requirements: ['Injection molding compatible'] }
      ]
    });
  };

  return (
    <ProfileContext.Provider value={{ profile, updateProfile, loadDemo, publishToNetwork }}>
      {children}
    </ProfileContext.Provider>
  );
};

export const useProfile = () => {
  const ctx = useContext(ProfileContext);
  if (!ctx) throw new Error('useProfile must be used within ProfileProvider');
  return ctx;
};
"""

code["frontend/src/pages/Onboarding.tsx"] = """import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, ArrowLeft, CheckCircle2, Plus } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { validateString, validateNumber } from '../utils/validation';
import { generateId } from '../utils/id';

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();
  const { profile, updateProfile, loadDemo, publishToNetwork } = useProfile();
  const [warnings, setWarnings] = useState<string[]>([]);
  const [errors, setErrors] = useState<string[]>([]);
  const [inlineErrors, setInlineErrors] = useState<Record<string, string>>({});
  const [showAdvanced, setShowAdvanced] = useState<Record<string, boolean>>({});

  const validateStep1 = () => {
    const errs: Record<string, string> = {};
    const e1 = validateString(profile.company_name); if (e1) errs.company_name = e1;
    const e2 = validateString(profile.industry_sector); if (e2) errs.industry_sector = e2;
    const e3 = validateString(profile.location); if (e3) errs.location = e3;
    const e4 = validateNumber(profile.production_capacity, true); if (e4) errs.production_capacity = e4;
    setInlineErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const validateStep2 = () => {
    const errs: Record<string, string> = {};
    let ok = true;
    profile.products.forEach(p => {
      const e1 = validateString(p.name); if (e1) { errs[`p_name_${p.id}`] = e1; ok = false; }
      const e2 = validateNumber(p.production_volume); if (e2) { errs[`p_vol_${p.id}`] = e2; ok = false; }
    });
    setInlineErrors(errs);
    return ok;
  };

  const validateStep3 = () => {
    const errs: Record<string, string> = {};
    let ok = true;
    profile.raw_materials.forEach(p => {
      const e1 = validateString(p.name); if (e1) { errs[`m_name_${p.id}`] = e1; ok = false; }
      const e2 = validateNumber(p.quantity); if (e2) { errs[`m_qty_${p.id}`] = e2; ok = false; }
    });
    setInlineErrors(errs);
    return ok;
  };

  const validateStep4 = () => {
    const errs: Record<string, string> = {};
    let ok = true;
    profile.mappings.forEach(m => {
      const e1 = validateNumber(m.quantity, true); if (e1) { errs[`map_qty_${m.id}`] = e1; ok = false; }
      const e2 = validateNumber(m.percentage, true); if (e2) { errs[`map_pct_${m.id}`] = e2; ok = false; }
    });
    setInlineErrors(errs);
    return ok;
  };

  const validateStep5 = () => {
    const errs: Record<string, string> = {};
    let ok = true;
    profile.waste_streams.forEach(w => {
      const e1 = validateString(w.name); if (e1) { errs[`w_name_${w.id}`] = e1; ok = false; }
      const e2 = validateNumber(w.quantity); if (e2) { errs[`w_qty_${w.id}`] = e2; ok = false; }
    });
    setInlineErrors(errs);
    return ok;
  };

  const validateStep6 = () => {
    const errs: Record<string, string> = {};
    let ok = true;
    profile.material_demands.forEach(d => {
      const e1 = validateString(d.material); if (e1) { errs[`d_mat_${d.id}`] = e1; ok = false; }
      const e2 = validateNumber(d.required_quantity_min); if (e2) { errs[`d_min_${d.id}`] = e2; ok = false; }
      const e3 = validateNumber(d.required_quantity_max); if (e3) { errs[`d_max_${d.id}`] = e3; ok = false; }
      if (!e2 && !e3 && d.required_quantity_max < d.required_quantity_min) {
        errs[`d_max_${d.id}`] = "Max cannot be less than Min";
        ok = false;
      }
    });
    setInlineErrors(errs);
    return ok;
  };

  const handleNext = () => {
    if (currentStep === 1 && !validateStep1()) return;
    if (currentStep === 2 && !validateStep2()) return;
    if (currentStep === 3 && !validateStep3()) return;
    if (currentStep === 4 && !validateStep4()) return;
    if (currentStep === 5 && !validateStep5()) return;
    if (currentStep === 6 && !validateStep6()) return;
    
    setInlineErrors({});
    setCurrentStep(s => s + 1);
  };

  const handleFinish = async () => {
    await publishToNetwork();
    navigate('/app');
  };

  const runReviewValidation = () => {
    const errs: string[] = [];
    const warns: string[] = [];
    if (!profile.company_name || !profile.industry_sector || !profile.location) errs.push("Industry details incomplete.");
    if (profile.raw_materials.length === 0) errs.push("No raw materials mapped. Cannot proceed.");
    if (profile.waste_streams.length === 0) errs.push("No waste streams mapped. Cannot proceed.");
    
    profile.products.forEach(p => {
      const pMaps = profile.mappings.filter(m => m.product_id === p.id);
      const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
      if (pMaps.length > 0 && totalPct !== 100) warns.push(`Product ${p.name} material mapping totals ${totalPct}% instead of 100%`);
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
    { id: 6, title: 'Demand' },
    { id: 7, title: 'Review' },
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
              {inlineErrors.company_name && <div className="text-danger text-xs mt-1">{inlineErrors.company_name}</div>}
            </div>
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Industry Sector *</label>
              <select value={profile.industry_sector} onChange={e => updateProfile({ industry_sector: e.target.value })} className="w-full bg-white border border-border text-foreground rounded-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none">
                <option value="">Select...</option>
                <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                <option value="Textile Processing">Textile Processing</option>
                <option value="Plastic Recycling">Plastic Recycling</option>
              </select>
              {inlineErrors.industry_sector && <div className="text-danger text-xs mt-1">{inlineErrors.industry_sector}</div>}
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
              {inlineErrors.location && <div className="text-danger text-xs mt-1">{inlineErrors.location}</div>}
            </div>
          </div>
          <div className="grid grid-cols-2 gap-6">
             <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Monthly Prod Capacity</label>
              <div className="flex">
                <input type="number" value={profile.production_capacity || ''} onChange={e => updateProfile({ production_capacity: Number(e.target.value) })} className="w-full bg-white border border-border border-r-0 text-foreground rounded-l-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
                <span className="bg-surface border border-border rounded-r-md px-3 flex items-center text-xs text-secondary font-medium">kg/mo</span>
              </div>
              {inlineErrors.production_capacity && <div className="text-danger text-xs mt-1">{inlineErrors.production_capacity}</div>}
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
             <div key={prod.id} className="bg-white border border-border rounded-md p-5 flex gap-4 items-start">
                <div className="flex-1">
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={prod.name} placeholder="Product Name" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, name: e.target.value} : p) })} />
                  {inlineErrors[`p_name_${prod.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`p_name_${prod.id}`]}</div>}
                </div>
                <div className="flex-1">
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={prod.category} placeholder="Category" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, category: e.target.value} : p) })} />
                </div>
                <div className="w-32">
                  <input type="number" className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={prod.production_volume || ''} placeholder="Vol" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, production_volume: Number(e.target.value)} : p) })} />
                  {inlineErrors[`p_vol_${prod.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`p_vol_${prod.id}`]}</div>}
                </div>
                <button onClick={() => updateProfile({ products: profile.products.filter(p => p.id !== prod.id) })} className="text-danger hover:text-red-700 font-bold text-xs px-2 py-2 mt-1">Delete</button>
             </div>
          ))}
          <button onClick={() => updateProfile({ products: [...profile.products, { id: generateId(), name: '', category: '', production_volume: 0, production_unit: 'units', avg_weight: 0, selling_value: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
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
             <div key={mat.id} className="bg-white border border-border rounded-md p-5 flex gap-4 items-start">
                <div className="flex-1">
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.name} placeholder="Material Name" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, name: e.target.value} : p) })} />
                  {inlineErrors[`m_name_${mat.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`m_name_${mat.id}`]}</div>}
                </div>
                <div className="flex-1">
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.grade} placeholder="Grade" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, grade: e.target.value} : p) })} />
                </div>
                <div className="w-32">
                  <input type="number" className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.quantity || ''} placeholder="Qty" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, quantity: Number(e.target.value)} : p) })} />
                  {inlineErrors[`m_qty_${mat.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`m_qty_${mat.id}`]}</div>}
                </div>
                <div className="w-32">
                  <select className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.source_type} onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, source_type: e.target.value} : p) })}>
                    <option value="Virgin">Virgin</option>
                    <option value="Recycled">Recycled</option>
                    <option value="Mixed">Mixed</option>
                  </select>
                </div>
                <button onClick={() => updateProfile({ raw_materials: profile.raw_materials.filter(p => p.id !== mat.id) })} className="text-danger hover:text-red-700 font-bold text-xs px-2 py-2 mt-1">Delete</button>
             </div>
          ))}
          <button onClick={() => updateProfile({ raw_materials: [...profile.raw_materials, { id: generateId(), name: '', grade: '', quantity: 0, unit: 'kg', unit_cost: 0, source_type: 'Virgin', supplier: '' }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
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
                        <div>
                          <input type="number" className="bg-white border border-border rounded p-1.5 text-sm text-foreground w-20 focus:border-brand" value={map.quantity} onChange={(e) => updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, quantity: Number(e.target.value)} : m) })}/> <span className="text-xs text-secondary mt-2">kg/mo</span>
                          {inlineErrors[`map_qty_${map.id}`] && <div className="text-danger text-xs">{inlineErrors[`map_qty_${map.id}`]}</div>}
                        </div>
                        <div className="ml-4">
                          <input type="number" className="bg-white border border-border rounded p-1.5 text-sm text-foreground w-16 focus:border-brand" value={map.percentage} onChange={(e) => updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, percentage: Number(e.target.value)} : m) })}/> <span className="text-xs text-secondary mt-2">%</span>
                          {inlineErrors[`map_pct_${map.id}`] && <div className="text-danger text-xs">{inlineErrors[`map_pct_${map.id}`]}</div>}
                        </div>
                      </div>
                      <button onClick={() => updateProfile({ mappings: profile.mappings.filter(m => m.id !== map.id) })} className="text-danger hover:text-red-700 font-bold text-xs">Remove</button>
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
                    updateProfile({ mappings: [...profile.mappings, { id: generateId(), product_id: prod.id, material_id: sel.value, quantity: 0, percentage: 0 }] });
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
              <div className="flex gap-4 items-start mb-6">
                <div className="flex-1">
                  <input className="w-full bg-white border border-border rounded p-2 text-base font-bold text-foreground focus:border-brand outline-none" value={ws.name} placeholder="Waste Stream Name" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, name: e.target.value} : p) })} />
                  {inlineErrors[`w_name_${ws.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`w_name_${ws.id}`]}</div>}
                </div>
                <button onClick={() => updateProfile({ waste_streams: profile.waste_streams.filter(p => p.id !== ws.id) })} className="text-danger hover:bg-danger-bg font-bold text-xs border border-danger/30 px-3 py-2.5 rounded transition-colors">Delete Stream</button>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Source Process</label>
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={ws.source_process} placeholder="e.g. Injection Molding" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, source_process: e.target.value} : p) })} />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Material</label>
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={ws.material} placeholder="e.g. PP" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, material: e.target.value} : p) })} />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Quantity</label>
                  <div className="flex">
                    <input type="number" className="w-full bg-white border border-border border-r-0 rounded-l p-2 text-sm text-foreground focus:border-brand outline-none" value={ws.quantity || ''} onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, quantity: Number(e.target.value)} : p) })} />
                    <span className="bg-surface border border-border rounded-r px-2 flex items-center text-xs text-secondary">kg</span>
                  </div>
                  {inlineErrors[`w_qty_${ws.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`w_qty_${ws.id}`]}</div>}
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Status</label>
                  <select className="w-full bg-white border border-border rounded p-2 text-[12px] font-bold text-foreground focus:border-brand outline-none" value={ws.processing_status} onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, processing_status: e.target.value, processing_operations: e.target.value==='UNPROCESSED'?[]:p.processing_operations} : p) })}>
                    <option value="UNPROCESSED">UNPROCESSED</option>
                    <option value="PARTIALLY PROCESSED">PARTIALLY PROCESSED</option>
                    <option value="PROCESSED">PROCESSED</option>
                  </select>
                </div>
              </div>
              
              {ws.processing_status !== 'UNPROCESSED' && (
                <div className="mt-6 bg-surface p-4 rounded-md border border-border">
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Operations (comma separated)</label>
                  <input value={ws.processing_operations.join(', ')} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, processing_operations: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full bg-white border border-border rounded p-2 text-sm focus:border-brand outline-none" placeholder="e.g. Sorting, Washing" />
                </div>
              )}

              <div className="mt-6">
                 <button onClick={() => setShowAdvanced({...showAdvanced, [ws.id]: !showAdvanced[ws.id]})} className="text-brand text-xs font-bold hover:underline">
                   {showAdvanced[ws.id] ? '- Hide Condition & Recovery Details' : '+ Show Condition & Recovery Details'}
                 </button>
                 {showAdvanced[ws.id] && (
                   <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 p-4 border border-border rounded bg-surface">
                     <div>
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Contamination</label>
                       <select value={ws.contamination} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, contamination: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white"><option>Low</option><option>Medium</option><option>High</option></select>
                     </div>
                     <div>
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Mixed Material</label>
                       <select value={ws.mixed_material} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, mixed_material: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white"><option>No</option><option>Yes</option></select>
                     </div>
                     <div className="col-span-2">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Current Recovery Method</label>
                       <input value={ws.current_recovery} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, current_recovery: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white" />
                     </div>
                   </div>
                 )}
              </div>
            </div>
          ))}
          <button onClick={() => updateProfile({ waste_streams: [...profile.waste_streams, { id: generateId(), name: '', source_process: '', material: '', quantity: 0, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '', current_sale_value: 0, disposal_cost: 0, transport_cost: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Waste Stream
          </button>
        </div>
      </div>
    );
    if (currentStep === 6) return (
      <div className="space-y-8">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">What materials could your facility use?</h2>
           <p className="text-secondary text-sm">Declare recovered or alternative materials your facility could accept from another industry.</p>
        </div>
        <div className="space-y-6 max-w-4xl">
          {profile.material_demands.map(md => (
            <div key={md.id} className="bg-white border border-border rounded-md p-6">
              <div className="flex gap-4 items-start mb-6">
                <div className="flex-1 relative">
                  <input className="w-full bg-white border border-border rounded p-2 text-base font-bold text-foreground focus:border-brand outline-none" list="materials-list" value={md.material} placeholder="e.g. Recycled HDPE" onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, material: e.target.value} : p) })} />
                  <datalist id="materials-list">
                    <option value="PP" /><option value="HDPE" /><option value="LDPE" /><option value="LLDPE" />
                    <option value="ABS" /><option value="PET" /><option value="PVC" />
                  </datalist>
                  {inlineErrors[`d_mat_${md.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`d_mat_${md.id}`]}</div>}
                </div>
                <button onClick={() => updateProfile({ material_demands: profile.material_demands.filter(p => p.id !== md.id) })} className="text-danger hover:bg-danger-bg font-bold text-xs border border-danger/30 px-3 py-2.5 rounded transition-colors">Delete Demand</button>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Min Qty</label>
                  <div className="flex">
                    <input type="number" className="w-full bg-white border border-border border-r-0 rounded-l p-2 text-sm text-foreground focus:border-brand outline-none" value={md.required_quantity_min || ''} onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, required_quantity_min: Number(e.target.value)} : p) })} />
                  </div>
                  {inlineErrors[`d_min_${md.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`d_min_${md.id}`]}</div>}
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Max Qty</label>
                  <div className="flex">
                    <input type="number" className="w-full bg-white border border-border border-r-0 rounded-l p-2 text-sm text-foreground focus:border-brand outline-none" value={md.required_quantity_max || ''} onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, required_quantity_max: Number(e.target.value)} : p) })} />
                    <span className="bg-surface border border-border rounded-r px-2 flex items-center text-xs text-secondary">{md.unit}</span>
                  </div>
                  {inlineErrors[`d_max_${md.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`d_max_${md.id}`]}</div>}
                </div>
                <div className="col-span-2">
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Intended Application</label>
                  <input className="w-full bg-white border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={md.intended_application} placeholder="e.g. Non-food packaging film" onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, intended_application: e.target.value} : p) })} />
                </div>
              </div>

              <div className="mt-6">
                 <button onClick={() => setShowAdvanced({...showAdvanced, [md.id]: !showAdvanced[md.id]})} className="text-brand text-xs font-bold hover:underline">
                   {showAdvanced[md.id] ? '- Hide Detailed Constraints' : '+ Show Detailed Constraints'}
                 </button>
                 {showAdvanced[md.id] && (
                   <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 p-4 border border-border rounded bg-surface">
                     <div>
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Max Contamination</label>
                       <select value={md.max_contamination} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, max_contamination: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white"><option>Low</option><option>Medium</option><option>High</option></select>
                     </div>
                     <div className="col-span-3">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Acceptable Forms (comma separated)</label>
                       <input value={md.acceptable_forms.join(', ')} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, acceptable_forms: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white" placeholder="e.g. Pellets, Clean regrind" />
                     </div>
                     <div className="col-span-2">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Acceptable Processing States</label>
                       <input value={md.acceptable_processing_states.join(', ')} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, acceptable_processing_states: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white" placeholder="e.g. Processed, Pelletized" />
                     </div>
                     <div className="col-span-2">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Processing Requirements</label>
                       <input value={md.processing_requirements.join(', ')} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, processing_requirements: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full border border-border rounded p-2 text-sm bg-white" placeholder="e.g. Injection molding compatible" />
                     </div>
                   </div>
                 )}
              </div>
            </div>
          ))}
          <button onClick={() => updateProfile({ material_demands: [...profile.material_demands, { id: generateId(), material: '', required_quantity_min: 0, required_quantity_max: 0, unit: 'kg', acceptable_forms: [], acceptable_processing_states: [], max_contamination: 'Low', intended_application: '', processing_requirements: [] }] })} className="w-full border border-dashed border-border py-4 rounded-md text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Material Demand
          </button>
        </div>
      </div>
    );
    if (currentStep === 7) {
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
            <div><span className="font-bold text-foreground">Industry</span> <div className="text-sm text-secondary">{profile.company_name || 'Incomplete'}</div></div>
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
          <div className="bg-white border border-border p-5 rounded-md flex justify-between items-center">
            <div><span className="font-bold text-foreground">Material Demand</span> <div className="text-sm text-secondary">{profile.material_demands.length} demands identified</div></div>
            <button onClick={() => setCurrentStep(6)} className="text-brand text-sm font-bold hover:underline">Edit</button>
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

      <div className="border-b border-border bg-surface px-8 py-4 overflow-hidden">
        <div className="max-w-[1200px] mx-auto flex gap-4 overflow-x-auto">
          {steps.map((step) => (
             <div key={step.id} className="flex items-center gap-2 shrink-0">
                <div className={`text-[11px] font-bold uppercase tracking-widest ${currentStep === step.id ? 'text-brand' : 'text-muted'}`}>{step.id < 10 ? `0${step.id}` : step.id} {step.title}</div>
                {step.id !== 7 && <div className="w-8 h-px bg-border mx-2"></div>}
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
            
            {currentStep < 7 ? (
              <button onClick={handleNext} className="px-8 py-3 bg-brand text-white hover:bg-brand/90 transition-colors rounded-md text-sm font-bold flex items-center">
                Continue <ArrowRight className="w-4 h-4 ml-2" />
              </button>
            ) : (
              <button disabled={errors.length > 0} onClick={handleFinish} className="px-8 py-3 bg-brand text-white hover:bg-brand/90 transition-colors rounded-md text-sm font-bold flex items-center disabled:opacity-50 disabled:cursor-not-allowed">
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

code["frontend/src/pages/Opportunities.tsx"] = """import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Globe } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Opportunities = () => {
  const { profile } = useProfile();
  const navigate = useNavigate();
  const [networkDemands, setNetworkDemands] = useState<any[]>([]);

  useEffect(() => {
    fetch('/api/network/demands')
      .then(res => res.json())
      .then(data => setNetworkDemands(data))
      .catch(err => console.error("Could not load network demands", err));
  }, []);

  const analyze = (id: string, network_demand_id?: string) => {
    if (network_demand_id) {
       navigate(`/app/recommendation?waste_id=${id}&demand_id=${network_demand_id}`);
    } else {
       navigate(`/app/recommendation?waste_id=${id}`);
    }
  };

  const getNetworkCandidates = (waste: any) => {
    const candidates: any[] = [];
    networkDemands.forEach(facility => {
      if (facility.facility_id === profile.company_name) return; // naive check to avoid self
      facility.material_demands.forEach((demand: any) => {
         const wasteMaterialLower = waste.material.toLowerCase();
         const demandMaterialLower = demand.material.toLowerCase();
         
         let materialMatch = false;
         if (wasteMaterialLower === demandMaterialLower || demandMaterialLower.includes(wasteMaterialLower)) {
           materialMatch = true;
         }

         if (materialMatch) {
            let quantityMatch = 'FAIL';
            let coverage = 0;
            if (waste.quantity >= demand.required_quantity_min && waste.quantity <= demand.required_quantity_max) {
              quantityMatch = 'PASS';
              coverage = 100;
            } else if (waste.quantity > demand.required_quantity_max) {
              quantityMatch = 'PARTIAL';
              coverage = 100;
            } else if (waste.quantity < demand.required_quantity_min) {
              quantityMatch = 'PARTIAL';
              coverage = (waste.quantity / demand.required_quantity_min) * 100;
            }

            candidates.push({
              facility,
              demand,
              materialMatch: 'PASS',
              quantityMatch,
              coverage: Math.round(coverage)
            });
         }
      });
    });
    return candidates;
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-5xl">
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Industrial Symbiosis Exchange</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Discover valorization pathways and network exchange opportunities.</p>
      </div>

      <div className="space-y-12">
        {/* NETWORK OPPORTUNITIES */}
        <div>
           <div className="flex items-center gap-2 mb-4">
              <Globe className="w-5 h-5 text-brand" />
              <h2 className="text-lg font-bold text-foreground">NETWORK OPPORTUNITIES</h2>
           </div>
           {profile.waste_streams.map(ws => {
              const candidates = getNetworkCandidates(ws);
              if (candidates.length === 0) return null;
              
              return (
                <div key={`net-${ws.id}`} className="mb-6 bg-white border border-border p-6 rounded-xl relative overflow-hidden">
                   <div className="absolute top-0 left-0 w-1 h-full bg-brand"></div>
                   
                   <div className="flex justify-between items-start mb-6">
                     <div>
                       <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Your Waste Stream</div>
                       <div className="text-xl font-bold text-foreground">{ws.name}</div>
                       <div className="text-sm font-bold text-brand">{ws.quantity} kg/mo · {ws.material}</div>
                     </div>
                   </div>

                   <div className="space-y-4">
                     {candidates.map((cand, i) => (
                        <div key={i} className="bg-surface border border-border p-5 rounded-md flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                           <div>
                             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Candidate Receiver</div>
                             <div className="text-base font-bold text-foreground">{cand.facility.company_name}</div>
                             <div className="text-xs text-secondary mb-2">{cand.facility.city}, {cand.facility.state}</div>
                             <div className="flex gap-2">
                                <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded ${cand.materialMatch==='PASS'?'bg-brand/10 text-brand':'bg-warning/10 text-warning'}`}>Material: {cand.materialMatch}</span>
                                <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded ${cand.quantityMatch==='PASS'?'bg-brand/10 text-brand':'bg-warning/10 text-warning'}`}>Qty: {cand.quantityMatch} ({cand.coverage}%)</span>
                             </div>
                           </div>
                           <div className="text-right">
                              <div className="text-sm font-bold text-foreground">{cand.demand.material}</div>
                              <div className="text-xs text-secondary mb-3">Needs: {cand.demand.required_quantity_min} - {cand.demand.required_quantity_max} kg/mo</div>
                              <button onClick={() => analyze(ws.id, cand.demand.id)} className="bg-brand text-white px-4 py-2 rounded text-xs font-bold hover:bg-brand/90 transition-colors flex items-center justify-end w-full">
                                Validate Symbiosis <ArrowRight className="w-3.5 h-3.5 ml-1"/>
                              </button>
                           </div>
                        </div>
                     ))}
                   </div>
                </div>
              );
           })}
           {profile.waste_streams.every(ws => getNetworkCandidates(ws).length === 0) && (
             <div className="bg-white border border-border p-8 rounded-xl text-center text-secondary font-medium">
                No active network demands match your current waste streams.
             </div>
           )}
        </div>

        {/* INTERNAL PATHWAYS */}
        <div>
           <h2 className="text-lg font-bold text-foreground mb-4">INTERNAL PATHWAYS</h2>
           <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
             {profile.waste_streams.map(ws => (
                <div key={`int-${ws.id}`} className="bg-white border border-border p-6 rounded-xl flex flex-col h-full card-hover">
                   <div className="mb-4">
                     <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Internal Recovery Analysis</div>
                     <div className="text-xl font-bold text-foreground leading-tight">{ws.name}</div>
                   </div>
                   <div className="flex gap-4 mb-8">
                     <div>
                       <div className="text-[10px] font-bold text-secondary uppercase tracking-widest">Quantity</div>
                       <div className="text-sm font-bold text-foreground">{ws.quantity} kg</div>
                     </div>
                     <div>
                       <div className="text-[10px] font-bold text-secondary uppercase tracking-widest">Material</div>
                       <div className="text-sm font-bold text-foreground">{ws.material}</div>
                     </div>
                   </div>
                   <div className="mt-auto pt-4 border-t border-border">
                     <button onClick={() => analyze(ws.id)} className="text-brand font-bold text-sm flex items-center hover:underline w-full justify-between">
                       Find Internal Pathway <ArrowRight className="w-4 h-4"/>
                     </button>
                   </div>
                </div>
             ))}
             {profile.waste_streams.length === 0 && (
                <div className="col-span-2 bg-white border border-border p-8 rounded-xl text-center text-secondary font-medium">
                  Add waste streams to see internal valorization pathways.
                </div>
             )}
           </div>
        </div>

      </div>
    </div>
  );
};
"""

code["backend/app/routes/network.py"] = """from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.firebase import get_db

router = APIRouter()

@router.post("/register")
def register_to_network(profile: Dict[str, Any]):
    db = get_db()
    if not db:
        # Fallback gracefully if no DB
        return {"status": "success", "message": "Simulated local success (No Firestore)"}
    try:
        doc_id = profile.get('facility_id', 'unknown')
        db.collection("symbiosis_network").document(doc_id).set(profile)
        return {"status": "success"}
    except Exception as e:
        # Fail gracefully
        return {"status": "error", "message": str(e)}

@router.get("/demands")
def get_network_demands():
    db = get_db()
    if not db:
        # Return mocked data if firestore fails
        return []
        
    try:
        docs = db.collection("symbiosis_network").where("network_visibility", "==", "public_demo").stream()
        results = []
        for doc in docs:
            data = doc.to_dict()
            if "material_demands" in data and len(data["material_demands"]) > 0:
                results.append({
                    "facility_id": data.get("facility_id", doc.id),
                    "company_name": data.get("company_name"),
                    "industry_sector": data.get("industry_sector"),
                    "city": data.get("location", "").split(",")[0] if data.get("location") else "",
                    "state": data.get("location", "").split(",")[-1].strip() if "," in data.get("location", "") else "",
                    "material_demands": data["material_demands"]
                })
        return results
    except Exception as e:
        print(f"Error fetching demands: {e}")
        return []
"""

code["backend/app/main.py"] = """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import recommendation, network

app = FastAPI(title="SymbioLink API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recommendation.router, prefix="/api", tags=["recommendation"])
app.include_router(network.router, prefix="/api/network", tags=["network"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
"""

code["backend/app/services/network_matching.py"] = """from typing import Dict, Any

def match_network_candidate(supply: Dict[str, Any], demand: Dict[str, Any]) -> Dict[str, Any]:
    supply_mat = supply.get("material", "").lower()
    demand_mat = demand.get("material", "").lower()
    
    material_match = "PASS" if (supply_mat == demand_mat or supply_mat in demand_mat or demand_mat in supply_mat) else "FAIL"
    
    sq = float(supply.get("quantity", 0))
    dmin = float(demand.get("required_quantity_min", 0))
    dmax = float(demand.get("required_quantity_max", float('inf')))
    
    if dmin <= sq <= dmax:
        quantity_match = "PASS"
        coverage = 100
    elif sq > dmax:
        quantity_match = "PARTIAL"
        coverage = 100
    elif sq < dmin:
        quantity_match = "PARTIAL"
        coverage = round((sq / dmin) * 100) if dmin > 0 else 0
    else:
        quantity_match = "FAIL"
        coverage = 0
        
    return {
        "material_match": material_match,
        "quantity_match": quantity_match,
        "quantity_coverage_percent": coverage,
        "form_match": "WARNING",
        "processing_match": "WARNING",
        "contamination_match": "PASS" if supply.get("contamination") == demand.get("max_contamination") else "WARNING"
    }
"""

for filepath, content in code.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Network layer generated successfully.")
