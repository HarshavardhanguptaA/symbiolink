import os

code = {}

code["frontend/src/pages/Onboarding.tsx"] = """import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, ArrowLeft, CheckCircle2, Plus, AlertTriangle } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { validateString, validateNumber } from '../utils/validation';
import { generateId } from '../utils/id';

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();
  const { profile, updateProfile, loadDemo } = useProfile();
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

  const handleNext = () => {
    if (currentStep === 1 && !validateStep1()) return;
    if (currentStep === 2 && !validateStep2()) return;
    if (currentStep === 3 && !validateStep3()) return;
    if (currentStep === 4 && !validateStep4()) return;
    if (currentStep === 5 && !validateStep5()) return;
    
    setInlineErrors({});
    setCurrentStep(s => s + 1);
  };

  const runReviewValidation = () => {
    const errs = [];
    const warns = [];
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
              {inlineErrors.company_name && <div className="text-danger text-xs mt-1">{inlineErrors.company_name}</div>}
            </div>
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Industry Sector *</label>
              <select value={profile.industry_sector} onChange={e => updateProfile({ industry_sector: e.target.value })} className="w-full bg-white border border-border text-foreground rounded-md p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none">
                <option value="">Select...</option>
                <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                <option value="Textile Processing">Textile Processing</option>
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
              <button disabled={errors.length > 0} onClick={() => navigate('/app')} className="px-8 py-3 bg-brand text-white hover:bg-brand/90 transition-colors rounded-md text-sm font-bold flex items-center disabled:opacity-50 disabled:cursor-not-allowed">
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

import os
for filepath, content in code.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Onboarding file fixes implemented successfully.")
