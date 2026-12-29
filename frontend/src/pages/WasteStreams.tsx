import { useState } from 'react';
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
    navigate(`/app/ai-matching?waste_id=${id}`);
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
                <input aria-label="Waste Name" value={draft.name} onChange={e => setDraft({...draft, name: e.target.value})} className="w-full bg-background border border-border rounded p-2 text-sm focus:border-brand" />
                {errors.name && <div className="text-danger text-xs mt-1">{errors.name}</div>}
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Quantity (kg/mo)</label>
                <input aria-label="Quantity (kg/mo)" type="number" value={draft.quantity || ''} onChange={e => setDraft({...draft, quantity: Number(e.target.value)})} className="w-full bg-background border border-border rounded p-2 text-sm focus:border-brand" />
                {errors.quantity && <div className="text-danger text-xs mt-1">{errors.quantity}</div>}
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Processing Status</label>
                <select aria-label="Processing Status" value={draft.processing_status} onChange={e => setDraft({...draft, processing_status: e.target.value})} className="w-full bg-background border border-border rounded p-2 text-sm font-bold text-foreground">
                  <option value="UNPROCESSED">UNPROCESSED</option>
                  <option value="PARTIALLY PROCESSED">PARTIALLY PROCESSED</option>
                  <option value="PROCESSED">PROCESSED</option>
                </select>
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Material</label>
                <input aria-label="Material" value={draft.material} onChange={e => setDraft({...draft, material: e.target.value})} className="w-full bg-background border border-border rounded p-2 text-sm focus:border-brand" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Source Process</label>
                <input aria-label="Source Process" value={draft.source_process} onChange={e => setDraft({...draft, source_process: e.target.value})} className="w-full bg-background border border-border rounded p-2 text-sm focus:border-brand" />
              </div>
            </div>

            {draft.processing_status !== 'UNPROCESSED' && (
              <div className="bg-background p-4 rounded border border-border">
                <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-2">Processing Operations (comma separated)</label>
                <input aria-label="Processing Operations (comma separated)" value={draft.processing_operations.join(', ')} onChange={e => setDraft({...draft, processing_operations: e.target.value.split(',').map(s=>s.trim()).filter(Boolean)})} className="w-full bg-surface border border-border rounded p-2 text-sm" placeholder="e.g. Sorting, Washing" />
              </div>
            )}

            <div>
              <button onClick={() => setShowAdvanced(!showAdvanced)} className="text-brand text-xs font-bold hover:underline">
                {showAdvanced ? '- Hide Condition & Recovery Details' : '+ Show Condition & Recovery Details'}
              </button>
              {showAdvanced && (
                <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 p-4 border border-border rounded bg-background">
                  <div>
                    <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Contamination</label>
                    <select aria-label="Contamination" value={draft.contamination} onChange={e => setDraft({...draft, contamination: e.target.value})} className="w-full border border-border rounded p-2 text-sm"><option>Low</option><option>Medium</option><option>High</option></select>
                  </div>
                  <div>
                    <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Mixed Material</label>
                    <select aria-label="Mixed Material" value={draft.mixed_material} onChange={e => setDraft({...draft, mixed_material: e.target.value})} className="w-full border border-border rounded p-2 text-sm"><option>No</option><option>Yes</option></select>
                  </div>
                  <div className="col-span-2">
                    <label className="text-[11px] font-bold text-secondary uppercase tracking-widest block mb-1">Current Recovery Method</label>
                    <input aria-label="Current Recovery Method" value={draft.current_recovery} onChange={e => setDraft({...draft, current_recovery: e.target.value})} className="w-full border border-border rounded p-2 text-sm" />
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
          <span className="kicker">My industry</span>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Waste Streams</h1>
          <p className="text-secondary mt-1 text-sm font-medium">{profile.waste_streams.length} streams · {totalWaste} kg/mo total waste</p>
        </div>
        <button onClick={startNew} className="bg-brand text-white px-4 py-2 rounded-sm text-sm font-bold hover:bg-brand/90 transition-colors">+ Add Waste Stream</button>
      </div>

      <div className="bg-background border border-border rounded-sm overflow-hidden">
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
                  <td className="p-4 font-bold text-foreground">{ws.name}<div className="text-xs text-secondary">{ws.physical_form || "Unknown form"} · Contamination: {ws.contamination || "Unknown"}</div></td>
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
