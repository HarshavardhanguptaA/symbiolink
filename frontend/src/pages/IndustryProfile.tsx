import { useState } from 'react';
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
          <span className="kicker">My industry</span>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Industry Profile</h1>
          <p className="text-secondary mt-1 text-sm font-medium">Manage your facility details.</p>
        </div>
        {!editing ? (
          <button onClick={() => { setDraft(profile); setEditing(true); }} className="bg-background border border-border px-4 py-2 rounded text-sm font-bold text-foreground hover:bg-surface transition-colors">Edit Profile</button>
        ) : (
          <div className="flex gap-2">
            <button onClick={() => { setEditing(false); setErrors({}); }} className="bg-surface border border-border px-4 py-2 rounded text-sm font-bold text-foreground hover:bg-border transition-colors">Cancel</button>
            <button onClick={handleSave} className="bg-brand text-white px-4 py-2 rounded text-sm font-bold hover:bg-brand/90 transition-colors">Save Changes</button>
          </div>
        )}
      </div>

      <div className="bg-background border border-border rounded-sm p-8 space-y-8">
        <div className="grid grid-cols-2 gap-8">
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Company Name</div>
            {editing ? (
              <div>
                <input aria-label="company name" value={draft.company_name} onChange={e => setDraft({...draft, company_name: e.target.value})} className="w-full bg-background border border-border p-2 rounded text-sm outline-none focus:border-brand" />
                {errors.company_name && <div className="text-danger text-xs mt-1">{errors.company_name}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.company_name}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Industry Sector</div>
            {editing ? (
              <div>
                <select aria-label="industry sector" value={draft.industry_sector} onChange={e => setDraft({...draft, industry_sector: e.target.value})} className="w-full bg-background border border-border p-2 rounded text-sm outline-none focus:border-brand">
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
                <input aria-label="location" value={draft.location} onChange={e => setDraft({...draft, location: e.target.value})} className="w-full bg-background border border-border p-2 rounded text-sm outline-none focus:border-brand" />
                {errors.location && <div className="text-danger text-xs mt-1">{errors.location}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.location}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Company Size</div>
            {editing ? (
              <select aria-label="company size" value={draft.company_size} onChange={e => setDraft({...draft, company_size: e.target.value})} className="w-full bg-background border border-border p-2 rounded text-sm outline-none focus:border-brand">
                 <option>Micro</option><option>Small</option><option>Medium</option><option>Large</option>
              </select>
            ) : <div className="text-base font-medium text-foreground">{profile.company_size}</div>}
          </div>
          <div>
            <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Production Capacity</div>
            {editing ? (
              <div>
                <input aria-label="production capacity" type="number" value={draft.production_capacity} onChange={e => setDraft({...draft, production_capacity: Number(e.target.value)})} className="w-full bg-background border border-border p-2 rounded text-sm outline-none focus:border-brand" />
                {errors.production_capacity && <div className="text-danger text-xs mt-1">{errors.production_capacity}</div>}
              </div>
            ) : <div className="text-base font-medium text-foreground">{profile.production_capacity} {profile.production_unit}</div>}
          </div>
        </div>
      </div>
      
      <section className="study"><small>Manufacturing context</small><h2>Reported processes</h2><p>{[...new Set(profile.waste_streams.map(w=>w.source_process).filter(Boolean))].join(" · ") || "Process details unavailable"}</p><p>Equipment capability records are unavailable.</p></section>
      <div className="grid grid-cols-2 gap-6">
         <div className="bg-surface border border-border rounded-sm p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Products</h3>
            <div className="text-2xl font-bold text-brand">{profile.products.length}</div>
         </div>
         <div className="bg-surface border border-border rounded-sm p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Materials</h3>
            <div className="text-2xl font-bold text-brand">{profile.raw_materials.length}</div>
         </div>
         <div className="bg-surface border border-border rounded-sm p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Waste Streams</h3>
            <div className="text-2xl font-bold text-brand">{profile.waste_streams.length}</div>
         </div>
         <div className="bg-surface border border-border rounded-sm p-6">
            <h3 className="text-sm font-bold text-foreground mb-4">Mappings</h3>
            <div className="text-2xl font-bold text-brand">{profile.mappings.length}</div>
         </div>
      </div>
    </div>
  );
};
