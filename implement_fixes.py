import os

code = {}

code["frontend/src/utils/id.ts"] = """export const generateId = () => {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) {
    return crypto.randomUUID();
  }
  return Date.now().toString(36) + Math.random().toString(36).substring(2);
};
"""

code["frontend/src/utils/validation.ts"] = """export const validateNumber = (val: any, allowZero = false): string | null => {
  if (val === '' || val === null || val === undefined) return 'Required';
  const num = Number(val);
  if (isNaN(num) || !isFinite(num)) return 'Invalid number';
  if (!allowZero && num <= 0) return 'Must be greater than 0';
  if (allowZero && num < 0) return 'Cannot be negative';
  return null;
};

export const validateString = (val: string): string | null => {
  if (!val || val.trim().length === 0) return 'Required';
  return null;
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
import { IndustryProfile } from './pages/IndustryProfile';
import { Products } from './pages/Products';
import { Materials } from './pages/Materials';
import { WasteStreams } from './pages/WasteStreams';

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
            
            <Route path="profile" element={<IndustryProfile />} />
            <Route path="products" element={<Products />} />
            <Route path="materials" element={<Materials />} />
            <Route path="waste" element={<WasteStreams />} />
          </Route>
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ProfileProvider>
  );
}

export default App;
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
        
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6 relative">
          
          <div className="bg-surface border border-border p-8 rounded-md flex flex-col w-full text-center relative z-10">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">RAW MATERIALS</div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.raw_materials.length} materials</div>
             <div className="text-sm font-bold text-brand">{totalMat} kg/month</div>
          </div>
          
          <div className="bg-surface border border-border p-8 rounded-md flex flex-col w-full text-center relative z-10">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">MANUFACTURING</div>
             <div className="text-2xl font-bold text-foreground mb-1">{new Set(profile.waste_streams.map(w => w.source_process)).size || 1} processes</div>
             <div className="text-sm font-medium text-muted">active mapping</div>
          </div>
          
          <div className="bg-surface border border-border p-8 rounded-md flex flex-col w-full text-center relative z-10">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">PRODUCTS</div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.products.length} products</div>
             <div className="text-sm font-bold text-secondary">{totalProd} units/month</div>
          </div>
          
          <div onClick={() => navigate('/app/opportunities')} className="bg-white border border-border p-8 rounded-md flex flex-col w-full text-center card-hover cursor-pointer relative overflow-hidden z-10">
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

code["frontend/src/pages/IndustryProfile.tsx"] = """import { useState } from 'react';
import { useProfile } from '../context/ProfileContext';
import { validateString, validateNumber } from '../utils/validation';

export const IndustryProfile = () => {
  const { profile, updateProfile } = useProfile();
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(profile);
  const [errors, setErrors] = useState<Record<string, string>>({});

  const handleSave = () => {
    const newErrors: Record<string, string> = {};
    const e1 = validateString(draft.company_name); if (e1) newErrors.company_name = e1;
    const e2 = validateString(draft.industry_sector); if (e2) newErrors.industry_sector = e2;
    const e3 = validateString(draft.location); if (e3) newErrors.location = e3;
    const e4 = validateNumber(draft.production_capacity, true); if (e4) newErrors.production_capacity = e4;

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
    updateProfile(draft);
    setEditing(false);
    setErrors({});
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-4xl">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Industry Profile</h1>
          <p className="text-secondary mt-1 text-sm font-medium">Manage your facility details.</p>
        </div>
        {!editing ? (
          <button onClick={() => { setDraft(profile); setEditing(true); }} className="bg-white border border-border px-4 py-2 rounded text-sm font-bold text-foreground hover:bg-surface transition-colors">Edit Profile</button>
        ) : (
          <div className="flex gap-2">
            <button onClick={() => { setEditing(false); setErrors({}); }} className="bg-surface border border-border px-4 py-2 rounded text-sm font-bold text-foreground hover:bg-border transition-colors">Cancel</button>
            <button onClick={handleSave} className="bg-brand text-white px-4 py-2 rounded text-sm font-bold hover:bg-brand/90 transition-colors">Save Changes</button>
          </div>
        )}
      </div>

      <div className="bg-white border border-border rounded-xl p-8 space-y-8">
        <div className="grid grid-cols-2 gap-8">
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Company Name</div>
            {editing ? (
              <div>
                <input value={draft.company_name} onChange={e => setDraft({...draft, company_name: e.target.value})} className="w-full bg-white border border-border p-2 rounded text-sm outline-none focus:border-brand" />
                {errors.company_name && <div className="text-danger text-xs mt-1">{errors.company_name}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.company_name}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Industry Sector</div>
            {editing ? (
              <div>
                <select value={draft.industry_sector} onChange={e => setDraft({...draft, industry_sector: e.target.value})} className="w-full bg-white border border-border p-2 rounded text-sm outline-none focus:border-brand">
                   <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                   <option value="Textile Processing">Textile Processing</option>
                   <option value="Plastic Recycling">Plastic Recycling</option>
                </select>
                {errors.industry_sector && <div className="text-danger text-xs mt-1">{errors.industry_sector}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.industry_sector}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Location</div>
            {editing ? (
              <div>
                <input value={draft.location} onChange={e => setDraft({...draft, location: e.target.value})} className="w-full bg-white border border-border p-2 rounded text-sm outline-none focus:border-brand" />
                {errors.location && <div className="text-danger text-xs mt-1">{errors.location}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.location}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Company Size</div>
            {editing ? (
              <select value={draft.company_size} onChange={e => setDraft({...draft, company_size: e.target.value})} className="w-full bg-white border border-border p-2 rounded text-sm outline-none focus:border-brand">
                 <option>Micro</option><option>Small</option><option>Medium</option><option>Large</option>
              </select>
            ) : <div className="text-base font-medium text-foreground">{profile.company_size}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Production Capacity</div>
            {editing ? (
              <div>
                <input type="number" value={draft.production_capacity} onChange={e => setDraft({...draft, production_capacity: Number(e.target.value)})} className="w-full bg-white border border-border p-2 rounded text-sm outline-none focus:border-brand" />
                {errors.production_capacity && <div className="text-danger text-xs mt-1">{errors.production_capacity}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.production_capacity} {profile.production_unit}</div>}
          </div>
        </div>
      </div>
      
      <div className="grid grid-cols-2 gap-6">
         <div className="bg-surface border border-border rounded-xl p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Products</h3>
            <div className="text-2xl font-bold text-brand">{profile.products.length}</div>
         </div>
         <div className="bg-surface border border-border rounded-xl p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Materials</h3>
            <div className="text-2xl font-bold text-brand">{profile.raw_materials.length}</div>
         </div>
         <div className="bg-surface border border-border rounded-xl p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Waste Streams</h3>
            <div className="text-2xl font-bold text-brand">{profile.waste_streams.length}</div>
         </div>
         <div className="bg-surface border border-border rounded-xl p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Mappings</h3>
            <div className="text-2xl font-bold text-brand">{profile.mappings.length}</div>
         </div>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/Products.tsx"] = """import { useState } from 'react';
import { useProfile } from '../context/ProfileContext';
import { generateId } from '../utils/id';
import { validateString, validateNumber } from '../utils/validation';
import type { Product } from '../types';

export const Products = () => {
  const { profile, updateProfile } = useProfile();
  
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<Product | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);

  const totalProd = profile.products.reduce((acc, p) => acc + (p.production_volume || 0), 0);

  const handleEdit = (prod: Product) => {
    setEditingId(prod.id);
    setDraft({ ...prod });
    setErrors({});
  };

  const handleSave = () => {
    if (!draft) return;
    const newErrors: Record<string, string> = {};
    const e1 = validateString(draft.name); if (e1) newErrors.name = e1;
    const e2 = validateNumber(draft.production_volume); if (e2) newErrors.production_volume = e2;
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
    
    const isNew = !profile.products.find(p => p.id === draft.id);
    if (isNew) {
      updateProfile({ products: [...profile.products, draft] });
    } else {
      updateProfile({ products: profile.products.map(p => p.id === draft.id ? draft : p) });
    }
    setEditingId(null);
    setDraft(null);
  };

  const handleDelete = (id: string) => {
    updateProfile({ 
      products: profile.products.filter(p => p.id !== id),
      mappings: profile.mappings.filter(m => m.product_id !== id)
    });
    setDeleteConfirm(null);
  };

  const handleDuplicate = (prod: Product) => {
    const newProd = { ...prod, id: generateId(), name: `${prod.name} (Copy)` };
    updateProfile({ products: [...profile.products, newProd] });
  };

  const startNew = () => {
    const newProd: Product = { id: generateId(), name: '', category: '', production_volume: 0, production_unit: 'units', avg_weight: 0, selling_value: 0 };
    setEditingId(newProd.id);
    setDraft(newProd);
    setErrors({});
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-5xl">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Products</h1>
          <p className="text-secondary mt-1 text-sm font-medium">{profile.products.length} products · {totalProd} total production</p>
        </div>
        <button onClick={startNew} className="bg-brand text-white px-4 py-2 rounded-md text-sm font-bold hover:bg-brand/90 transition-colors">+ Add Product</button>
      </div>

      <div className="bg-white border border-border rounded-xl overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-surface border-b border-border">
            <tr>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Product Name</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Category</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Production Volume</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {profile.products.map(prod => {
              if (editingId === prod.id && draft) {
                return (
                  <tr key={prod.id} className="bg-brand-light/30">
                    <td className="p-4">
                      <input value={draft.name} onChange={e => setDraft({...draft, name: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Name" />
                      {errors.name && <div className="text-danger text-xs mt-1">{errors.name}</div>}
                    </td>
                    <td className="p-4"><input value={draft.category} onChange={e => setDraft({...draft, category: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Category" /></td>
                    <td className="p-4">
                      <div className="flex items-center gap-1">
                        <input type="number" value={draft.production_volume || ''} onChange={e => setDraft({...draft, production_volume: Number(e.target.value)})} className="w-24 border border-border rounded p-1.5 text-sm" placeholder="Vol" />
                        <span className="text-xs text-secondary">{draft.production_unit}</span>
                      </div>
                      {errors.production_volume && <div className="text-danger text-xs mt-1">{errors.production_volume}</div>}
                    </td>
                    <td className="p-4 text-right space-x-2">
                      <button onClick={handleSave} className="text-brand font-bold hover:underline">Save</button>
                      <button onClick={() => setEditingId(null)} className="text-secondary font-bold hover:underline">Cancel</button>
                    </td>
                  </tr>
                );
              }
              return (
                <tr key={prod.id} className="hover:bg-surface transition-colors">
                  <td className="p-4 font-medium text-foreground">{prod.name}</td>
                  <td className="p-4 text-secondary">{prod.category}</td>
                  <td className="p-4 text-secondary">{prod.production_volume} {prod.production_unit}</td>
                  <td className="p-4 text-right space-x-3">
                    {deleteConfirm === prod.id ? (
                      <span className="flex items-center justify-end gap-2">
                        <span className="text-xs text-danger font-bold">Delete this product?</span>
                        <button onClick={() => handleDelete(prod.id)} className="bg-danger text-white text-xs px-2 py-1 rounded">Yes</button>
                        <button onClick={() => setDeleteConfirm(null)} className="bg-surface border border-border text-xs px-2 py-1 rounded">No</button>
                      </span>
                    ) : (
                      <>
                        <button onClick={() => handleEdit(prod)} className="text-brand font-medium hover:underline text-[13px]">Edit</button>
                        <button onClick={() => handleDuplicate(prod)} className="text-brand font-medium hover:underline text-[13px]">Duplicate</button>
                        <button onClick={() => setDeleteConfirm(prod.id)} className="text-danger font-medium hover:underline text-[13px]">Delete</button>
                      </>
                    )}
                  </td>
                </tr>
              )
            })}
            {profile.products.length === 0 && !editingId && (
              <tr><td colSpan={4} className="p-8 text-center text-secondary">No products defined.</td></tr>
            )}
            {editingId && !profile.products.find(p => p.id === editingId) && draft && (
              <tr className="bg-brand-light/30">
                <td className="p-4">
                  <input value={draft.name} onChange={e => setDraft({...draft, name: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Name" />
                  {errors.name && <div className="text-danger text-xs mt-1">{errors.name}</div>}
                </td>
                <td className="p-4"><input value={draft.category} onChange={e => setDraft({...draft, category: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Category" /></td>
                <td className="p-4">
                  <div className="flex items-center gap-1">
                    <input type="number" value={draft.production_volume || ''} onChange={e => setDraft({...draft, production_volume: Number(e.target.value)})} className="w-24 border border-border rounded p-1.5 text-sm" placeholder="Vol" />
                    <span className="text-xs text-secondary">{draft.production_unit}</span>
                  </div>
                  {errors.production_volume && <div className="text-danger text-xs mt-1">{errors.production_volume}</div>}
                </td>
                <td className="p-4 text-right space-x-2">
                  <button onClick={handleSave} className="text-brand font-bold hover:underline">Save</button>
                  <button onClick={() => setEditingId(null)} className="text-secondary font-bold hover:underline">Cancel</button>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/Materials.tsx"] = """import { useState } from 'react';
import { useProfile } from '../context/ProfileContext';
import { generateId } from '../utils/id';
import { validateString, validateNumber } from '../utils/validation';
import type { RawMaterial } from '../types';

export const Materials = () => {
  const { profile, updateProfile } = useProfile();
  
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<RawMaterial | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);

  const totalMat = profile.raw_materials.reduce((acc, m) => acc + (m.quantity || 0), 0);

  const handleEdit = (mat: RawMaterial) => {
    setEditingId(mat.id);
    setDraft({ ...mat });
    setErrors({});
  };

  const handleSave = () => {
    if (!draft) return;
    const newErrors: Record<string, string> = {};
    const e1 = validateString(draft.name); if (e1) newErrors.name = e1;
    const e2 = validateNumber(draft.quantity); if (e2) newErrors.quantity = e2;
    const e3 = validateNumber(draft.unit_cost, true); if (e3) newErrors.unit_cost = e3;
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
    
    const isNew = !profile.raw_materials.find(p => p.id === draft.id);
    if (isNew) {
      updateProfile({ raw_materials: [...profile.raw_materials, draft] });
    } else {
      updateProfile({ raw_materials: profile.raw_materials.map(p => p.id === draft.id ? draft : p) });
    }
    setEditingId(null);
    setDraft(null);
  };

  const handleDelete = (id: string) => {
    updateProfile({ 
      raw_materials: profile.raw_materials.filter(p => p.id !== id),
      mappings: profile.mappings.filter(m => m.material_id !== id)
    });
    setDeleteConfirm(null);
  };

  const handleDuplicate = (mat: RawMaterial) => {
    const newMat = { ...mat, id: generateId(), name: `${mat.name} (Copy)` };
    updateProfile({ raw_materials: [...profile.raw_materials, newMat] });
  };

  const startNew = () => {
    const newMat: RawMaterial = { id: generateId(), name: '', grade: '', quantity: 0, unit: 'kg', unit_cost: 0, source_type: 'Virgin', supplier: '' };
    setEditingId(newMat.id);
    setDraft(newMat);
    setErrors({});
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-6xl">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Materials</h1>
          <p className="text-secondary mt-1 text-sm font-medium">{profile.raw_materials.length} materials · {totalMat} kg/mo total consumption</p>
        </div>
        <button onClick={startNew} className="bg-brand text-white px-4 py-2 rounded-md text-sm font-bold hover:bg-brand/90 transition-colors">+ Add Material</button>
      </div>

      <div className="bg-white border border-border rounded-xl overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-surface border-b border-border">
            <tr>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Material</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Grade</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Quantity</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Source</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {profile.raw_materials.map(mat => {
              if (editingId === mat.id && draft) {
                return (
                  <tr key={mat.id} className="bg-brand-light/30">
                    <td className="p-4">
                      <input value={draft.name} onChange={e => setDraft({...draft, name: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Name" />
                      {errors.name && <div className="text-danger text-xs mt-1">{errors.name}</div>}
                    </td>
                    <td className="p-4"><input value={draft.grade} onChange={e => setDraft({...draft, grade: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Grade" /></td>
                    <td className="p-4">
                      <div className="flex items-center gap-1">
                        <input type="number" value={draft.quantity || ''} onChange={e => setDraft({...draft, quantity: Number(e.target.value)})} className="w-24 border border-border rounded p-1.5 text-sm" placeholder="Qty" />
                        <span className="text-xs text-secondary">{draft.unit}</span>
                      </div>
                      {errors.quantity && <div className="text-danger text-xs mt-1">{errors.quantity}</div>}
                    </td>
                    <td className="p-4">
                      <select value={draft.source_type} onChange={e => setDraft({...draft, source_type: e.target.value})} className="border border-border rounded p-1.5 text-sm">
                        <option>Virgin</option><option>Recycled</option><option>Mixed</option>
                      </select>
                    </td>
                    <td className="p-4 text-right space-x-2">
                      <button onClick={handleSave} className="text-brand font-bold hover:underline">Save</button>
                      <button onClick={() => setEditingId(null)} className="text-secondary font-bold hover:underline">Cancel</button>
                    </td>
                  </tr>
                );
              }
              const isMapped = profile.mappings.some(m => m.material_id === mat.id);
              return (
                <tr key={mat.id} className="hover:bg-surface transition-colors">
                  <td className="p-4 font-medium text-foreground">{mat.name}</td>
                  <td className="p-4 text-secondary">{mat.grade}</td>
                  <td className="p-4 text-secondary">{mat.quantity} {mat.unit}</td>
                  <td className="p-4"><span className="bg-surface border border-border px-2 py-1 rounded text-xs font-medium text-secondary">{mat.source_type}</span></td>
                  <td className="p-4 text-right space-x-3">
                    {deleteConfirm === mat.id ? (
                      <span className="flex flex-col items-end gap-1">
                        {isMapped && <span className="text-xs text-warning font-bold">Mapped to products. Deleting removes mappings.</span>}
                        <span className="flex items-center gap-2">
                          <span className="text-xs text-danger font-bold">Delete this material?</span>
                          <button onClick={() => handleDelete(mat.id)} className="bg-danger text-white text-xs px-2 py-1 rounded">Yes</button>
                          <button onClick={() => setDeleteConfirm(null)} className="bg-surface border border-border text-xs px-2 py-1 rounded">No</button>
                        </span>
                      </span>
                    ) : (
                      <>
                        <button onClick={() => handleEdit(mat)} className="text-brand font-medium hover:underline text-[13px]">Edit</button>
                        <button onClick={() => handleDuplicate(mat)} className="text-brand font-medium hover:underline text-[13px]">Duplicate</button>
                        <button onClick={() => setDeleteConfirm(mat.id)} className="text-danger font-medium hover:underline text-[13px]">Delete</button>
                      </>
                    )}
                  </td>
                </tr>
              )
            })}
            {profile.raw_materials.length === 0 && !editingId && (
              <tr><td colSpan={5} className="p-8 text-center text-secondary">No materials defined.</td></tr>
            )}
            {editingId && !profile.raw_materials.find(p => p.id === editingId) && draft && (
              <tr className="bg-brand-light/30">
                <td className="p-4">
                  <input value={draft.name} onChange={e => setDraft({...draft, name: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Name" />
                  {errors.name && <div className="text-danger text-xs mt-1">{errors.name}</div>}
                </td>
                <td className="p-4"><input value={draft.grade} onChange={e => setDraft({...draft, grade: e.target.value})} className="w-full border border-border rounded p-1.5 text-sm" placeholder="Grade" /></td>
                <td className="p-4">
                  <div className="flex items-center gap-1">
                    <input type="number" value={draft.quantity || ''} onChange={e => setDraft({...draft, quantity: Number(e.target.value)})} className="w-24 border border-border rounded p-1.5 text-sm" placeholder="Qty" />
                    <span className="text-xs text-secondary">{draft.unit}</span>
                  </div>
                  {errors.quantity && <div className="text-danger text-xs mt-1">{errors.quantity}</div>}
                </td>
                <td className="p-4">
                  <select value={draft.source_type} onChange={e => setDraft({...draft, source_type: e.target.value})} className="border border-border rounded p-1.5 text-sm">
                    <option>Virgin</option><option>Recycled</option><option>Mixed</option>
                  </select>
                </td>
                <td className="p-4 text-right space-x-2">
                  <button onClick={handleSave} className="text-brand font-bold hover:underline">Save</button>
                  <button onClick={() => setEditingId(null)} className="text-secondary font-bold hover:underline">Cancel</button>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/WasteStreams.tsx"] = """import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useProfile } from '../context/ProfileContext';
import { generateId } from '../utils/id';
import { validateString, validateNumber } from '../utils/validation';
import { ArrowRight } from 'lucide-react';
import type { WasteStream } from '../types';

export const WasteStreams = () => {
  const { profile, updateProfile } = useProfile();
  const navigate = useNavigate();
  
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<WasteStream | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);
  const [showAdvanced, setShowAdvanced] = useState(false);

  const totalWaste = profile.waste_streams.reduce((acc, w) => acc + (w.quantity || 0), 0);

  const handleEdit = (ws: WasteStream) => {
    setEditingId(ws.id);
    setDraft({ ...ws });
    setErrors({});
    setShowAdvanced(false);
  };

  const handleSave = () => {
    if (!draft) return;
    const newErrors: Record<string, string> = {};
    const e1 = validateString(draft.name); if (e1) newErrors.name = e1;
    const e2 = validateNumber(draft.quantity); if (e2) newErrors.quantity = e2;
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
    
    // Cleanup if UNPROCESSED
    if (draft.processing_status === 'UNPROCESSED') {
      draft.processing_operations = [];
    }

    const isNew = !profile.waste_streams.find(p => p.id === draft.id);
    if (isNew) {
      updateProfile({ waste_streams: [...profile.waste_streams, draft] });
    } else {
      updateProfile({ waste_streams: profile.waste_streams.map(p => p.id === draft.id ? draft : p) });
    }
    setEditingId(null);
    setDraft(null);
  };

  const handleDelete = (id: string) => {
    updateProfile({ waste_streams: profile.waste_streams.filter(p => p.id !== id) });
    setDeleteConfirm(null);
  };

  const startNew = () => {
    const newWs: WasteStream = { id: generateId(), name: '', source_process: '', material: '', quantity: 0, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '', current_sale_value: 0, disposal_cost: 0, transport_cost: 0 };
    setEditingId(newWs.id);
    setDraft(newWs);
    setErrors({});
    setShowAdvanced(false);
  };

  const analyze = (id: string) => {
    navigate(`/app/recommendation?waste_id=${id}`);
  };

  const renderEditForm = () => {
    if (!draft) return null;
    return (
      <tr className="bg-brand-light/30 border-b border-border">
        <td colSpan={7} className="p-6">
          <div className="space-y-6">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="col-span-2">
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Waste Name</label>
                <input value={draft.name} onChange={e => setDraft({...draft, name: e.target.value})} className="w-full bg-white border border-border rounded p-2 text-sm focus:border-brand" />
                {errors.name && <div className="text-danger text-xs mt-1">{errors.name}</div>}
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Quantity (kg/mo)</label>
                <input type="number" value={draft.quantity || ''} onChange={e => setDraft({...draft, quantity: Number(e.target.value)})} className="w-full bg-white border border-border rounded p-2 text-sm focus:border-brand" />
                {errors.quantity && <div className="text-danger text-xs mt-1">{errors.quantity}</div>}
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Processing Status</label>
                <select value={draft.processing_status} onChange={e => setDraft({...draft, processing_status: e.target.value})} className="w-full bg-white border border-border rounded p-2 text-sm font-bold text-foreground">
                  <option value="UNPROCESSED">UNPROCESSED</option>
                  <option value="PARTIALLY PROCESSED">PARTIALLY PROCESSED</option>
                  <option value="PROCESSED">PROCESSED</option>
                </select>
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Material</label>
                <input value={draft.material} onChange={e => setDraft({...draft, material: e.target.value})} className="w-full bg-white border border-border rounded p-2 text-sm focus:border-brand" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Source Process</label>
                <input value={draft.source_process} onChange={e => setDraft({...draft, source_process: e.target.value})} className="w-full bg-white border border-border rounded p-2 text-sm focus:border-brand" />
              </div>
            </div>

            {draft.processing_status !== 'UNPROCESSED' && (
              <div className="bg-white p-4 rounded border border-border">
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Operations (comma separated)</label>
                <input value={draft.processing_operations.join(', ')} onChange={e => setDraft({...draft, processing_operations: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)})} className="w-full bg-surface border border-border rounded p-2 text-sm" placeholder="e.g. Sorting, Washing" />
              </div>
            )}

            <div>
              <button onClick={() => setShowAdvanced(!showAdvanced)} className="text-brand text-xs font-bold hover:underline">
                {showAdvanced ? '- Hide Condition & Recovery Details' : '+ Show Condition & Recovery Details'}
              </button>
              {showAdvanced && (
                <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 p-4 border border-border rounded bg-white">
                  <div>
                    <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Contamination</label>
                    <select value={draft.contamination} onChange={e => setDraft({...draft, contamination: e.target.value})} className="w-full border border-border rounded p-2 text-sm"><option>Low</option><option>Medium</option><option>High</option></select>
                  </div>
                  <div>
                    <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Mixed Material</label>
                    <select value={draft.mixed_material} onChange={e => setDraft({...draft, mixed_material: e.target.value})} className="w-full border border-border rounded p-2 text-sm"><option>No</option><option>Yes</option></select>
                  </div>
                  <div className="col-span-2">
                    <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Current Recovery Method</label>
                    <input value={draft.current_recovery} onChange={e => setDraft({...draft, current_recovery: e.target.value})} className="w-full border border-border rounded p-2 text-sm" />
                  </div>
                </div>
              )}
            </div>

            <div className="flex justify-end gap-3 pt-4">
              <button onClick={() => setEditingId(null)} className="text-secondary font-bold hover:underline px-4">Cancel</button>
              <button onClick={handleSave} className="bg-brand text-white font-bold px-6 py-2 rounded hover:bg-brand/90 transition-colors">Save Waste Stream</button>
            </div>
          </div>
        </td>
      </tr>
    );
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-[1400px]">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Waste Streams</h1>
          <p className="text-secondary mt-1 text-sm font-medium">{profile.waste_streams.length} streams · {totalWaste} kg/mo total waste</p>
        </div>
        <button onClick={startNew} className="bg-brand text-white px-4 py-2 rounded-md text-sm font-bold hover:bg-brand/90 transition-colors">+ Add Waste Stream</button>
      </div>

      <div className="bg-white border border-border rounded-xl overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-surface border-b border-border">
            <tr>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Waste Name</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Process / Material</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Quantity</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest">Status</th>
              <th className="p-4 font-bold text-[11px] text-secondary uppercase tracking-widest text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {profile.waste_streams.map(ws => {
              if (editingId === ws.id) return renderEditForm();
              return (
                <tr key={ws.id} className="hover:bg-surface transition-colors">
                  <td className="p-4 font-bold text-foreground">{ws.name}</td>
                  <td className="p-4 text-secondary">
                    <div>{ws.source_process}</div>
                    <div className="text-xs font-medium text-foreground">{ws.material}</div>
                  </td>
                  <td className="p-4 font-medium">{ws.quantity} kg/mo</td>
                  <td className="p-4"><span className="bg-surface border border-border px-2 py-1 rounded text-xs font-bold text-foreground">{ws.processing_status}</span></td>
                  <td className="p-4 text-right space-x-3">
                    {deleteConfirm === ws.id ? (
                      <span className="flex items-center justify-end gap-2">
                        <span className="text-xs text-danger font-bold">Delete this waste stream?</span>
                        <button onClick={() => handleDelete(ws.id)} className="bg-danger text-white text-xs px-2 py-1 rounded">Yes</button>
                        <button onClick={() => setDeleteConfirm(null)} className="bg-surface border border-border text-xs px-2 py-1 rounded">No</button>
                      </span>
                    ) : (
                      <div className="flex items-center justify-end gap-4">
                        <button onClick={() => handleEdit(ws)} className="text-secondary font-medium hover:text-foreground text-[13px]">Edit</button>
                        <button onClick={() => setDeleteConfirm(ws.id)} className="text-danger font-medium hover:text-red-700 text-[13px]">Delete</button>
                        <button onClick={() => analyze(ws.id)} className="text-brand font-bold flex items-center gap-1 hover:underline text-[13px]">
                          Analyze Opportunity <ArrowRight className="w-3 h-3"/>
                        </button>
                      </div>
                    )}
                  </td>
                </tr>
              )
            })}
            {profile.waste_streams.length === 0 && !editingId && (
              <tr><td colSpan={5} className="p-8 text-center text-secondary">No waste streams defined.</td></tr>
            )}
            {editingId && !profile.waste_streams.find(p => p.id === editingId) && renderEditForm()}
          </tbody>
        </table>
      </div>
    </div>
  );
};
"""

code["frontend/src/pages/RecommendationView.tsx"] = """import { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { ExternalLink, CheckCircle2, AlertCircle, AlertTriangle } from 'lucide-react';
import { analyzeWaste } from '../services/api';
import { useProfile } from '../context/ProfileContext';
import type { ApiResponse } from '../types';

export const RecommendationView = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { profile } = useProfile();
  const wasteId = searchParams.get('waste_id');

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<{status: number, message: string} | null>(null);
  const [data, setData] = useState<ApiResponse | null>(null);

  const targetWaste = profile.waste_streams.find(w => w.id === wasteId);

  useEffect(() => {
    if (!targetWaste) {
      setLoading(false);
      return;
    }

    const payload = {
      industry: profile.industry_sector,
      process: targetWaste.source_process,
      material: targetWaste.material,
      waste_type: targetWaste.name,
      quantity_kg_month: targetWaste.quantity,
      location: profile.location
    };

    const fetchData = async () => {
      try {
        const res = await analyzeWaste(payload);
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
  }, [wasteId, profile, targetWaste]);

  if (!targetWaste) {
    return (
       <div className="bg-white border border-border p-12 text-center rounded-xl max-w-2xl mx-auto mt-20">
         <div className="text-xl font-bold text-foreground mb-4">Waste stream not found.</div>
         <button onClick={() => navigate('/app/waste')} className="bg-surface border border-border px-6 py-2 rounded text-foreground font-bold hover:bg-border transition-colors">Back to Waste Streams</button>
       </div>
    );
  }

  if (loading) return <div className="py-32 text-center text-secondary font-bold text-lg">Analyzing industrial context...</div>;
  if (error) return (
     <div className="bg-white border border-border p-12 text-center rounded-xl max-w-2xl mx-auto mt-20">
       <div className="text-2xl font-bold text-foreground mb-4">{error.status === 404 ? 'No viable pathway identified' : 'Analysis Error'}</div>
       <p className="text-secondary">{error.message}</p>
       <button onClick={() => navigate('/app/waste')} className="mt-8 bg-surface border border-border px-6 py-2 rounded text-foreground font-bold hover:bg-border transition-colors">Back to Waste Streams</button>
     </div>
  );
  if (!data) return null;

  const rec = data.recommendations[0];

  return (
    <div className="space-y-8 animate-in fade-in duration-700 pb-20 max-w-[1200px] mx-auto">
      <div className="mb-6 flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-bold text-foreground mb-2">Opportunity Analysis</h1>
          <div className="text-sm font-bold text-secondary">
            {targetWaste.material} · {targetWaste.source_process} · {targetWaste.name}
          </div>
        </div>
        <button onClick={() => navigate('/app/waste')} className="text-brand font-bold hover:underline text-sm">← Back to Waste Streams</button>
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
                      {ev.evidence_status || 'STATUS NOT AVAILABLE'}
                    </div>
                    <h4 className="text-base font-bold text-foreground mb-2">{ev.title}</h4>
                    {ev.doi ? (
                      <div className="text-xs text-secondary font-mono mb-4">DOI: {ev.doi}</div>
                    ) : (
                      <div className="text-xs text-secondary font-mono mb-4">DOI: Not available</div>
                    )}
                    {ev.url ? (
                      <a href={ev.url} target="_blank" rel="noreferrer" className="inline-flex items-center text-sm font-bold text-brand hover:underline transition-all mt-2">
                        View source <ExternalLink className="w-4 h-4 ml-1.5" />
                      </a>
                    ) : ev.doi ? (
                      <a href={`https://doi.org/${ev.doi}`} target="_blank" rel="noreferrer" className="inline-flex items-center text-sm font-bold text-brand hover:underline transition-all mt-2">
                        View source <ExternalLink className="w-4 h-4 ml-1.5" />
                      </a>
                    ) : null}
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

code["frontend/src/pages/Evidence.tsx"] = """import { useState } from 'react';
import { ExternalLink, Search, Filter, X } from 'lucide-react';

export const Evidence = () => {
  const allRecords = [
    { title: "Analysis of Impact and Tensile Properties of Recycled Polypropylene", material: "PP", doi: "10.5923/j.ijme.20170706.03", status: "PEER-REVIEWED", source: "Journal of Mechanical Engineering", text: "In this study, recycled polypropylene was blended in various ratios with virgin PP to observe..." },
    { title: "Blending Recycled High-Density Polyethylene HDPE (rHDPE) with Virgin (vHDPE) as an Effective Approach to Improve the Mechanical Properties", material: "HDPE", doi: "10.3390/recycling8010002", status: "PEER-REVIEWED", source: "Recycling", text: "The effects of incorporating rHDPE into vHDPE matrix on thermal and mechanical properties..." }
  ];

  const [search, setSearch] = useState('');
  const [filterMat, setFilterMat] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [selectedEv, setSelectedEv] = useState<any>(null);

  const filtered = allRecords.filter(r => {
    if (search && !r.title.toLowerCase().includes(search.toLowerCase()) && !r.doi.toLowerCase().includes(search.toLowerCase())) return false;
    if (filterMat && r.material !== filterMat) return false;
    if (filterStatus && r.status !== filterStatus) return false;
    return true;
  });

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-[1000px] relative">
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Scientific Evidence</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Scientific evidence records supporting transformation pathways.</p>
      </div>

      <div className="flex flex-col md:flex-row gap-4 mb-6 bg-surface border border-border p-4 rounded-xl">
         <div className="flex-1 bg-white border border-border rounded-md px-4 flex items-center gap-2">
           <Search className="w-4 h-4 text-muted" />
           <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search title or DOI..." className="w-full py-2.5 text-sm outline-none bg-transparent" />
         </div>
         <select value={filterMat} onChange={e=>setFilterMat(e.target.value)} className="bg-white border border-border px-4 py-2.5 rounded-md text-sm font-bold text-foreground">
           <option value="">All Materials</option>
           <option value="PP">PP</option>
           <option value="HDPE">HDPE</option>
         </select>
         <select value={filterStatus} onChange={e=>setFilterStatus(e.target.value)} className="bg-white border border-border px-4 py-2.5 rounded-md text-sm font-bold text-foreground">
           <option value="">All Statuses</option>
           <option value="PEER-REVIEWED">Peer Reviewed</option>
           <option value="UNVERIFIED">Unverified</option>
         </select>
      </div>

      <div className="grid gap-6">
        {filtered.map((r, i) => (
          <div key={i} className="bg-white border border-border p-8 rounded-xl flex flex-col md:flex-row justify-between items-start md:items-center gap-6 card-hover cursor-pointer" onClick={() => setSelectedEv(r)}>
            <div className="flex-1">
               <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-3 inline-block px-2 py-1 bg-brand-light rounded">
                 {r.status || 'STATUS NOT AVAILABLE'}
               </div>
               <h3 className="text-lg font-bold text-foreground mb-2 leading-snug">{r.title}</h3>
               <div className="flex items-center gap-6 text-xs text-secondary font-medium mt-4">
                 <span><span className="font-bold text-foreground">Material:</span> {r.material || 'Not available'}</span>
                 <span className="font-mono"><span className="font-bold text-foreground font-sans">DOI:</span> {r.doi || 'Not available'}</span>
               </div>
            </div>
            <a href={r.doi ? `https://doi.org/${r.doi}` : '#'} onClick={e => e.stopPropagation()} target="_blank" rel="noreferrer" className="flex items-center gap-2 border-b-2 border-brand pb-1 text-sm text-brand font-bold hover:text-brand-light transition-all shrink-0 uppercase tracking-widest">
               Open Source <ExternalLink className="w-4 h-4" />
            </a>
          </div>
        ))}
        {filtered.length === 0 && (
          <div className="bg-white border border-border rounded-xl p-12 text-center text-secondary">
            No evidence records match your filters.
          </div>
        )}
      </div>

      {selectedEv && (
        <div className="fixed inset-0 bg-foreground/20 backdrop-blur-sm z-50 flex items-center justify-center p-6">
          <div className="bg-white border border-border rounded-xl shadow-2xl max-w-3xl w-full max-h-[85vh] flex flex-col">
             <div className="p-6 border-b border-border flex justify-between items-start">
                <div>
                   <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-2 inline-block px-2 py-1 bg-brand-light rounded">
                     {selectedEv.status || 'STATUS NOT AVAILABLE'}
                   </div>
                   <h2 className="text-xl font-bold text-foreground">{selectedEv.title}</h2>
                </div>
                <button onClick={() => setSelectedEv(null)} className="p-2 hover:bg-surface rounded-md"><X className="w-5 h-5"/></button>
             </div>
             <div className="p-6 overflow-y-auto flex-1 space-y-6">
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-surface p-4 rounded border border-border">
                    <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Material</div>
                    <div className="text-sm font-bold text-foreground">{selectedEv.material || 'Not available'}</div>
                  </div>
                  <div className="bg-surface p-4 rounded border border-border">
                    <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Source Quality</div>
                    <div className="text-sm font-bold text-foreground">{selectedEv.source || 'Not available'}</div>
                  </div>
                </div>
                <div>
                  <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Evidence Text</div>
                  <p className="text-sm text-foreground leading-relaxed bg-surface p-6 rounded border border-border">
                    {selectedEv.text || 'Text not available.'}
                  </p>
                </div>
             </div>
             <div className="p-6 border-t border-border bg-surface rounded-b-xl flex justify-between items-center">
                <div className="text-xs font-mono text-secondary">DOI: {selectedEv.doi || 'Not available'}</div>
                {selectedEv.doi && (
                  <a href={`https://doi.org/${selectedEv.doi}`} target="_blank" rel="noreferrer" className="bg-brand text-white text-sm font-bold px-4 py-2 rounded flex items-center gap-2 hover:bg-brand/90">
                    Open Source <ExternalLink className="w-4 h-4"/>
                  </a>
                )}
             </div>
          </div>
        </div>
      )}
    </div>
  );
};
"""

import os
for filepath, content in code.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Fixes implemented successfully.")
