import { useState } from 'react';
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
          <span className="kicker">My industry</span>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Products &amp; processes</h1>
          <p className="text-secondary mt-1 text-sm font-medium">
            {profile.products.length}{" "}
            {profile.products.length === 1 ? "product" : "products"} in this facility
          </p>
        </div>
        <button onClick={startNew} className="bg-brand text-white px-4 py-2 rounded-sm text-sm font-bold hover:bg-brand/90 transition-colors">+ Add Product</button>
      </div>

      <div className="bg-background border border-border rounded-sm overflow-hidden">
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
                  <td className="p-4 font-medium text-foreground">{prod.name}<div className="text-xs text-secondary">{profile.mappings.filter(m => m.product_id === prod.id).map(m => profile.raw_materials.find(r => r.id === m.material_id)?.name).filter(Boolean).join(' · ') || 'No linked raw material'}</div></td>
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
