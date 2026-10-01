import { useNavigate } from 'react-router-dom';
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
      <div className="flex flex-col items-center justify-center py-32 text-center bg-white border border-border rounded-sm">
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
        <div className="bg-white border border-border p-6 rounded-sm">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Products</div>
           <div className="text-3xl font-bold text-foreground">{profile.products.length}</div>
        </div>
        <div className="bg-white border border-border p-6 rounded-sm">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Materials</div>
           <div className="text-3xl font-bold text-foreground">{profile.raw_materials.length}</div>
        </div>
        <div className="bg-white border border-border p-6 rounded-sm">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Waste Streams</div>
           <div className="text-3xl font-bold text-foreground">{profile.waste_streams.length}</div>
        </div>
        <div className="bg-white border border-border p-6 rounded-sm border-l-4 border-l-warning ">
           <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">Waste Generated</div>
           <div className="flex items-baseline gap-2">
             <span className="text-3xl font-bold text-foreground">{totalWaste}</span>
             <span className="text-sm font-bold text-secondary">kg/month</span>
           </div>
        </div>
      </div>

      <div className="bg-white border border-border rounded-sm p-10 mt-12">
        <h2 className="text-xl font-bold text-foreground mb-12">MATERIAL SYSTEM</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6 relative">
          
          <div className="bg-surface border border-border p-8 rounded-sm flex flex-col w-full text-center relative z-10">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">RAW MATERIALS</div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.raw_materials.length} materials</div>
             <div className="text-sm font-bold text-brand">{totalMat} kg/month</div>
          </div>
          
          <div className="bg-surface border border-border p-8 rounded-sm flex flex-col w-full text-center relative z-10">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">MANUFACTURING</div>
             <div className="text-2xl font-bold text-foreground mb-1">{new Set(profile.waste_streams.map(w => w.source_process)).size || 1} processes</div>
             <div className="text-sm font-medium text-muted">active mapping</div>
          </div>
          
          <div className="bg-surface border border-border p-8 rounded-sm flex flex-col w-full text-center relative z-10">
             <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">PRODUCTS</div>
             <div className="text-2xl font-bold text-foreground mb-1">{profile.products.length} products</div>
             <div className="text-sm font-bold text-secondary">{totalProd} units/month</div>
          </div>
          
          <div onClick={() => navigate('/app/opportunities')} className="bg-white border border-border p-8 rounded-sm flex flex-col w-full text-center card-hover cursor-pointer relative overflow-hidden z-10">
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
