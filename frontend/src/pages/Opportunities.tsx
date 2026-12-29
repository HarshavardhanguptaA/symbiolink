import { useState, useEffect } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { ArrowRight, Globe } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Opportunities = () => {
  const { profile } = useProfile();
  const [params]=useSearchParams();
  const mode=params.get("mode");
  const [networkState,setNetworkState]=useState("loading");
  const navigate = useNavigate();
  const [networkDemands, setNetworkDemands] = useState<any[]>([]);
  
  const [filterMaterial, setFilterMaterial] = useState('');
  const [filterIndustry, setFilterIndustry] = useState('');
  const [filterLocation, setFilterLocation] = useState('');

  useEffect(() => {
    fetch('/api/network/demands')
      .then(res => { if(!res.ok) throw Error(); return res.json(); })
      .then(data => {if(!Array.isArray(data))throw Error(); setNetworkDemands(data);setNetworkState("ready")})
      .catch(() => setNetworkState("error"));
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
  const groups = profile.waste_streams.map(ws => ({ws, candidates: getNetworkCandidates(ws)}));
  const totalCandidatesCount = groups.reduce((count,g)=>count+g.candidates.length,0);
  
  const renderCandidates = () => {
    return groups.map(({ws,candidates}) => {
      if (candidates.length === 0) return null;
      
      return (
        <div key={`net-${ws.id}`} className="mb-6 bg-background border border-border p-6 rounded-sm relative overflow-hidden">
           <div className="absolute top-0 left-0 w-1 h-full bg-brand"></div>
           
           <div className="flex justify-between items-start mb-6">
             <div>
               <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Your Waste Stream</div>
               <div className="text-xl font-bold text-foreground">{ws.name}</div>
               <div className="text-sm font-bold text-foreground">{ws.quantity} kg/mo · {ws.material}</div>
             </div>
           </div>

           <div className="space-y-4">
             {candidates.map((cand, i) => (
                <div key={i} className="bg-surface border border-border p-5 rounded-sm flex flex-col md:flex-row justify-between items-start md:items-center gap-4 relative overflow-hidden">
                   {cand.facility.demo_profile && (
                     <div className="absolute top-0 right-0 bg-warning text-white text-[9px] uppercase tracking-widest px-2 py-0.5 rounded-bl font-bold">Public Demo Data</div>
                   )}
                   <div>
                     <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Potential Receiver</div>
                     <div className="text-base font-bold text-foreground">{cand.facility.company_name}</div>
                     <div className="text-xs text-secondary mb-2">{cand.facility.city}, {cand.facility.state} | {cand.facility.industry_sector}</div>
                     <div className="flex gap-2 flex-wrap">
                        <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded ${cand.materialMatch==='PASS'?'bg-background text-brand border border-brand':'bg-background text-foreground border border-border'}`}>Material name overlap</span>
                        <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded ${cand.quantityMatch==='PASS'?'bg-background text-brand border border-brand':'bg-background text-foreground border border-border'}`}>Qty: {cand.quantityMatch} ({cand.coverage}%)</span>
                     </div>
                   </div>
                   <div className="text-right">
                      <div className="text-sm font-bold text-foreground">{cand.demand.material}</div>
                      <div className="text-xs text-secondary mb-3">Requested: {cand.demand.required_quantity_min} – {cand.demand.required_quantity_max} {cand.demand.unit} · {cand.demand.acceptable_forms?.join(", ")}</div>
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
        <h1 className="text-3xl font-bold text-foreground tracking-tight">{mode==="internal"?"Internal recovery":mode==="external"?"Industrial symbiosis":"AI recommendations"}</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Select a waste stream to inspect a demonstration pathway or a potential receiver. Matches require engineering review.</p>
      </div>
      
      <nav className="actions" aria-label="Analysis views"><Link className="textlink" to="?mode=internal">Internal recovery →</Link><Link className="textlink" to="?mode=external">Industrial symbiosis →</Link></nav>
      {networkState==="error" && <p role="alert">Network demands are unavailable.</p>}{networkState==="loading" && <p role="status">Loading network demands…</p>}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-background border border-border p-6 rounded-none">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Demo Facilities</div>
          <div className="text-3xl font-bold text-foreground">{networkFacilityCount}</div>
        </div>
        <div className="bg-background border border-border p-6 rounded-none">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Your Waste Streams</div>
          <div className="text-3xl font-bold text-foreground">{profile.waste_streams.length}</div>
        </div>
        <div className="bg-background border border-border p-6 rounded-none">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Material Demands</div>
          <div className="text-3xl font-bold text-foreground">{networkDemandCount}</div>
        </div>
        <div className="bg-background border border-border p-6 rounded-none">
          <div className="text-[10px] font-bold text-secondary uppercase tracking-widest mb-1">Potential Matches</div>
          <div className="text-3xl font-bold text-brand">{totalCandidatesCount}</div>
        </div>
      </div>

      <div className="space-y-12">
        {/* NETWORK OPPORTUNITIES */}
        <div hidden={mode==="internal"}>
           <div className="flex items-center gap-2 mb-4">
              <Globe className="w-5 h-5 text-brand" />
              <h2 className="text-lg font-bold text-foreground">DEMO NETWORK OPPORTUNITIES</h2>
           </div>
           
           <div className="flex gap-4 mb-6 bg-surface p-4 rounded-sm border border-border">
             <div className="flex-1">
               <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Material</label>
               <select aria-label="Material" value={filterMaterial} onChange={e => setFilterMaterial(e.target.value)} className="w-full bg-background border border-border rounded p-2 text-sm">
                 <option value="">All Materials</option>
                 <option value="PP">PP</option><option value="HDPE">HDPE</option><option value="LDPE">LDPE</option>
                 <option value="PET">PET</option><option value="PVC">PVC</option><option value="ABS">ABS</option>
               </select>
             </div>
             <div className="flex-1">
               <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Industry</label>
               <select aria-label="Industry" value={filterIndustry} onChange={e => setFilterIndustry(e.target.value)} className="w-full bg-background border border-border rounded p-2 text-sm">
                 <option value="">All Industries</option>
                 <option value="Plastic Manufacturing">Plastic Manufacturing</option>
                 <option value="Automotive Component Manufacturing">Automotive Components</option>
                 <option value="Packaging Manufacturing">Packaging</option>
                 <option value="Plastic Recycling">Recycling</option>
               </select>
             </div>
             <div className="flex-1">
               <label className="text-[10px] font-bold text-secondary uppercase tracking-widest block mb-1">Location</label>
               <input aria-label="Location" value={filterLocation} onChange={e => setFilterLocation(e.target.value)} placeholder="e.g. Coimbatore" className="w-full bg-background border border-border rounded p-2 text-sm" />
             </div>
           </div>

           {renderedCands}
           
           {networkState==="ready" && totalCandidatesCount === 0 && (
             <div className="bg-background border border-border p-8 rounded-sm text-center text-secondary font-medium">
                No active network demands match your current waste streams (or current filters).
             </div>
           )}
        </div>

        {/* INTERNAL PATHWAYS */}
        <div hidden={mode==="external"}>
           <h2 className="text-lg font-bold text-foreground mb-4">INTERNAL MATERIAL RECOVERY</h2>
           <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
             {profile.waste_streams.map(ws => (
                <div key={`int-${ws.id}`} className="bg-background border border-border p-6 rounded-sm flex flex-col h-full card-hover">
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
                <div className="col-span-2 bg-background border border-border p-8 rounded-sm text-center text-secondary font-medium">
                  Add waste streams to see internal valorization pathways.
                </div>
             )}
           </div>
        </div>

      </div>
    </div>
  );
};
