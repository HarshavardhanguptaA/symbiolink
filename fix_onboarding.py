import os

filepath = 'frontend/src/pages/Onboarding.tsx'

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace runReviewValidation to return errors and warnings instead of setting state
new_run_review = """  const getReviewValidation = () => {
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
  };"""

# Replace the runReviewValidation function
import re
content = re.sub(r'  const runReviewValidation = \(\) => \{[\s\S]*?  \};\n', new_run_review + '\n', content)

# Define the new step 7 render
step_7_render = """    if (currentStep === 7) {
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
                <button onClick={() => setCurrentStep(1)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-white hover:bg-border transition-colors">Edit</button>
              </div>
              <div className="bg-white border border-border p-6 grid grid-cols-2 gap-y-4 gap-x-8 text-sm">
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
                <button onClick={() => setCurrentStep(2)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-white hover:bg-border transition-colors">Edit Products</button>
              </div>
              <div className="font-bold text-sm mb-4">{profile.products.length} Products • {totalProd} units/month total</div>
              <div className="space-y-4">
                {profile.products.map(p => (
                  <div key={p.id} className="bg-white border border-border p-4 text-sm flex justify-between items-center">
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
                <button onClick={() => setCurrentStep(3)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-white hover:bg-border transition-colors">Edit Materials</button>
              </div>
              <div className="font-bold text-sm mb-4">Total Materials: {profile.raw_materials.length} • Total Consumption: {totalMat} kg/month</div>
              <div className="space-y-4">
                {profile.raw_materials.map(m => (
                  <div key={m.id} className="bg-white border border-border p-4 text-sm flex justify-between items-center">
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
                <button onClick={() => setCurrentStep(4)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-white hover:bg-border transition-colors">Edit Mapping</button>
              </div>
              <div className="space-y-4">
                {profile.products.map(p => {
                  const pMaps = profile.mappings.filter(m => m.product_id === p.id);
                  const totalPct = pMaps.reduce((sum, m) => sum + (m.percentage || 0), 0);
                  return (
                    <div key={p.id} className="bg-white border border-border p-4 text-sm">
                      <div className="flex justify-between items-center mb-3">
                        <div className="font-bold text-base">{p.name || 'Unnamed Product'}</div>
                        <div className={`font-bold px-2 py-0.5 border ${totalPct===100?'border-border text-foreground':'border-border text-foreground bg-white'}`}>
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
                <button onClick={() => setCurrentStep(5)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-white hover:bg-border transition-colors">Edit Waste Streams</button>
              </div>
              <div className="font-bold text-sm mb-4">Waste Streams: {profile.waste_streams.length} • Total Waste: {totalWaste} kg/month</div>
              <div className="space-y-4">
                {profile.waste_streams.map(w => (
                  <div key={w.id} className="bg-white border border-border p-4 text-sm">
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
                <button onClick={() => setCurrentStep(6)} className="text-sm font-bold text-foreground border border-border px-3 py-1 bg-white hover:bg-border transition-colors">Edit Demands</button>
              </div>
              <div className="space-y-4">
                {profile.material_demands.map(d => (
                  <div key={d.id} className="bg-white border border-border p-4 text-sm">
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
            <div className="bg-white border border-border p-6">
              <div className="text-xs font-bold text-foreground uppercase tracking-widest mb-4">PROFILE READINESS</div>
              
              {!isReady ? (
                <div className="bg-white border border-border p-3 text-foreground font-bold flex items-center gap-2 mb-6 text-sm uppercase">INCOMPLETE</div>
              ) : !isPerfect ? (
                <div className="bg-white border border-border p-3 text-foreground font-bold flex items-center gap-2 mb-6 text-sm uppercase">NEEDS ATTENTION</div>
              ) : (
                <div className="bg-white border border-brand p-3 text-brand font-bold flex items-center gap-2 mb-6 text-sm uppercase">READY</div>
              )}
              
              <div className="space-y-3 mb-8">
                {isPerfect && <div className="text-sm font-medium text-brand flex items-start gap-2">✓ All requirements met</div>}
                {errs.map((e,i) => <div key={i} className="text-sm font-normal text-foreground flex items-start gap-2"><span className="font-bold">✕</span> <span>{e}</span></div>)}
                {warns.map((e,i) => <div key={i} className="text-sm font-normal text-foreground flex items-start gap-2"><span className="font-bold">⚠</span> <span>{e}</span></div>)}
              </div>

              <div className="space-y-3">
                <button disabled={!isReady} onClick={handleFinish} className="w-full py-3 bg-brand text-white hover:bg-[#006B43] border border-border transition-colors text-sm font-bold flex items-center justify-center disabled:opacity-50 disabled:bg-white disabled:text-foreground disabled:cursor-not-allowed">
                  Create Industry Profile →
                </button>
                <button onClick={() => setCurrentStep(6)} className="w-full py-3 bg-white text-foreground border border-border hover:bg-border transition-colors text-sm font-bold flex items-center justify-center">
                  ← Back
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    )};"""

# Extract the old block
start_idx = content.find('    if (currentStep === 7) {')
end_idx = content.find('  };\n\n  return (')

if start_idx != -1 and end_idx != -1:
    content = content[:start_idx] + step_7_render + '\n' + content[end_idx:]

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Onboarding review bug fixed and layout updated.")
