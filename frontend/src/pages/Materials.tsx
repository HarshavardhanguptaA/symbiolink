import { useState } from 'react';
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
          <span className="kicker">My industry</span>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Raw materials</h1>
          <p className="text-secondary mt-1 text-sm font-medium">{profile.raw_materials.length} materials in inventory</p>
        </div>
        <button onClick={startNew} className="bg-brand text-white px-4 py-2 rounded-sm text-sm font-bold hover:bg-brand/90 transition-colors">+ Add Material</button>
      </div>

      <div className="bg-background border border-border rounded-sm overflow-hidden">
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
                      <select aria-label="source type" value={draft.source_type} onChange={e => setDraft({...draft, source_type: e.target.value})} className="border border-border rounded p-1.5 text-sm">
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
                  <select aria-label="source type" value={draft.source_type} onChange={e => setDraft({...draft, source_type: e.target.value})} className="border border-border rounded p-1.5 text-sm">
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
