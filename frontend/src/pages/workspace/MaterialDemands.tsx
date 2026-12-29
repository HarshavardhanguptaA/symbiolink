import { useState } from "react";
import { useProfile } from "../../context/ProfileContext";
import { generateId } from "../../utils/id";
import { validateNumber, validateString } from "../../utils/validation";
import type { MaterialDemand } from "../../types";
import {
  ConfirmationDialog,
  PrimaryButton,
  SecondaryButton,
  StatusIndicator,
  WorkspaceEmpty,
  WorkspacePageHeader,
} from "../../components/workspace/WorkspaceUI";

export function MaterialDemands() {
  const { profile, updateProfile } = useProfile();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<MaterialDemand | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const startNew = () => {
    const item: MaterialDemand = {
      id: generateId(),
      material: "",
      required_quantity_min: 0,
      required_quantity_max: 0,
      unit: "kg",
      acceptable_forms: [],
      acceptable_processing_states: [],
      max_contamination: "Low",
      intended_application: "",
      processing_requirements: [],
    };
    setEditingId(item.id);
    setDraft(item);
    setErrors({});
  };

  const handleEdit = (d: MaterialDemand) => {
    setEditingId(d.id);
    setDraft({ ...d });
    setErrors({});
  };

  const handleSave = () => {
    if (!draft) return;
    const errs: Record<string, string> = {};
    const e1 = validateString(draft.material);
    if (e1) errs.material = e1;
    const e2 = validateNumber(draft.required_quantity_min);
    if (e2) errs.min = e2;
    const e3 = validateNumber(draft.required_quantity_max);
    if (e3) errs.max = e3;
    if (!e2 && !e3 && draft.required_quantity_max < draft.required_quantity_min) {
      errs.max = "Maximum cannot be less than minimum";
    }
    if (Object.keys(errs).length > 0) {
      setErrors(errs);
      return;
    }

    const exists = profile.material_demands.some((d) => d.id === draft.id);
    updateProfile({
      material_demands: exists
        ? profile.material_demands.map((d) => (d.id === draft.id ? draft : d))
        : [...profile.material_demands, draft],
    });
    setEditingId(null);
    setDraft(null);
  };

  const confirmDelete = () => {
    if (!deleteId) return;
    updateProfile({
      material_demands: profile.material_demands.filter((d) => d.id !== deleteId),
    });
    setDeleteId(null);
  };

  const count = profile.material_demands.length;

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        section="My industry"
        title="Material demands"
        description={`${count} ${count === 1 ? "material demand" : "material demands"} recorded for incoming recovered feedstock.`}
        actions={<PrimaryButton onClick={startNew}>+ Add Demand</PrimaryButton>}
      />

      {editingId && draft && (
        <div className="ws-panel space-y-4">
          <h2 className="text-base font-bold">
            {profile.material_demands.some((d) => d.id === draft.id)
              ? "Edit Material Demand"
              : "New Material Demand"}
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="md:col-span-2 ws-field">
              <label className="ws-field__label">Material Required *</label>
              <input
                value={draft.material}
                onChange={(e) => setDraft({ ...draft, material: e.target.value })}
                placeholder="e.g. Recycled HDPE"
                className="p-2 text-sm"
              />
              {errors.material && (
                <div className="ws-field__error">{errors.material}</div>
              )}
            </div>
            <div className="ws-field">
              <label className="ws-field__label">Min Quantity ({draft.unit}) *</label>
              <input
                type="number"
                value={draft.required_quantity_min || ""}
                onChange={(e) =>
                  setDraft({
                    ...draft,
                    required_quantity_min: Number(e.target.value),
                  })
                }
                className="p-2 text-sm"
              />
              {errors.min && <div className="ws-field__error">{errors.min}</div>}
            </div>
            <div className="ws-field">
              <label className="ws-field__label">Max Quantity ({draft.unit}) *</label>
              <input
                type="number"
                value={draft.required_quantity_max || ""}
                onChange={(e) =>
                  setDraft({
                    ...draft,
                    required_quantity_max: Number(e.target.value),
                  })
                }
                className="p-2 text-sm"
              />
              {errors.max && <div className="ws-field__error">{errors.max}</div>}
            </div>
            <div className="ws-field">
              <label className="ws-field__label">Intended Application</label>
              <input
                value={draft.intended_application}
                onChange={(e) =>
                  setDraft({ ...draft, intended_application: e.target.value })
                }
                placeholder="e.g. Injection molded crates"
                className="p-2 text-sm"
              />
            </div>
            <div className="ws-field">
              <label className="ws-field__label">Max Contamination</label>
              <select
                value={draft.max_contamination}
                onChange={(e) =>
                  setDraft({ ...draft, max_contamination: e.target.value })
                }
                className="p-2 text-sm"
              >
                <option value="Low">Low</option>
                <option value="Medium">Medium</option>
                <option value="High">High</option>
              </select>
            </div>
            <div className="md:col-span-2 ws-field">
              <label className="ws-field__label">
                Accepted Forms (comma separated)
              </label>
              <input
                value={draft.acceptable_forms.join(", ")}
                onChange={(e) =>
                  setDraft({
                    ...draft,
                    acceptable_forms: e.target.value
                      .split(",")
                      .map((s) => s.trim())
                      .filter(Boolean),
                  })
                }
                placeholder="e.g. Regrind, Pellets"
                className="p-2 text-sm"
              />
            </div>
          </div>
          <div className="flex justify-end gap-2">
            <SecondaryButton
              onClick={() => {
                setEditingId(null);
                setDraft(null);
              }}
            >
              Cancel
            </SecondaryButton>
            <PrimaryButton onClick={handleSave}>Save Demand</PrimaryButton>
          </div>
        </div>
      )}

      {count === 0 && !editingId ? (
        <WorkspaceEmpty
          title="No material demands recorded"
          description="Add incoming material specifications to document what recovered feedstock your facility can accept."
          action={<PrimaryButton onClick={startNew}>+ Add Demand</PrimaryButton>}
        />
      ) : (
        <div className="ws-table-wrap">
          <table className="ws-table">
            <thead>
              <tr>
                <th>Material Required</th>
                <th>Quantity Range</th>
                <th>Accepted Forms</th>
                <th>Processing Requirements</th>
                <th>Max Contamination</th>
                <th className="text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {profile.material_demands.map((d) => (
                <tr key={d.id}>
                  <td>
                    <div className="font-semibold">{d.material}</div>
                    <div className="text-xs text-secondary">
                      {d.intended_application || "Application unspecified"}
                    </div>
                  </td>
                  <td>
                    {d.required_quantity_min}–{d.required_quantity_max} {d.unit}
                  </td>
                  <td>
                    {d.acceptable_forms.length > 0 ? (
                      d.acceptable_forms.join(", ")
                    ) : (
                      <StatusIndicator tone="neutral">Unspecified</StatusIndicator>
                    )}
                  </td>
                  <td>
                    {[...d.acceptable_processing_states, ...d.processing_requirements]
                      .length > 0 ? (
                      [
                        ...d.acceptable_processing_states,
                        ...d.processing_requirements,
                      ].join(", ")
                    ) : (
                      <StatusIndicator tone="neutral">Unspecified</StatusIndicator>
                    )}
                  </td>
                  <td>
                    {d.max_contamination ? (
                      <StatusIndicator tone="info">
                        {d.max_contamination}
                      </StatusIndicator>
                    ) : (
                      <StatusIndicator tone="neutral">Unspecified</StatusIndicator>
                    )}
                  </td>
                  <td className="text-right space-x-3 whitespace-nowrap">
                    <button
                      type="button"
                      onClick={() => handleEdit(d)}
                      className="text-brand font-semibold text-xs hover:underline"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeleteId(d.id)}
                      className="text-danger font-semibold text-xs hover:underline"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmationDialog
        open={Boolean(deleteId)}
        title="Delete material demand"
        message="Are you sure you want to delete this material demand record?"
        confirmLabel="Delete"
        destructive
        onConfirm={confirmDelete}
        onCancel={() => setDeleteId(null)}
      />
    </div>
  );
}
