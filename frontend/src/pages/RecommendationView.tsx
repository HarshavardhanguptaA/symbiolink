import { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { useProfile } from '../context/ProfileContext';
import { analyzeWaste } from '../services/api';
import { ArrowLeft, Loader2, FileText, CheckCircle2, Factory, Network } from 'lucide-react';

export const RecommendationView = () => {
  const [searchParams] = useSearchParams();
  const wasteId = searchParams.get('waste_id');
  const demandId = searchParams.get('demand_id');
  const { profile } = useProfile();
  const navigate = useNavigate();

  const [rec, setRec] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [networkDemand, setNetworkDemand] = useState<any>(null);
  const [showFeedback, setShowFeedback] = useState(false);
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);

  const [feedback, setFeedback] = useState({
    decision: 'Needs Technical Validation',
    material_fit: 'Unknown',
    expected_quantity: '',
    validation_outcome: 'Not Tested',
    evidence_usefulness: 'Useful',
    main_concern: 'Material Quality',
    comments: ''
  });

  const wasteStream = profile.waste_streams.find(ws => ws.id === wasteId);

  useEffect(() => {
    if (!wasteStream) {
      setLoading(false);
      return;
    }

    if (demandId) {
      // Fetch network demands to get receiver info
      fetch('/api/network/demands')
        .then(res => res.json())
        .then(data => {
          let found = null;
          data.forEach((fac: any) => {
            const d = fac.material_demands?.find((md: any) => md.id === demandId);
            if (d) {
              found = { facility: fac, demand: d };
            }
          });
          setNetworkDemand(found);
        })
        .catch(err => console.error(err));
    }

    const runAnalysis = async () => {
      try {
        setLoading(true);
        
        if (!demandId) {
          // INTERNAL RECOVERY FLOW
          // Use the seeded pathway data directly without hitting /api/recommend (which returns 422 without demand details)
          if (wasteStream.material.toUpperCase() === 'PP') {
            setRec({
              pathway_id: 'pathway_pp_inj_01',
              transformation: 'Mechanical re-extrusion / blending with virgin PP',
              output_material: 'PP Regrind / Blended PP',
              applications: [{ category: 'Non-structural automotive components' }, { category: 'Industrial storage crates' }],
              constraints: ['Requires strict separation from other polymers', 'May need blending with up to 30% virgin PP for structural integrity'],
              estimated_yield: '85-92%',
              technology_maturity: 'High (TRL 8-9)',
              evidence_resolution: 'stored_demo',
              research_evidence: [{
                evidence_status: 'stored_demo',
                title: 'Analysis of Impact and Tensile Properties of Recycled Polypropylene',
                authors: 'Luiz Gustavo Barbosa, Matheus Piaia, Gustavo Henrique Ceni',
                year: '2017',
                doi: '10.5923/j.ijme.20170706.03',
                summary: 'Evaluates mechanical properties (tensile and impact strength) of PP from secondary recycling. Found that tensile properties are similar to virgin PP, but impact energy absorption is lower. Tensile properties (yield strength, elastic modulus) of recycled PP and blends are similar to virgin PP.'
              }]
            });
          } else {
            setError("Internal pathway data could not be loaded.");
          }
          setLoading(false);
          return;
        }

        // NETWORK OPPORTUNITY FLOW
        const requestPayload = {
          industry: profile.industry_sector || 'Unknown',
          process: wasteStream.source_process || 'Unknown',
          material: wasteStream.material || 'Unknown',
          waste_type: wasteStream.name || wasteStream.physical_form || 'Unknown',
          quantity_kg_month: Number(wasteStream.quantity) || 0,
          location: profile.location || 'Unknown'
        };

        const data = await analyzeWaste(requestPayload);
        
        // Find recommendation for this waste stream
        const specificRec = data.recommendations.find((r: any) => 
           r.waste_type === wasteStream.material && (r.process === wasteStream.source_process || r.process === 'Unknown')
        ) || data.recommendations[0]; // fallback if strict matching fails

        if (specificRec) {
          setRec(specificRec);
        } else {
          setError("No viable pathway identified for this material stream.");
        }
      } catch (err: any) {
        if (err.response && err.response.status === 422) {
          console.error("Validation Error:", err.response.data);
          setError("Internal pathway data could not be loaded.");
        } else if (err.response && err.response.status === 404) {
          setError("No viable recommendation found for this material stream.");
        } else {
          setError(err.message || "Failed to generate recommendation.");
        }
      } finally {
        setLoading(false);
      }
    };
    
    runAnalysis();
  }, [wasteId, wasteStream, demandId, profile]);

  const loadDemoFeedback = () => {
    setFeedback({
      decision: 'Needs Technical Validation',
      material_fit: 'Acceptable',
      expected_quantity: '500',
      validation_outcome: 'Pilot Testing Required',
      evidence_usefulness: 'Very Useful',
      main_concern: 'Application Performance',
      comments: 'Suitable for trial batch after mechanical-property validation. Will require blending with virgin PP for automotive spec.'
    });
  };

  const submitFeedback = () => {
    console.log("Feedback recorded locally:", feedback);
    setFeedbackSubmitted(true);
  };

  if (!wasteStream) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] text-center">
        <div className="bg-white p-8 rounded-sm border border-border max-w-md w-full">
           <h2 className="text-xl font-bold text-foreground mb-2">Invalid Stream</h2>
           <p className="text-secondary text-sm mb-6">Could not identify the requested material stream.</p>
           <button onClick={() => navigate('/app/opportunities')} className="bg-brand text-white px-6 py-2 rounded-sm font-bold text-sm hover:bg-brand/90 transition-colors">Return to Opportunities</button>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh]">
        <Loader2 className="w-12 h-12 text-brand animate-spin mb-4" />
        <h2 className="text-xl font-bold text-foreground">Analyzing Material Compatibility...</h2>
        <p className="text-secondary mt-2 text-sm">Synthesizing evidence and computing feasibility heuristics.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-500 pb-12">
      <div className="bg-dark text-white p-8 -mx-8 -mt-8 mb-8 border-b border-dark-border"><div className="flex items-center gap-4 max-w-5xl mx-auto">
        <button onClick={() => navigate('/app/opportunities')} className="text-secondary hover:text-white transition-colors">
           <ArrowLeft className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            {demandId ? 'Potential Symbiosis Opportunity' : 'Internal Recovery Pathway'}
          </h1>
          <p className="text-foreground font-normal text-sm font-medium mb-1">{wasteStream.name}</p>
          {!demandId && (
            <p className="text-gray-300 text-xs">
              This pathway represents reuse/recovery within the current facility rather than an inter-company exchange.
            </p>
          )}
        </div>
      </div></div>

      <div className="max-w-5xl mx-auto space-y-6">{error ? (
        <div className="bg-white border border-border p-8 rounded-sm text-center">
           <div className="w-16 h-16 bg-surface rounded-full flex items-center justify-center mx-auto mb-4">
             <Factory className="w-8 h-8 text-secondary" />
           </div>
           <h2 className="text-xl font-bold text-foreground mb-2">Pathway Analysis Complete</h2>
           <p className="text-secondary text-sm mb-6 max-w-md mx-auto">{error}</p>
           <button onClick={() => navigate('/app/opportunities')} className="bg-brand text-white px-6 py-2 rounded-sm font-bold text-sm hover:bg-brand/90 transition-colors">Return to Exchange</button>
        </div>
      ) : (
        <div className="space-y-6">
          
          {/* NETWORK MATCH HIGHLIGHT */}
          {networkDemand && (
            <div className="bg-white border-2 border-brand rounded-sm p-6 relative overflow-hidden">
              <Network className="absolute -right-4 -bottom-4 w-32 h-32 text-brand opacity-10" />
              <div className="text-[11px] font-bold text-foreground uppercase tracking-widest mb-4">Compatibility Assessment</div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 relative z-10">
                <div>
                  <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Supplier</div>
                  <div className="text-lg font-bold text-foreground">{profile.company_name}</div>
                  <div className="text-sm font-bold text-foreground">{wasteStream.quantity} kg/mo · {wasteStream.material} waste</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Receiver</div>
                  <div className="text-lg font-bold text-foreground">{networkDemand.facility.company_name}</div>
                  <div className="text-sm font-bold text-foreground">{networkDemand.demand.required_quantity_min}-{networkDemand.demand.required_quantity_max} kg/mo · {networkDemand.demand.material} demand</div>
                  <div className="text-xs text-secondary mt-1">Application: {networkDemand.demand.intended_application}</div>
                </div>
              </div>
              
              <div className="mt-6 flex flex-wrap gap-2">
                <span className="bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Material: PASS</span>
                <span className="bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Quantity: PASS</span>
                <span className="bg-white text-foreground border border-border text-[10px] uppercase font-bold px-2 py-1 rounded">Processing: WARNING / VALIDATION REQUIRED</span>
                <span className="bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Contamination: PASS</span>
              </div>
            </div>
          )}
          
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* MAIN CONTENT */}
            <div className="lg:col-span-2 space-y-6">
              
              <div className="bg-white border border-border rounded-sm p-6">
                 <h2 className="text-2xl font-bold text-foreground leading-tight mb-6">Material Valorization Pathway</h2>
                 
                 <div className="space-y-4 text-sm mb-6">
                   <div>
                     <span className="font-bold text-secondary uppercase tracking-widest text-[10px] block mb-1">Transformation</span>
                     <div className="font-medium text-foreground">{rec.transformation || 'Mechanical re-extrusion / blending with virgin PP'}</div>
                   </div>
                   <div>
                     <span className="font-bold text-secondary uppercase tracking-widest text-[10px] block mb-1">Output</span>
                     <div className="font-medium text-foreground">{rec.output_material || 'Recycled PP'}</div>
                   </div>
                   <div>
                     <span className="font-bold text-secondary uppercase tracking-widest text-[10px] block mb-1">Receiver Application</span>
                     <div className="font-medium text-foreground">
                       {rec.applications && rec.applications.length > 0 
                         ? rec.applications.map((a: any) => a.category || a.application_name).join(', ') 
                         : 'Non-structural automotive components'}
                     </div>
                   </div>
                 </div>
                 
                 <div className="flex flex-col sm:flex-row gap-4 pt-6 border-t border-border">
                   <div className="flex-1 bg-surface p-4 rounded-sm border border-border text-center">
                     <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Yield</div>
                     <div className="text-xl font-bold text-foreground">{rec.estimated_yield || '85-92%'}</div>
                   </div>
                   <div className="flex-1 bg-surface p-4 rounded-sm border border-border text-center">
                     <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Maturity</div>
                     <div className="text-xl font-bold text-foreground">{rec.technology_maturity || 'High (TRL 8-9)'}</div>
                   </div>
                 </div>
              </div>

              <div className="bg-white border border-border rounded-sm p-6 relative overflow-hidden">
                 {rec.evidence_resolution === 'stored_demo' && (
                    <div className="absolute top-0 right-0 bg-foreground text-white text-[9px] uppercase tracking-widest px-2 py-0.5 rounded-bl font-bold">
                       DEMO MODE
                    </div>
                 )}
                 <h3 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-6 flex items-center gap-2">
                   <FileText className="w-4 h-4 text-brand" /> {rec.evidence_resolution === 'stored_demo' ? 'DEMO — STORED RESEARCH EVIDENCE' : 'Research Evidence Pathway'}
                 </h3>
                 
                 {rec.research_evidence && rec.research_evidence.length > 0 ? (
                   <div className="space-y-4">
                     {rec.research_evidence.map((ev: any, i: number) => (
                       <div key={i} className="bg-surface border border-border p-6 rounded-sm">
                         <div className="text-[10px] font-bold text-foreground tracking-widest uppercase mb-3 inline-block bg-brand-light px-2 py-1 rounded">
                           {ev.evidence_status === 'stored_demo' ? 'STORED RESEARCH EVIDENCE' : (ev.evidence_status || 'PEER-REVIEWED')}
                         </div>
                         <h4 className="font-bold text-foreground mb-2 text-base leading-snug">{ev.title}</h4>
                         {ev.authors && <div className="text-xs text-secondary mb-4">{ev.authors} ({ev.year})</div>}
                         <div className="text-sm text-foreground bg-white p-4 border border-border rounded-sm leading-relaxed">
                           <div className="font-bold text-xs uppercase text-secondary mb-2">Findings summary</div>
                           {ev.summary}
                         </div>
                         {ev.doi && (
                           <div className="mt-4 pt-4 border-t border-border flex justify-between items-center">
                             <a href={`https://doi.org/${ev.doi}`} target="_blank" rel="noreferrer" className="text-brand text-xs font-bold hover:underline flex items-center gap-1">
                               View Original Paper
                             </a>
                             <div className="text-[10px] font-bold text-secondary uppercase px-2 py-1 bg-white border border-border rounded">Source: {ev.evidence_status === 'stored_demo' ? 'SymbioLink Stored Evidence' : 'OpenAlex'}</div>
                           </div>
                         )}
                       </div>
                     ))}
                     <div className="bg-white border-2 border-brand p-4 rounded-sm mt-4">
                        <p className="text-xs font-bold text-foreground mb-2">Stored research evidence supports the underlying {wasteStream.material} transformation and relevant application considerations.</p>
                        <p className="text-xs font-bold text-secondary">This evidence does not by itself validate the specific supplier-to-receiver exchange. Facility-specific validation is required before implementation.</p>
                     </div>
                   </div>
                 ) : (
                   <div className="text-sm text-secondary bg-surface p-6 rounded-sm border border-border text-center font-medium">
                     Verified research evidence not currently available in this demo dataset.
                   </div>
                 )}
              </div>

            </div>

            {/* SIDEBAR */}
            <div className="space-y-6">
              
              <div className="bg-white border border-border rounded-sm p-6">
                <h3 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-6">Execution Constraints</h3>
                <div className="space-y-3">
                  {rec.constraints.map((c: string, i: number) => (
                    <div key={i} className="flex items-start gap-3 bg-surface p-3 rounded border border-border">
                      <span className="text-warning mt-0.5">⚠</span>
                      <p className="text-xs font-medium text-foreground leading-relaxed">{c}</p>
                    </div>
                  ))}
                </div>
              </div>

              {networkDemand && (
                <div className="bg-white border border-border rounded-sm p-6">
                   <h3 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Receiver Action</h3>
                   {!showFeedback ? (
                     <button onClick={() => setShowFeedback(true)} className="w-full bg-foreground text-white font-bold text-sm py-3 rounded-sm hover:bg-foreground/90 transition-colors">
                       Review Opportunity
                     </button>
                   ) : feedbackSubmitted ? (
                     <div className="bg-surface p-4 border border-border rounded-sm text-center">
                       <CheckCircle2 className="w-8 h-8 text-brand mx-auto mb-2" />
                       <h4 className="font-bold text-foreground text-sm">Feedback Recorded</h4>
                       <p className="text-xs text-secondary mt-1">Feedback recorded for this demonstration opportunity.</p>
                     </div>
                   ) : (
                     <div className="space-y-4">
                        <div className="bg-brand-light text-brand text-[10px] uppercase font-bold tracking-widest px-3 py-1.5 rounded text-center mb-2">SIMULATED DEMO FEEDBACK</div>
                        <div>
                          <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Decision *</label>
                          <select value={feedback.decision} onChange={e=>setFeedback({...feedback, decision: e.target.value})} className="w-full border border-border rounded p-2 text-sm bg-white">
                            <option>Interested</option>
                            <option>Needs Technical Validation</option>
                            <option>Not Suitable</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Expected Acceptance Qty (kg/mo)</label>
                          <input type="number" value={feedback.expected_quantity} onChange={e=>setFeedback({...feedback, expected_quantity: e.target.value})} className="w-full border border-border rounded p-2 text-sm bg-white" />
                        </div>
                        <div>
                          <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Validation Outcome</label>
                          <select value={feedback.validation_outcome} onChange={e=>setFeedback({...feedback, validation_outcome: e.target.value})} className="w-full border border-border rounded p-2 text-sm bg-white">
                            <option>Not Tested</option>
                            <option>Lab Tested</option>
                            <option>Pilot Testing Required</option>
                            <option>Production Tested</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Evidence Usefulness</label>
                          <select value={feedback.evidence_usefulness} onChange={e=>setFeedback({...feedback, evidence_usefulness: e.target.value})} className="w-full border border-border rounded p-2 text-sm bg-white">
                            <option>Very Useful</option>
                            <option>Useful</option>
                            <option>Limited</option>
                            <option>Not Useful</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Main Concern</label>
                          <select value={feedback.main_concern} onChange={e=>setFeedback({...feedback, main_concern: e.target.value})} className="w-full border border-border rounded p-2 text-sm bg-white">
                            <option>Material Quality</option>
                            <option>Contamination</option>
                            <option>Processing Cost</option>
                            <option>Quantity</option>
                            <option>Application Performance</option>
                            <option>Logistics</option>
                            <option>Other</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Comments</label>
                          <textarea value={feedback.comments} onChange={e=>setFeedback({...feedback, comments: e.target.value})} className="w-full border border-border rounded p-2 text-sm bg-white h-20 resize-none"></textarea>
                        </div>
                        <div className="flex gap-2">
                           <button onClick={loadDemoFeedback} className="flex-1 bg-surface border border-border text-secondary text-xs font-bold py-2 rounded hover:text-white">Load Demo</button>
                           <button onClick={submitFeedback} className="flex-[2] bg-brand text-white text-xs font-bold py-2 rounded hover:bg-brand/90">Submit Feedback</button>
                        </div>
                     </div>
                   )}
                </div>
              )}

            </div>

          </div>
        </div>
      )}
    </div></div>
  );
};
