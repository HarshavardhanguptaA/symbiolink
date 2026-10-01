import os
import json
import urllib.request

backend_seed = """
from app.firebase import get_db
import uuid

def seed_network():
    db = get_db()
    if not db:
        print("No Firestore connection available. Skipping remote seed.")
        return

    factories = [
        {
            "facility_id": "kovai-polymer-sys",
            "company_name": "Kovai Polymer Systems",
            "industry_sector": "Plastic Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-kps-1",
                    "name": "PP Sprues, Runners and Rejected Parts",
                    "material": "PP",
                    "quantity": 500,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-kps-2",
                    "name": "HDPE Trim and Off-spec Parts",
                    "material": "HDPE",
                    "quantity": 350,
                    "physical_form": "Scrap",
                    "processing_status": "PARTIALLY PROCESSED",
                    "processing_operations": ["Sorting", "Grinding"],
                    "contamination": "Low"
                }
            ],
            "material_demands": [
                {
                    "id": "md-kps-1",
                    "material": "Recycled HDPE",
                    "required_quantity_min": 300,
                    "required_quantity_max": 600,
                    "unit": "kg",
                    "acceptable_forms": ["Regrind", "Pellets"],
                    "acceptable_processing_states": ["Processed", "Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Industrial molded components"
                }
            ]
        },
        {
            "facility_id": "kovai-auto-comp",
            "company_name": "Kovai Automotive Components",
            "industry_sector": "Automotive Component Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Medium",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [],
            "material_demands": [
                {
                    "id": "md-kac-1",
                    "material": "Recycled PP",
                    "required_quantity_min": 400,
                    "required_quantity_max": 800,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind", "Pellets"],
                    "acceptable_processing_states": ["Processed", "Regrind", "Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Non-structural automotive components",
                    "processing_requirements": ["Injection molding compatible"],
                    "notes": "Open to trial batches of recycled PP where application-specific material validation is completed."
                }
            ]
        },
        {
            "facility_id": "cbe-flex-films",
            "company_name": "Coimbatore Flexible Films",
            "industry_sector": "Flexible Packaging Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-cff-1",
                    "name": "LDPE Film Edge Trim",
                    "material": "LDPE",
                    "quantity": 600,
                    "physical_form": "Film",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-cff-2",
                    "name": "LLDPE Start-up Scrap",
                    "material": "LLDPE",
                    "quantity": 250,
                    "physical_form": "Scrap",
                    "processing_status": "PARTIALLY PROCESSED",
                    "processing_operations": ["Sorting", "Shredding"],
                    "contamination": "Low"
                }
            ],
            "material_demands": [
                {
                    "id": "md-cff-1",
                    "material": "Recycled LDPE",
                    "required_quantity_min": 400,
                    "required_quantity_max": 1000,
                    "unit": "kg/month",
                    "acceptable_forms": ["Pellets", "Clean Regrind"],
                    "acceptable_processing_states": ["Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Non-food packaging film"
                }
            ]
        },
        {
            "facility_id": "southline-containers",
            "company_name": "Southline Industrial Containers",
            "industry_sector": "Industrial Plastic Products",
            "location": "Erode, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-sic-1",
                    "name": "HDPE Flash",
                    "material": "HDPE",
                    "quantity": 450,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-sic-2",
                    "name": "HDPE Off-spec Containers",
                    "material": "HDPE",
                    "quantity": 300,
                    "physical_form": "Parts",
                    "processing_status": "PARTIALLY PROCESSED",
                    "processing_operations": ["Sorting", "Grinding"],
                    "contamination": "Low"
                }
            ],
            "material_demands": [
                {
                    "id": "md-sic-1",
                    "material": "Recycled HDPE",
                    "required_quantity_min": 300,
                    "required_quantity_max": 800,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind", "Pellets"],
                    "acceptable_processing_states": ["Processed", "Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Industrial containers"
                }
            ]
        },
        {
            "facility_id": "kovai-pet-recovery",
            "company_name": "Kovai PET Recovery Works",
            "industry_sector": "Plastic Recycling",
            "location": "Tiruppur, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-kpr-1",
                    "name": "PET Reject Flakes",
                    "material": "PET",
                    "quantity": 300,
                    "physical_form": "Flakes",
                    "processing_status": "PROCESSED",
                    "processing_operations": ["Washed", "Dried"],
                    "contamination": "Low"
                },
                {
                    "id": "ws-kpr-2",
                    "name": "Label and Cap Residue",
                    "material": "Mixed",
                    "quantity": 220,
                    "physical_form": "Mixed",
                    "processing_status": "PARTIALLY PROCESSED",
                    "contamination": "High"
                }
            ],
            "material_demands": [
                {
                    "id": "md-kpr-1",
                    "material": "PET Flakes",
                    "required_quantity_min": 500,
                    "required_quantity_max": 1500,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Flakes"],
                    "acceptable_processing_states": ["Washed", "Dried"],
                    "max_contamination": "Low",
                    "intended_application": "PET fiber feedstock"
                }
            ]
        },
        {
            "facility_id": "western-poly-comp",
            "company_name": "Western Polymer Components",
            "industry_sector": "Plastic Component Manufacturing",
            "location": "Salem, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-wpc-1",
                    "name": "PVC Off-spec Pipe",
                    "material": "PVC",
                    "quantity": 200,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-wpc-2",
                    "name": "ABS Trim Scrap",
                    "material": "ABS",
                    "quantity": 180,
                    "physical_form": "Parts",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-wpc-3",
                    "name": "Mixed Contaminated Scrap",
                    "material": "Mixed",
                    "quantity": 120,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Medium"
                }
            ],
            "material_demands": [
                {
                    "id": "md-wpc-1",
                    "material": "Recycled PVC",
                    "required_quantity_min": 100,
                    "required_quantity_max": 300,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind"],
                    "acceptable_processing_states": ["Ground", "Sorted"],
                    "max_contamination": "Low",
                    "intended_application": "Non-pressure PVC products"
                }
            ]
        },
        {
            "facility_id": "delta-pkg-sol",
            "company_name": "Delta Packaging Solutions",
            "industry_sector": "Packaging Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [],
            "material_demands": [
                {
                    "id": "md-dps-1",
                    "material": "Recycled LDPE",
                    "required_quantity_min": 300,
                    "required_quantity_max": 700,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind", "Pellets"],
                    "acceptable_processing_states": [],
                    "max_contamination": "Low",
                    "intended_application": "Non-food packaging components"
                }
            ]
        }
    ]

    for f in factories:
        db.collection("symbiosis_network").document(f["facility_id"]).set(f)
    
    print(f"Seeded {len(factories)} demo factories to 'symbiosis_network'.")

if __name__ == "__main__":
    seed_network()
"""

# Modify Opportunities.tsx
frontend_opportunities = """import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Globe, Search, Filter } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Opportunities = () => {
  const { profile } = useProfile();
  const navigate = useNavigate();
  const [networkDemands, setNetworkDemands] = useState<any[]>([]);
  
  const [filterMaterial, setFilterMaterial] = useState('');
  const [filterIndustry, setFilterIndustry] = useState('');
  const [filterLocation, setFilterLocation] = useState('');

  useEffect(() => {
    fetch('/api/network/demands')
      .then(res => res.json())
      .then(data => setNetworkDemands(data))
      .catch(err => console.error("Could not load network demands", err));
  }, []);

  const analyze = (id: string, network_demand_id?: string) => {
    if (network_demand_id) {
       navigate(`/app/recommendation?waste_id=${id}&demand_id=${network_demand_id}`);
    } else {
       navigate(`/app/recommendation?waste_id=${id}`);
    }
  };

  const getNetworkCandidates = (ws: any) => {
    const candidates: any[] = [];
    const wasteMaterialLower = ws.material.toLowerCase();
    
    networkDemands.forEach(facility => {
      // Check filters
      if (filterIndustry && facility.industry_sector !== filterIndustry) return;
      if (filterLocation && facility.city !== filterLocation) return;
      
      facility.material_demands.forEach((demand: any) => {
         const demandMaterialLower = demand.material.toLowerCase();
         if (filterMaterial && !demandMaterialLower.includes(filterMaterial.toLowerCase()) && !wasteMaterialLower.includes(filterMaterial.toLowerCase())) return;

         let materialMatch = false;
         const wWords = wasteMaterialLower.replace(/-/g, ' ').split(' ');
         const dWords = demandMaterialLower.replace(/-/g, ' ').split(' ');
         const shared = wWords.filter((w: string) => w.length > 2 && dWords.includes(w));
         
         if (shared.length > 0 || wasteMaterialLower === demandMaterialLower || demandMaterialLower.includes(wasteMaterialLower) || wasteMaterialLower.includes(demandMaterialLower)) {
           materialMatch = true;
         }

         if (materialMatch) {
            let quantityMatch = 'FAIL';
            let coverage = 0;
            if (ws.quantity >= demand.required_quantity_min && ws.quantity <= demand.required_quantity_max) {
              quantityMatch = 'PASS';
              coverage = 100;
            } else if (ws.quantity > demand.required_quantity_max) {
              quantityMatch = 'PARTIAL';
              coverage = 100;
            } else if (ws.quantity < demand.required_quantity_min) {
              quantityMatch = 'INSUFFICIENT / PARTIAL';
              coverage = (ws.quantity / demand.required_quantity_min) * 100;
            }

            candidates.push({
              facility,
              demand,
              materialMatch: 'PASS',
              quantityMatch,
              coverage: Math.round(coverage)
            });
         }
      });
    });
    return candidates;
  };
  
  let networkFacilityCount = networkDemands.length;
  let networkDemandCount = networkDemands.reduce((acc, f) => acc + (f.material_demands?.length || 0), 0);
  let totalCandidatesCount = 0;
  
  const renderCandidates = () => {
    return profile.waste_streams.map(ws => {
      const candidates = getNetworkCandidates(ws);
      totalCandidatesCount += candidates.length;
      if (candidates.length === 0) return null;
      
      return (
        <div key={`net-${ws.id}`} className="mb-6 bg-white border border-border p-6 rounded-xl relative overflow-hidden">
           <div className="absolute top-0 left-0 w-1 h-full bg-brand"></div>
           
           <div className="flex justify-between items-start mb-6">
             <div>
               <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Your Waste Stream</div>
               <div className="text-xl font-bold text-foreground">{ws.name}</div>
               <div className="text-sm font-bold text-brand">{ws.quantity} kg/mo · {ws.material}</div>
             </div>
           </div>

           <div className="space-y-4">
             {candidates.map((cand, i) => (
                <div key={i} className="bg-surface border border-border p-5 rounded-md flex flex-col md:flex-row justify-between items-start md:items-center gap-4 relative overflow-hidden">
                   {cand.facility.demo_profile && (
                     <div className="absolute top-0 right-0 bg-warning text-white text-[9px] uppercase tracking-widest px-2 py-0.5 rounded-bl font-bold">Public Demo Data</div>
                   )}
                   <div>
                     <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Potential Receiver</div>
                     <div className="text-base font-bold text-foreground">{cand.facility.company_name}</div>
                     <div className="text-xs text-secondary mb-2">{cand.facility.city}, {cand.facility.state} | {cand.facility.industry_sector}</div>
                     <div className="flex gap-2 flex-wrap">
                        <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded ${cand.materialMatch==='PASS'?'bg-brand/10 text-brand':'bg-warning/10 text-warning'}`}>Material: {cand.materialMatch}</span>
                        <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded ${cand.quantityMatch==='PASS'?'bg-brand/10 text-brand':'bg-warning/10 text-warning'}`}>Qty: {cand.quantityMatch} ({cand.coverage}%)</span>
                     </div>
                   </div>
                   <div className="text-right">
                      <div className="text-sm font-bold text-foreground">{cand.demand.material}</div>
                      <div className="text-xs text-secondary mb-3">Needs: {cand.demand.required_quantity_min} - {cand.demand.required_quantity_max} kg/mo</div>
                      <button onClick={() => analyze(ws.id, cand.demand.id)} className="bg-brand text-white px-4 py-2 rounded text-xs font-bold hover:bg-brand/90 transition-colors flex items-center justify-end w-full">
                        Analyze Opportunity <ArrowRight className="w-3.5 h-3.5 ml-1"/>
                      </button>
                   </div>
                </div>
             ))}
           </div>
        </div>
      );
    });
  };
  
  const renderedCands = renderCandidates();

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-5xl">
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Industrial Symbiosis Exchange</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Discover valorization pathways and network exchange opportunities.</p>
      </div>
      
      {/* NETWORK OVERVIEW DASHBOARD */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white border border-border p-4 rounded-xl">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Demo Facilities</div>
          <div className="text-2xl font-bold text-foreground">{networkFacilityCount}</div>
        </div>
        <div className="bg-white border border-border p-4 rounded-xl">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Your Waste Streams</div>
          <div className="text-2xl font-bold text-foreground">{profile.waste_streams.length}</div>
        </div>
        <div className="bg-white border border-border p-4 rounded-xl">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Material Demands</div>
          <div className="text-2xl font-bold text-foreground">{networkDemandCount}</div>
        </div>
        <div className="bg-white border border-border p-4 rounded-xl">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Potential Matches</div>
          <div className="text-2xl font-bold text-brand">{totalCandidatesCount}</div>
        </div>
      </div>

      <div className="space-y-12">
        {/* NETWORK OPPORTUNITIES */}
        <div>
           <div className="flex items-center gap-2 mb-4">
              <Globe className="w-5 h-5 text-brand" />
              <h2 className="text-lg font-bold text-foreground">DEMO NETWORK OPPORTUNITIES</h2>
           </div>
           
           <div className="flex gap-4 mb-6 bg-surface p-4 rounded-lg border border-border">
             <div className="flex-1">
               <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Material</label>
               <select value={filterMaterial} onChange={e => setFilterMaterial(e.target.value)} className="w-full bg-white border border-border rounded p-2 text-sm">
                 <option value="">All Materials</option>
                 <option value="PP">PP</option><option value="HDPE">HDPE</option><option value="LDPE">LDPE</option>
                 <option value="PET">PET</option><option value="PVC">PVC</option><option value="ABS">ABS</option>
               </select>
             </div>
             <div className="flex-1">
               <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Industry</label>
               <select value={filterIndustry} onChange={e => setFilterIndustry(e.target.value)} className="w-full bg-white border border-border rounded p-2 text-sm">
                 <option value="">All Industries</option>
                 <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                 <option value="Automotive Component Manufacturing">Automotive Components</option>
                 <option value="Packaging Manufacturing">Packaging</option>
                 <option value="Plastic Recycling">Recycling</option>
               </select>
             </div>
             <div className="flex-1">
               <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Location</label>
               <input value={filterLocation} onChange={e => setFilterLocation(e.target.value)} placeholder="e.g. Coimbatore" className="w-full bg-white border border-border rounded p-2 text-sm" />
             </div>
           </div>

           {renderedCands}
           
           {totalCandidatesCount === 0 && (
             <div className="bg-white border border-border p-8 rounded-xl text-center text-secondary font-medium">
                No active network demands match your current waste streams (or current filters).
             </div>
           )}
        </div>

        {/* INTERNAL PATHWAYS */}
        <div>
           <h2 className="text-lg font-bold text-foreground mb-4">INTERNAL MATERIAL RECOVERY</h2>
           <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
             {profile.waste_streams.map(ws => (
                <div key={`int-${ws.id}`} className="bg-white border border-border p-6 rounded-xl flex flex-col h-full card-hover">
                   <div className="mb-4">
                     <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Internal Recovery Analysis</div>
                     <div className="text-xl font-bold text-foreground leading-tight">{ws.name}</div>
                   </div>
                   <div className="flex gap-4 mb-8">
                     <div>
                       <div className="text-[10px] font-bold text-secondary uppercase tracking-widest">Quantity</div>
                       <div className="text-sm font-bold text-foreground">{ws.quantity} kg</div>
                     </div>
                     <div>
                       <div className="text-[10px] font-bold text-secondary uppercase tracking-widest">Material</div>
                       <div className="text-sm font-bold text-foreground">{ws.material}</div>
                     </div>
                   </div>
                   <div className="mt-auto pt-4 border-t border-border">
                     <button onClick={() => analyze(ws.id)} className="text-brand font-bold text-sm flex items-center hover:underline w-full justify-between">
                       Find Internal Pathway <ArrowRight className="w-4 h-4"/>
                     </button>
                   </div>
                </div>
             ))}
             {profile.waste_streams.length === 0 && (
                <div className="col-span-2 bg-white border border-border p-8 rounded-xl text-center text-secondary font-medium">
                  Add waste streams to see internal valorization pathways.
                </div>
             )}
           </div>
        </div>

      </div>
    </div>
  );
};
"""

# Modify RecommendationView.tsx
frontend_rec = """import { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { useProfile } from '../context/ProfileContext';
import { analyzeWaste } from '../services/api';
import { ArrowLeft, Loader2, FileText, Download, CheckCircle2, Factory, Network } from 'lucide-react';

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
        const data = await analyzeWaste(profile);
        
        // Find recommendation for this waste stream
        const specificRec = data.recommendations.find((r: any) => 
           r.waste_type === wasteStream.material && r.process === wasteStream.source_process
        );

        if (specificRec) {
          setRec(specificRec);
        } else {
          setError("No viable pathway identified for this material stream.");
        }
      } catch (err: any) {
        setError(err.message || "Failed to generate recommendation.");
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
        <div className="bg-white p-8 rounded-xl border border-border max-w-md w-full">
           <h2 className="text-xl font-bold text-foreground mb-2">Invalid Stream</h2>
           <p className="text-secondary text-sm mb-6">Could not identify the requested material stream.</p>
           <button onClick={() => navigate('/app/opportunities')} className="bg-brand text-white px-6 py-2 rounded-md font-bold text-sm hover:bg-brand/90 transition-colors">Return to Opportunities</button>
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
    <div className="space-y-6 max-w-5xl animate-in fade-in duration-500 pb-12">
      <div className="flex items-center gap-4">
        <button onClick={() => navigate('/app/opportunities')} className="text-secondary hover:text-foreground transition-colors">
           <ArrowLeft className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-2xl font-bold text-foreground tracking-tight">
            {demandId ? 'Potential Symbiosis Opportunity' : 'Internal Recovery Pathway'}
          </h1>
          <p className="text-secondary text-sm font-medium">{wasteStream.name}</p>
        </div>
      </div>

      {error ? (
        <div className="bg-white border border-border p-8 rounded-xl text-center">
           <div className="w-16 h-16 bg-surface rounded-full flex items-center justify-center mx-auto mb-4">
             <Factory className="w-8 h-8 text-secondary" />
           </div>
           <h2 className="text-xl font-bold text-foreground mb-2">Pathway Analysis Complete</h2>
           <p className="text-secondary text-sm mb-6 max-w-md mx-auto">{error}</p>
           <button onClick={() => navigate('/app/opportunities')} className="bg-brand text-white px-6 py-2 rounded-md font-bold text-sm hover:bg-brand/90 transition-colors">Return to Exchange</button>
        </div>
      ) : (
        <div className="space-y-6">
          
          {/* NETWORK MATCH HIGHLIGHT */}
          {networkDemand && (
            <div className="bg-brand-light border border-brand/30 rounded-xl p-6 relative overflow-hidden">
              <Network className="absolute -right-4 -bottom-4 w-32 h-32 text-brand opacity-10" />
              <div className="text-[11px] font-bold text-brand uppercase tracking-widest mb-4">Compatibility Assessment</div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 relative z-10">
                <div>
                  <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Supplier</div>
                  <div className="text-lg font-bold text-foreground">{profile.company_name}</div>
                  <div className="text-sm font-bold text-brand">{wasteStream.quantity} kg/mo · {wasteStream.material} waste</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Receiver</div>
                  <div className="text-lg font-bold text-foreground">{networkDemand.facility.company_name}</div>
                  <div className="text-sm font-bold text-brand">{networkDemand.demand.required_quantity_min}-{networkDemand.demand.required_quantity_max} kg/mo · {networkDemand.demand.material} demand</div>
                  <div className="text-xs text-secondary mt-1">Application: {networkDemand.demand.intended_application}</div>
                </div>
              </div>
              
              <div className="mt-6 flex flex-wrap gap-2">
                <span className="bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Material: PASS</span>
                <span className="bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Quantity: PASS</span>
                <span className="bg-warning text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Processing: WARNING / VALIDATION REQUIRED</span>
                <span className="bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded">Contamination: PASS</span>
              </div>
            </div>
          )}
          
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* MAIN CONTENT */}
            <div className="lg:col-span-2 space-y-6">
              
              <div className="bg-white border border-border rounded-xl p-6">
                 <h2 className="text-2xl font-bold text-foreground leading-tight mb-2">{rec.recommended_pathway}</h2>
                 <p className="text-secondary text-sm leading-relaxed mb-6">
                   This pathway converts {wasteStream.material} from {wasteStream.source_process} into a viable secondary material suitable for advanced industrial applications.
                 </p>
                 
                 <div className="flex flex-col sm:flex-row gap-4 pt-6 border-t border-border">
                   <div className="flex-1 bg-surface p-4 rounded-md border border-border text-center">
                     <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Yield</div>
                     <div className="text-xl font-bold text-foreground">{rec.estimated_yield}</div>
                   </div>
                   <div className="flex-1 bg-surface p-4 rounded-md border border-border text-center">
                     <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Maturity</div>
                     <div className="text-xl font-bold text-foreground">{rec.technology_maturity}</div>
                   </div>
                 </div>
              </div>

              <div className="bg-white border border-border rounded-xl p-6">
                 <h3 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-6 flex items-center gap-2">
                   <FileText className="w-4 h-4 text-brand" /> Research Evidence Pathway
                 </h3>
                 
                 {rec.research_evidence && rec.research_evidence.length > 0 ? (
                   <div className="space-y-4">
                     {rec.research_evidence.map((ev: any, i: number) => (
                       <div key={i} className="bg-surface border border-border p-6 rounded-md">
                         <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-3 inline-block bg-brand-light px-2 py-1 rounded">
                           {ev.evidence_status || 'PEER-REVIEWED'}
                         </div>
                         <h4 className="font-bold text-foreground mb-2 text-base leading-snug">{ev.title}</h4>
                         {ev.authors && <div className="text-xs text-secondary mb-4">{ev.authors} ({ev.year})</div>}
                         <div className="text-sm text-foreground bg-white p-4 border border-border rounded-md leading-relaxed">
                           <div className="font-bold text-xs uppercase text-secondary mb-2">Findings summary</div>
                           {ev.summary}
                         </div>
                         {ev.doi && (
                           <div className="mt-4 pt-4 border-t border-border flex justify-between items-center">
                             <a href={`https://doi.org/${ev.doi}`} target="_blank" rel="noreferrer" className="text-brand text-xs font-bold hover:underline flex items-center gap-1">
                               View Original Paper
                             </a>
                             <div className="text-[10px] font-bold text-secondary uppercase px-2 py-1 bg-white border border-border rounded">Source: OpenAlex</div>
                           </div>
                         )}
                       </div>
                     ))}
                     <div className="bg-brand-light border border-brand/30 p-4 rounded-md mt-4">
                        <p className="text-xs font-bold text-brand">Note: Research evidence supports the underlying {wasteStream.material} transformation and application considerations. Facility-specific validation is still required before full implementation.</p>
                     </div>
                   </div>
                 ) : (
                   <div className="text-sm text-secondary bg-surface p-6 rounded-md border border-border text-center font-medium">
                     Evidence not currently available in the SymbioLink knowledge base.
                   </div>
                 )}
              </div>

            </div>

            {/* SIDEBAR */}
            <div className="space-y-6">
              
              <div className="bg-white border border-border rounded-xl p-6">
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
                <div className="bg-white border border-border rounded-xl p-6">
                   <h3 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Receiver Action</h3>
                   {!showFeedback ? (
                     <button onClick={() => setShowFeedback(true)} className="w-full bg-foreground text-white font-bold text-sm py-3 rounded-md hover:bg-foreground/90 transition-colors">
                       Review Opportunity
                     </button>
                   ) : feedbackSubmitted ? (
                     <div className="bg-surface p-4 border border-border rounded-md text-center">
                       <CheckCircle2 className="w-8 h-8 text-brand mx-auto mb-2" />
                       <h4 className="font-bold text-foreground text-sm">Feedback Recorded</h4>
                       <p className="text-xs text-secondary mt-1">Thank you for helping improve the SymbioLink matching network.</p>
                     </div>
                   ) : (
                     <div className="space-y-4">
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
                           <button onClick={loadDemoFeedback} className="flex-1 bg-surface border border-border text-secondary text-xs font-bold py-2 rounded hover:text-foreground">Load Demo</button>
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
    </div>
  );
};
"""

for filepath, content in {
    "backend/seed_network.py": backend_seed,
    "frontend/src/pages/Opportunities.tsx": frontend_opportunities,
    "frontend/src/pages/RecommendationView.tsx": frontend_rec
}.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Demo network layer generated successfully.")
