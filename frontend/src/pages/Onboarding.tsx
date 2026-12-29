import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowLeft, Plus } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { ConfirmationDialog, StatusIndicator } from '../components/workspace/WorkspaceUI';
import { validateString, validateNumber } from '../utils/validation';
import { generateId } from '../utils/id';

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(() => new URLSearchParams(window.location.search).get("step") === "6" ? 6 : 1);
  const navigate = useNavigate();
  const { profile, updateProfile, loadDemo } = useProfile();
  const [inlineErrors, setInlineErrors] = useState<Record<string, string>>({});
  const [showAdvanced, setShowAdvanced] = useState<Record<string, boolean>>({});
  const [confirmDemo, setConfirmDemo] = useState(false);

  const hasExistingData = Boolean(
    profile.company_name ||
      profile.products.length ||
      profile.raw_materials.length ||
      profile.waste_streams.length,
  );

  const handleLoadDemoClick = () => {
    if (hasExistingData) {
      setConfirmDemo(true);
    } else {
      loadDemo();
    }
  };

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

  const handleFinish = () => {
    // Save through ProfileContext only. Network publication requires separate consent.
    navigate('/app');
  };

  const getReviewValidation = () => {
    const errs: string[] = [];
    const warns: string[] = [];
    if (!profile.company_name || !profile.industry_sector || !profile.location) errs.push("Industry details incomplete.");
    if (profile.products.length === 0) errs.push("No products added.");
    if (profile.raw_materials.length === 0) errs.push("No raw materials added.");
    if (profile.waste_streams.length === 0) errs.push("No waste streams defined.");
    if (profile.material_demands.length === 0) errs.push("No material demands defined.");
    
    profile.products.forEach(p => {
      if (!p.production_volume) warns.push(`Product ${p.name} missing production volume.`);
      const pMaps = profile.mappings.filter(m => m.product_id === p.id);
      const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
      if (pMaps.length > 0 && totalPct !== 100) warns.push(`Product ${p.name} material mapping totals ${totalPct}% instead of 100%`);
      if (pMaps.length === 0) warns.push(`Product ${p.name} has no materials mapped.`);
    });
    
    profile.waste_streams.forEach(w => {
       if (!w.contamination) warns.push(`Waste stream ${w.name} missing contamination information.`);
    });
    
    profile.material_demands.forEach(d => {
       if (d.required_quantity_max < d.required_quantity_min) errs.push(`Material demand ${d.material} quantity invalid.`);
    });

    return { errs, warns };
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
          <div className="flex items-center gap-2">
            <StatusIndicator tone="demo">Dev Fixture</StatusIndicator>
            <button type="button" onClick={handleLoadDemoClick} className="ws-btn ws-btn--secondary">Load Demo Industry</button>
          </div>
        </div>
        
        <div className="space-y-6 max-w-2xl">
          <div className="grid grid-cols-2 gap-6">
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Company Name *</label>
              <input aria-label="Company Name *" type="text" value={profile.company_name} onChange={e => updateProfile({ company_name: e.target.value })} className="w-full bg-background border border-border text-foreground rounded-sm p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
              {inlineErrors.company_name && <div className="text-danger text-xs mt-1">{inlineErrors.company_name}</div>}
            </div>
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Industry Sector *</label>
              <select aria-label="Industry Sector *" value={profile.industry_sector} onChange={e => updateProfile({ industry_sector: e.target.value })} className="w-full bg-background border border-border text-foreground rounded-sm p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none">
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
              <select aria-label="Company Size" value={profile.company_size} onChange={e => updateProfile({ company_size: e.target.value })} className="w-full bg-background border border-border text-foreground rounded-sm p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none">
                <option value="">Select...</option>
                <option>Micro</option><option>Small</option><option>Medium</option><option>Large</option>
              </select>
            </div>
            <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Location *</label>
              <input aria-label="Location *" type="text" value={profile.location} onChange={e => updateProfile({ location: e.target.value })} className="w-full bg-background border border-border text-foreground rounded-sm p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
              {inlineErrors.location && <div className="text-danger text-xs mt-1">{inlineErrors.location}</div>}
            </div>
          </div>
          <div className="grid grid-cols-2 gap-6">
             <div>
              <label className="block text-[13px] font-bold text-foreground mb-2">Monthly Prod Capacity</label>
              <div className="flex">
                <input type="number" value={profile.production_capacity || ''} onChange={e => updateProfile({ production_capacity: Number(e.target.value) })} className="w-full bg-background border border-border border-r-0 text-foreground rounded-l-sm p-2.5 text-sm focus:border-brand focus:ring-1 focus:ring-brand outline-none" />
                <span className="bg-surface border border-border rounded-r-sm px-3 flex items-center text-xs text-secondary font-medium">kg/mo</span>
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
             <div key={prod.id} className="bg-background border border-border rounded-sm p-5 flex gap-4 items-start">
                <div className="flex-1">
                  <input className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={prod.name} placeholder="Product Name" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, name: e.target.value} : p) })} />
                  {inlineErrors[`p_name_${prod.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`p_name_${prod.id}`]}</div>}
                </div>
                <div className="flex-1">
                  <input className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={prod.category} placeholder="Category" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, category: e.target.value} : p) })} />
                </div>
                <div className="w-32">
                  <input type="number" className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={prod.production_volume || ''} placeholder="Vol" onChange={(e) => updateProfile({ products: profile.products.map(p => p.id === prod.id ? {...p, production_volume: Number(e.target.value)} : p) })} />
                  {inlineErrors[`p_vol_${prod.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`p_vol_${prod.id}`]}</div>}
                </div>
                <button onClick={() => updateProfile({ products: profile.products.filter(p => p.id !== prod.id) })} className="text-danger hover:text-red-700 font-bold text-xs px-2 py-2 mt-1">Delete</button>
             </div>
          ))}
          <button onClick={() => updateProfile({ products: [...profile.products, { id: generateId(), name: '', category: '', production_volume: 0, production_unit: 'units', avg_weight: 0, selling_value: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-sm text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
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
             <div key={mat.id} className="bg-background border border-border rounded-sm p-5 flex gap-4 items-start">
                <div className="flex-1">
                  <input className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.name} placeholder="Material Name" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, name: e.target.value} : p) })} />
                  {inlineErrors[`m_name_${mat.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`m_name_${mat.id}`]}</div>}
                </div>
                <div className="flex-1">
                  <input className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.grade} placeholder="Grade" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, grade: e.target.value} : p) })} />
                </div>
                <div className="w-32">
                  <input type="number" className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.quantity || ''} placeholder="Qty" onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, quantity: Number(e.target.value)} : p) })} />
                  {inlineErrors[`m_qty_${mat.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`m_qty_${mat.id}`]}</div>}
                </div>
                <div className="w-32">
                  <select className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={mat.source_type} onChange={(e) => updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === mat.id ? {...p, source_type: e.target.value} : p) })}>
                    <option value="Virgin">Virgin</option>
                    <option value="Recycled">Recycled</option>
                    <option value="Mixed">Mixed</option>
                  </select>
                </div>
                <button onClick={() => updateProfile({ raw_materials: profile.raw_materials.filter(p => p.id !== mat.id) })} className="text-danger hover:text-red-700 font-bold text-xs px-2 py-2 mt-1">Delete</button>
             </div>
          ))}
          <button onClick={() => updateProfile({ raw_materials: [...profile.raw_materials, { id: generateId(), name: '', grade: '', quantity: 0, unit: 'kg', unit_cost: 0, source_type: 'Virgin', supplier: '' }] })} className="w-full border border-dashed border-border py-4 rounded-sm text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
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
            <div key={prod.id} className="bg-background border border-border rounded-sm p-6">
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
                          <input aria-label="Mapping quantity" type="number" className="bg-background border border-border rounded p-1.5 text-sm text-foreground w-20 focus:border-brand" value={map.quantity} onChange={(e) => updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, quantity: Number(e.target.value)} : m) })}/> <span className="text-xs text-secondary mt-2">kg/mo</span>
                          {inlineErrors[`map_qty_${map.id}`] && <div className="text-danger text-xs">{inlineErrors[`map_qty_${map.id}`]}</div>}
                        </div>
                        <div className="ml-4">
                          <input aria-label="Mapping percentage" type="number" className="bg-background border border-border rounded p-1.5 text-sm text-foreground w-16 focus:border-brand" value={map.percentage} onChange={(e) => updateProfile({ mappings: profile.mappings.map(m => m.id === map.id ? {...m, percentage: Number(e.target.value)} : m) })}/> <span className="text-xs text-secondary mt-2">%</span>
                          {inlineErrors[`map_pct_${map.id}`] && <div className="text-danger text-xs">{inlineErrors[`map_pct_${map.id}`]}</div>}
                        </div>
                      </div>
                      <button onClick={() => updateProfile({ mappings: profile.mappings.filter(m => m.id !== map.id) })} className="text-danger hover:text-red-700 font-bold text-xs">Remove</button>
                    </div>
                  )
                })}
              </div>
              <div className="flex gap-3 mt-4 items-center">
                <select aria-label="Material to map" id={`sel-${prod.id}`} className="bg-background border border-border rounded p-2 text-sm text-foreground w-64 outline-none focus:border-brand">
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
            <div key={ws.id} className="bg-background border border-border rounded-sm p-6">
              <div className="flex gap-4 items-start mb-6">
                <div className="flex-1">
                  <input className="w-full bg-background border border-border rounded p-2 text-base font-bold text-foreground focus:border-brand outline-none" value={ws.name} placeholder="Waste Stream Name" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, name: e.target.value} : p) })} />
                  {inlineErrors[`w_name_${ws.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`w_name_${ws.id}`]}</div>}
                </div>
                <button onClick={() => updateProfile({ waste_streams: profile.waste_streams.filter(p => p.id !== ws.id) })} className="text-danger hover:bg-danger-bg font-bold text-xs border border-danger/30 px-3 py-2.5 rounded transition-colors">Delete Stream</button>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Source Process</label>
                  <input aria-label="Source Process" className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={ws.source_process} placeholder="e.g. Injection Molding" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, source_process: e.target.value} : p) })} />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Material</label>
                  <input aria-label="Material" className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={ws.material} placeholder="e.g. PP" onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, material: e.target.value} : p) })} />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Quantity</label>
                  <div className="flex">
                    <input type="number" className="w-full bg-background border border-border border-r-0 rounded-l p-2 text-sm text-foreground focus:border-brand outline-none" value={ws.quantity || ''} onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, quantity: Number(e.target.value)} : p) })} />
                    <span className="bg-surface border border-border rounded-r px-2 flex items-center text-xs text-secondary">kg</span>
                  </div>
                  {inlineErrors[`w_qty_${ws.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`w_qty_${ws.id}`]}</div>}
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Status</label>
                  <select aria-label="Processing Status" className="w-full bg-background border border-border rounded p-2 text-[12px] font-bold text-foreground focus:border-brand outline-none" value={ws.processing_status} onChange={(e) => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, processing_status: e.target.value, processing_operations: e.target.value==='UNPROCESSED'?[]:p.processing_operations} : p) })}>
                    <option value="UNPROCESSED">UNPROCESSED</option>
                    <option value="PARTIALLY PROCESSED">PARTIALLY PROCESSED</option>
                    <option value="PROCESSED">PROCESSED</option>
                  </select>
                </div>
              </div>
              
              {ws.processing_status !== 'UNPROCESSED' && (
                <div className="mt-6 bg-surface p-4 rounded-sm border border-border">
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Operations (comma separated)</label>
                  <input aria-label="Processing Operations (comma separated)" value={ws.processing_operations.join(', ')} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, processing_operations: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full bg-background border border-border rounded p-2 text-sm focus:border-brand outline-none" placeholder="e.g. Sorting, Washing" />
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
                       <select aria-label="Contamination" value={ws.contamination} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, contamination: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background"><option>Low</option><option>Medium</option><option>High</option></select>
                     </div>
                     <div>
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Mixed Material</label>
                       <select aria-label="Mixed Material" value={ws.mixed_material} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, mixed_material: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background"><option>No</option><option>Yes</option></select>
                     </div>
                     <div className="col-span-2">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Current Recovery Method</label>
                       <input aria-label="Current Recovery Method" value={ws.current_recovery} onChange={e => updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === ws.id ? {...p, current_recovery: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background" />
                     </div>
                   </div>
                 )}
              </div>
            </div>
          ))}
          <button onClick={() => updateProfile({ waste_streams: [...profile.waste_streams, { id: generateId(), name: '', source_process: '', material: '', quantity: 0, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '', current_sale_value: 0, disposal_cost: 0, transport_cost: 0 }] })} className="w-full border border-dashed border-border py-4 rounded-sm text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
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
            <div key={md.id} className="bg-background border border-border rounded-sm p-6">
              <div className="flex gap-4 items-start mb-6">
                <div className="flex-1 relative">
                  <input className="w-full bg-background border border-border rounded p-2 text-base font-bold text-foreground focus:border-brand outline-none" list="materials-list" value={md.material} placeholder="e.g. Recycled HDPE" onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, material: e.target.value} : p) })} />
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
                    <input type="number" className="w-full bg-background border border-border border-r-0 rounded-l p-2 text-sm text-foreground focus:border-brand outline-none" value={md.required_quantity_min || ''} onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, required_quantity_min: Number(e.target.value)} : p) })} />
                  </div>
                  {inlineErrors[`d_min_${md.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`d_min_${md.id}`]}</div>}
                </div>
                <div>
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Max Qty</label>
                  <div className="flex">
                    <input type="number" className="w-full bg-background border border-border border-r-0 rounded-l p-2 text-sm text-foreground focus:border-brand outline-none" value={md.required_quantity_max || ''} onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, required_quantity_max: Number(e.target.value)} : p) })} />
                    <span className="bg-surface border border-border rounded-r px-2 flex items-center text-xs text-secondary">{md.unit}</span>
                  </div>
                  {inlineErrors[`d_max_${md.id}`] && <div className="text-danger text-xs mt-1">{inlineErrors[`d_max_${md.id}`]}</div>}
                </div>
                <div className="col-span-2">
                  <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Intended Application</label>
                  <input aria-label="Intended Application" className="w-full bg-background border border-border rounded p-2 text-sm text-foreground focus:border-brand outline-none" value={md.intended_application} placeholder="e.g. Non-food packaging film" onChange={(e) => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, intended_application: e.target.value} : p) })} />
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
                       <select aria-label="Max Contamination" value={md.max_contamination} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, max_contamination: e.target.value} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background"><option>Low</option><option>Medium</option><option>High</option></select>
                     </div>
                     <div className="col-span-3">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Acceptable Forms (comma separated)</label>
                       <input aria-label="Acceptable Forms (comma separated)" value={md.acceptable_forms.join(', ')} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, acceptable_forms: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background" placeholder="e.g. Pellets, Clean regrind" />
                     </div>
                     <div className="col-span-2">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Acceptable Processing States</label>
                       <input aria-label="Acceptable Processing States" value={md.acceptable_processing_states.join(', ')} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, acceptable_processing_states: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background" placeholder="e.g. Processed, Pelletized" />
                     </div>
                     <div className="col-span-2">
                       <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Processing Requirements</label>
                       <input aria-label="Processing Requirements" value={md.processing_requirements.join(', ')} onChange={e => updateProfile({ material_demands: profile.material_demands.map(p => p.id === md.id ? {...p, processing_requirements: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)} : p) })} className="w-full border border-border rounded p-2 text-sm bg-background" placeholder="e.g. Injection molding compatible" />
                     </div>
                   </div>
                 )}
              </div>
            </div>
          ))}
          <button onClick={() => updateProfile({ material_demands: [...profile.material_demands, { id: generateId(), material: '', required_quantity_min: 0, required_quantity_max: 0, unit: 'kg', acceptable_forms: [], acceptable_processing_states: [], max_contamination: 'Low', intended_application: '', processing_requirements: [] }] })} className="w-full border border-dashed border-border py-4 rounded-sm text-secondary font-bold hover:bg-surface hover:text-foreground transition-colors flex justify-center items-center gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Material Demand
          </button>
        </div>
      </div>
    );
    if (currentStep === 7) {
      const { errs, warns } = getReviewValidation();
      const isReady = errs.length === 0;
      const isPerfect = isReady && warns.length === 0;
      
      const totalWaste = profile.waste_streams.reduce((a,b)=>a+(b.quantity||0),0);
      const totalProd = profile.products.reduce((a,b)=>a+(b.production_volume||0),0);
      const totalMat = profile.raw_materials.reduce((a,b)=>a+(b.quantity||0),0);

      return (
      <div className="space-y-8 pb-20">
        <div className="border-b border-border pb-6">
           <h2 className="text-3xl font-bold text-foreground mb-2">Review your industry profile</h2>
           <p className="text-foreground text-sm font-normal">Check the information you've entered before creating your industry profile.</p>
        </div>
        
        <div className="flex flex-col lg:flex-row gap-12 items-start">
          <div className="flex-1 space-y-12">
            
            {/* 01 Industry */}
            <section>
              <div className="flex justify-between items-end border-b border-border pb-2 mb-4">
                <h3 className="font-bold text-foreground text-lg">01 Industry</h3>
                <button onClick={() => setCurrentStep(1)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-background hover:bg-border transition-colors">Edit</button>
              </div>
              <div className="bg-background border border-border p-6 grid grid-cols-2 gap-y-4 gap-x-8 text-sm">
                <div><span className="block font-bold mb-1">Company Name</span>{profile.company_name || 'Not provided'}</div>
                <div><span className="block font-bold mb-1">Industry Sector</span>{profile.industry_sector || 'Not provided'}</div>
                <div><span className="block font-bold mb-1">Location</span>{profile.location || 'Not provided'}</div>
                <div><span className="block font-bold mb-1">Company Size</span>{profile.company_size || 'Not provided'}</div>
                <div><span className="block font-bold mb-1">Monthly Production Capacity</span>{profile.production_capacity ? `${profile.production_capacity} kg/mo` : 'Not provided'}</div>
              </div>
            </section>

            {/* 02 Products */}
            <section>
              <div className="flex justify-between items-end border-b border-border pb-2 mb-4">
                <h3 className="font-bold text-foreground text-lg">02 Products</h3>
                <button onClick={() => setCurrentStep(2)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-background hover:bg-border transition-colors">Edit Products</button>
              </div>
              <div className="font-bold text-sm mb-4">{profile.products.length} Products • {totalProd} units/month total</div>
              <div className="space-y-4">
                {profile.products.map(p => (
                  <div key={p.id} className="bg-background border border-border p-4 text-sm flex justify-between items-center">
                    <div>
                      <div className="font-bold text-base">{p.name || 'Unnamed'}</div>
                      <div>{p.category || 'Uncategorized'}</div>
                    </div>
                    <div className="font-bold">{p.production_volume || 0} {p.production_unit || 'units/month'}</div>
                  </div>
                ))}
                {profile.products.length === 0 && <div className="text-sm border border-border p-4">No products entered.</div>}
              </div>
            </section>

            {/* 03 Materials */}
            <section>
              <div className="flex justify-between items-end border-b border-border pb-2 mb-4">
                <h3 className="font-bold text-foreground text-lg">03 Raw Materials</h3>
                <button onClick={() => setCurrentStep(3)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-background hover:bg-border transition-colors">Edit Materials</button>
              </div>
              <div className="font-bold text-sm mb-4">Total Materials: {profile.raw_materials.length} • Total Consumption: {totalMat} kg/month</div>
              <div className="space-y-4">
                {profile.raw_materials.map(m => (
                  <div key={m.id} className="bg-background border border-border p-4 text-sm flex justify-between items-center">
                    <div>
                      <div className="font-bold text-base">{m.name || 'Unnamed'}</div>
                      <div>{m.grade || 'No grade'} • {m.source_type}</div>
                    </div>
                    <div className="font-bold">{m.quantity || 0} {m.unit || 'kg'}</div>
                  </div>
                ))}
                {profile.raw_materials.length === 0 && <div className="text-sm border border-border p-4">No materials entered.</div>}
              </div>
            </section>

            {/* 04 Mapping */}
            <section>
              <div className="flex justify-between items-end border-b border-border pb-2 mb-4">
                <h3 className="font-bold text-foreground text-lg">04 Product–Material Mapping</h3>
                <button onClick={() => setCurrentStep(4)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-background hover:bg-border transition-colors">Edit Mapping</button>
              </div>
              <div className="space-y-4">
                {profile.products.map(p => {
                  const pMaps = profile.mappings.filter(m => m.product_id === p.id);
                  const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
                  return (
                    <div key={p.id} className="bg-background border border-border p-4 text-sm">
                      <div className="flex justify-between items-center mb-3">
                        <div className="font-bold text-base">{p.name || 'Unnamed Product'}</div>
                        <div className={`font-bold px-2 py-0.5 border ${totalPct===100?'border-border text-foreground':'border-border text-foreground bg-background'}`}>
                          {totalPct===100 ? '100%' : `${totalPct}% — Needs Attention`}
                        </div>
                      </div>
                      <div className="space-y-2">
                        {pMaps.map(m => {
                          const mat = profile.raw_materials.find(r => r.id === m.material_id);
                          return (
                            <div key={m.id} className="flex justify-between items-center border-t border-border pt-2">
                              <div>{mat?.name || 'Unknown Material'}</div>
                              <div className="font-bold">{m.quantity} kg/mo • {m.percentage}%</div>
                            </div>
                          );
                        })}
                        {pMaps.length === 0 && <div>No materials mapped.</div>}
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>

            {/* 05 Waste */}
            <section>
              <div className="flex justify-between items-end border-b border-border pb-2 mb-4">
                <h3 className="font-bold text-foreground text-lg">05 Waste Streams</h3>
                <button onClick={() => setCurrentStep(5)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-background hover:bg-border transition-colors">Edit Waste Streams</button>
              </div>
              <div className="font-bold text-sm mb-4">Waste Streams: {profile.waste_streams.length} • Total Waste: {totalWaste} kg/month</div>
              <div className="space-y-4">
                {profile.waste_streams.map(w => (
                  <div key={w.id} className="bg-background border border-border p-4 text-sm">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <div className="font-bold text-base">{w.name || 'Unnamed Waste'}</div>
                        <div>{w.source_process || 'Unknown process'} • {w.material || 'Unknown material'}</div>
                      </div>
                      <div className="font-bold">{w.quantity || 0} kg/month</div>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-xs border-t border-border pt-3">
                      <div><span className="font-bold mr-1">Physical Form:</span>{w.physical_form}</div>
                      <div><span className="font-bold mr-1">Status:</span>{w.processing_status}</div>
                      <div><span className="font-bold mr-1">Contamination:</span>{w.contamination}</div>
                      <div><span className="font-bold mr-1">Mixed:</span>{w.mixed_material}</div>
                      {w.processing_status !== 'UNPROCESSED' && (
                        <div className="col-span-2"><span className="font-bold mr-1">Operations:</span>{w.processing_operations.join(', ')}</div>
                      )}
                      <div className="col-span-2"><span className="font-bold mr-1">Current Recovery:</span>{w.current_recovery || 'None'}</div>
                    </div>
                  </div>
                ))}
                {profile.waste_streams.length === 0 && <div className="text-sm border border-border p-4">No waste streams entered.</div>}
              </div>
            </section>

            {/* 06 Demands */}
            <section>
              <div className="flex justify-between items-end border-b border-border pb-2 mb-4">
                <h3 className="font-bold text-foreground text-lg">06 Material Demands</h3>
                <button onClick={() => setCurrentStep(6)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-background hover:bg-border transition-colors">Edit Demands</button>
              </div>
              <div className="space-y-4">
                {profile.material_demands.map(d => (
                  <div key={d.id} className="bg-background border border-border p-4 text-sm">
                    <div className="flex justify-between items-start mb-3">
                      <div className="font-bold text-base uppercase">{d.material || 'Unnamed Material'}</div>
                      <div className="font-bold">{d.required_quantity_min}–{d.required_quantity_max} {d.unit}</div>
                    </div>
                    <div className="grid grid-cols-1 gap-2 text-xs border-t border-border pt-3">
                      <div><span className="font-bold mr-1">Acceptable forms:</span>{d.acceptable_forms.join(', ') || 'Any'}</div>
                      <div><span className="font-bold mr-1">Processing:</span>{d.acceptable_processing_states.join(', ') || 'Any'}</div>
                      <div><span className="font-bold mr-1">Max contamination:</span>{d.max_contamination}</div>
                      <div><span className="font-bold mr-1">Application:</span>{d.intended_application || 'Not specified'}</div>
                    </div>
                  </div>
                ))}
                {profile.material_demands.length === 0 && <div className="text-sm border border-border p-4">No material demands entered.</div>}
              </div>
            </section>

          </div>
          
          <div className="w-[340px] shrink-0 sticky top-8">
            <div className="bg-background border border-border p-6">
              <div className="text-xs font-bold text-foreground uppercase tracking-widest mb-4">PROFILE READINESS</div>
              
              {!isReady ? (
                <div className="bg-background border border-border p-3 text-foreground font-bold flex items-center gap-2 mb-6 text-sm uppercase">INCOMPLETE</div>
              ) : !isPerfect ? (
                <div className="bg-background border border-border p-3 text-foreground font-bold flex items-center gap-2 mb-6 text-sm uppercase">NEEDS ATTENTION</div>
              ) : (
                <div className="bg-background border border-brand p-3 text-brand font-bold flex items-center gap-2 mb-6 text-sm uppercase">READY</div>
              )}
              
              <div className="space-y-3 mb-8">
                {isPerfect && <div className="text-sm font-medium text-brand flex items-start gap-2">✓ All requirements met</div>}
                {errs.map((e,i) => <div key={i} className="text-sm font-normal text-foreground flex items-start gap-2"><span className="font-bold">✕</span> <span>{e}</span></div>)}
                {warns.map((e,i) => <div key={i} className="text-sm font-normal text-foreground flex items-start gap-2"><span className="font-bold">⚠</span> <span>{e}</span></div>)}
              </div>

              <div className="space-y-3">
                <button disabled={!isReady} onClick={handleFinish} className="w-full py-3 bg-brand text-white hover:bg-[#006B43] border border-border transition-colors text-sm font-bold flex items-center justify-center disabled:opacity-50 disabled:bg-background disabled:text-foreground disabled:cursor-not-allowed">
                  Create Industry Profile →
                </button>
                <button onClick={() => setCurrentStep(6)} className="w-full py-3 bg-background text-foreground border border-border hover:bg-border transition-colors text-sm font-bold flex items-center justify-center">
                  ← Back
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    )};
  };

  return (
    <div className="workspace-theme setup min-h-screen bg-background flex flex-col font-sans">
      <header className="h-16 bg-surface border-b border-border flex items-center justify-between px-6 md:px-8">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center justify-center w-7 h-7 rounded bg-[#F5FF00] text-[#101010] font-bold text-xs">SL</span>
          <span className="font-bold text-base text-foreground tracking-tight">SymbioLink / Industry Setup</span>
        </div>
        <div className="flex items-center gap-4 text-xs font-semibold">
          <Link to="/app" className="text-brand hover:underline">Open workspace</Link>
          <Link to="/" className="text-secondary hover:text-foreground">Back to website</Link>
        </div>
      </header>

      <div className="border-b border-border bg-surface px-6 md:px-8 py-4 overflow-hidden">
        <div className="max-w-[1200px] mx-auto flex gap-4 overflow-x-auto">
          {steps.map((step) => {
            const isDone = step.id < currentStep;
            const isCurrent = step.id === currentStep;
            return (
              <div aria-current={isCurrent ? "step" : undefined} key={step.id} className="flex items-center gap-2 shrink-0">
                <div className={`text-[11px] font-bold uppercase tracking-widest ${isCurrent ? 'text-brand' : isDone ? 'text-foreground' : 'text-muted'}`}>
                  {isDone ? '✓ ' : ''}{step.id < 10 ? `0${step.id}` : step.id} {step.title}
                </div>
                {step.id !== 7 && <div className={`w-8 h-px mx-2 ${isDone ? 'bg-brand' : 'bg-border'}`}></div>}
              </div>
            );
          })}
        </div>
      </div>

      <div className="flex-1 max-w-[1200px] w-full mx-auto p-6 md:p-10">
        <div className="flex flex-col h-full">
          <div className="flex-1">
            {renderStep()}
          </div>
          
          {currentStep < 7 && (
            <div className="mt-12 pt-6 border-t border-border flex justify-between items-center max-w-4xl">
              {currentStep > 1 ? (
                <button type="button" onClick={() => setCurrentStep(s => s - 1)} className="ws-btn ws-btn--secondary">
                  <ArrowLeft className="w-4 h-4" /> Back
                </button>
              ) : <div></div>}
              
              <button type="button" onClick={handleNext} className="ws-btn ws-btn--primary">
                Continue →
              </button>
            </div>
          )}
        </div>
      </div>

      <ConfirmationDialog
        open={confirmDemo}
        title="Overwrite current facility data?"
        message="Loading the demonstration industry (Kovai Polymer Systems) will replace your existing onboarding entries in local storage."
        confirmLabel="Load Demo Industry"
        onConfirm={() => {
          loadDemo();
          setConfirmDemo(false);
        }}
        onCancel={() => setConfirmDemo(false)}
      />
    </div>
  );
};
