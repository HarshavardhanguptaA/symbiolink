import { ArrowRight, Layers } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const Landing = () => {
  const navigate = useNavigate();

  const stages = [
    { num: '01', title: 'Industry Profile', desc: 'Map your products, materials, processes and waste streams.' },
    { num: '02', title: 'Material System', desc: 'Understand what enters, changes and leaves your manufacturing system.' },
    { num: '03', title: 'Opportunity Analysis', desc: 'Evaluate potential transformation pathways.' },
    { num: '04', title: 'Scientific Evidence', desc: 'Connect pathways to available evidence.' },
    { num: '05', title: 'Decision Support', desc: 'Review opportunities with constraints and validation requirements.' },
  ];

  return (
    <div className="min-h-screen bg-background flex flex-col font-sans">
      <header className="h-20 border-b border-border flex items-center justify-between px-8 max-w-[1400px] w-full mx-auto">
        <div className="flex items-center gap-3">
          <Layers className="w-7 h-7 text-brand" />
          <span className="font-bold text-xl tracking-tight text-foreground">SymbioLink</span>
        </div>
        <div className="flex items-center gap-8">
          <a href="#how-it-works" className="text-sm font-medium text-secondary hover:text-foreground transition-colors">How it works</a>
          <button onClick={() => navigate('/app')} className="text-sm font-medium text-secondary hover:text-foreground transition-colors">Platform</button>
          <button onClick={() => navigate('/onboarding')} className="bg-brand text-white px-5 py-2.5 rounded-sm text-sm font-bold hover:bg-brand/90 transition-colors">
            Get Started
          </button>
        </div>
      </header>

      <main className="flex-1 flex flex-col items-center pt-24 px-6 max-w-[1400px] mx-auto w-full">
        <div className="text-center max-w-4xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-8 duration-1000">
          <div className="inline-flex items-center text-[11px] font-bold text-brand tracking-widest uppercase mb-4">
            INDUSTRIAL SYMBIOSIS INTELLIGENCE
          </div>
          
          <h1 className="text-5xl md:text-[64px] font-bold tracking-tight text-foreground leading-[1.1]">
            Turn industrial waste <br className="hidden md:block" />
            <span className="text-brand">into material opportunities.</span>
          </h1>
          
          <p className="text-lg text-secondary max-w-2xl mx-auto leading-relaxed mt-6">
            SymbioLink connects manufacturing context with material knowledge, transformation pathways, potential applications and scientific evidence.
          </p>
          
          <div className="pt-8 flex flex-col sm:flex-row items-center justify-center gap-6">
            <button onClick={() => navigate('/onboarding')} className="w-full sm:w-auto px-8 py-3.5 bg-brand hover:bg-brand/90 text-white font-bold rounded-sm transition-all flex items-center justify-center gap-2 text-base">
              Register Your Industry <ArrowRight className="w-5 h-5" />
            </button>
            <button onClick={() => navigate('/app')} className="text-brand font-bold text-base hover:underline transition-all">
              Explore the platform
            </button>
          </div>
        </div>

        <div className="w-full mt-32 animate-in fade-in duration-1000 delay-500 max-w-[1200px] text-left">
          <h3 id="how-it-works" className="text-[13px] font-bold text-foreground uppercase tracking-widest mb-12">HOW SYMBIOLINK WORKS</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-5 gap-8">
            {stages.map((st, i) => (
              <div key={i} className="flex flex-col border-t border-border pt-4">
                <div className="text-2xl font-bold text-brand mb-2">{st.num}</div>
                <div className="text-base font-bold text-foreground mb-2">{st.title}</div>
                <div className="text-sm text-secondary leading-relaxed">{st.desc}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="w-full mt-32 mb-20 animate-in fade-in duration-1000 delay-700 max-w-[1200px] text-center border border-border p-12 bg-surface rounded-sm">
           <div className="flex flex-col md:flex-row items-center justify-center gap-4 text-sm font-bold text-secondary uppercase tracking-widest">
              <span>RAW MATERIALS</span> <ArrowRight className="w-4 h-4 text-border" />
              <span>MANUFACTURING</span> <ArrowRight className="w-4 h-4 text-border" />
              <span>PRODUCTS</span> <ArrowRight className="w-4 h-4 text-border" />
              <span>WASTE STREAMS</span> <ArrowRight className="w-4 h-4 text-brand" />
              <span className="text-brand">POTENTIAL PATHWAYS</span>
           </div>
        </div>
      </main>
    </div>
  );
};
