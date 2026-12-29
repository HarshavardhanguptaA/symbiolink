import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';

export const Settings = () => {
  const { profile, clearProfile, loadDemo } = useProfile();
  const navigate = useNavigate();
  
  const [showClearConfirm, setShowClearConfirm] = useState(false);
  const [showDemoConfirm, setShowDemoConfirm] = useState(false);

  const handleClear = () => {
    clearProfile();
    navigate('/onboarding');
  };

  const handleLoadDemo = () => {
    loadDemo();
    setShowDemoConfirm(false);
  };

  if (!profile.company_name) {
    return (
      <div className="space-y-8 animate-in fade-in duration-500 max-w-4xl mx-auto">
        <div>
          <span className="kicker">Management</span>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Settings</h1>
          <p className="text-secondary mt-1 text-sm font-medium">Manage your SymbioLink workspace and local profile.</p>
        </div>
        
        <div className="bg-background border border-border p-8 rounded-sm text-center">
          <p className="text-secondary font-medium mb-6">No industry profile has been created yet.</p>
          <button 
            onClick={() => navigate('/onboarding')} 
            className="bg-brand text-white font-bold px-6 py-3 rounded-sm hover:bg-brand/90 transition-colors inline-flex items-center"
          >
            Create Industry Profile <ArrowRight className="w-4 h-4 ml-2"/>
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-4xl mx-auto">
      <div>
        <span className="kicker">Management</span>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Settings</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Manage your SymbioLink workspace and local profile.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        
        {/* PROFILE / WORKSPACE */}
        <div className="bg-background border border-border rounded-sm p-6 h-full flex flex-col">
          <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">PROFILE / WORKSPACE</h2>
          <div className="space-y-4 mb-6">
            <div>
              <div className="text-xs text-secondary font-medium">Industry Profile</div>
              <div className="text-sm font-bold text-foreground">{profile.company_name}</div>
            </div>
            <div>
              <div className="text-xs text-secondary font-medium">Industry Sector</div>
              <div className="text-sm font-bold text-foreground">{profile.industry_sector}</div>
            </div>
            <div>
              <div className="text-xs text-secondary font-medium">Location</div>
              <div className="text-sm font-bold text-foreground">{profile.location}</div>
            </div>
          </div>
          <div className="mt-auto pt-4 border-t border-border">
            <button onClick={() => navigate('/app/profile')} className="text-brand font-bold text-sm w-full text-left hover:underline">
              Edit Industry Profile
            </button>
          </div>
        </div>

        {/* DATA & STORAGE */}
        <div className="bg-background border border-border rounded-sm p-6 h-full flex flex-col">
          <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">DATA & STORAGE</h2>
          <div className="mb-6">
            <div className="text-xs text-secondary font-medium mb-1">Local Profile Storage</div>
            <div className="text-sm text-foreground mb-4">Your current industry profile is stored locally in this browser.</div>
            <div className="flex items-center gap-2 text-sm font-bold text-foreground bg-surface px-3 py-1.5 rounded-sm border border-border inline-flex">
               <span className="w-2 h-2 rounded-full bg-accent"></span> Active
            </div>
          </div>
          
          <div className="mt-auto pt-4 border-t border-border">
            {showClearConfirm ? (
              <div className="bg-danger-bg border border-danger/30 p-4 rounded-sm">
                <div className="font-bold text-danger text-sm mb-2">Clear this industry profile?</div>
                <div className="text-xs text-foreground mb-4">All locally stored products, materials, mappings, waste streams and demands will be removed from this browser.</div>
                <div className="flex gap-2">
                  <button onClick={() => setShowClearConfirm(false)} className="px-3 py-1.5 border border-border bg-background rounded text-xs font-bold text-secondary hover:text-foreground">Cancel</button>
                  <button onClick={handleClear} className="px-3 py-1.5 bg-danger text-white rounded text-xs font-bold hover:bg-red-700">Clear Profile</button>
                </div>
              </div>
            ) : (
              <button onClick={() => setShowClearConfirm(true)} className="text-danger font-bold text-sm w-full text-left hover:underline">
                Clear Local Profile
              </button>
            )}
          </div>
        </div>

        {/* DEMO DATA */}
        <div className="bg-background border border-border rounded-sm p-6 h-full flex flex-col">
          <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">DEMO DATA</h2>
          <div className="mb-6">
            <div className="text-xs text-secondary font-medium mb-1">Demo Data</div>
            <div className="text-sm text-foreground mb-4">Load the SymbioLink demonstration industry profile.</div>
          </div>
          <div className="mt-auto pt-4 border-t border-border">
            {showDemoConfirm ? (
              <div className="bg-surface border border-border p-4 rounded-sm">
                <div className="font-bold text-foreground text-sm mb-4">Replace current profile with demo data?</div>
                <div className="flex gap-2">
                  <button onClick={() => setShowDemoConfirm(false)} className="px-3 py-1.5 border border-border bg-background rounded text-xs font-bold text-secondary hover:text-foreground">Cancel</button>
                  <button onClick={handleLoadDemo} className="px-3 py-1.5 bg-brand text-white rounded text-xs font-bold hover:bg-brand/90">Load Demo Data</button>
                </div>
              </div>
            ) : (
              <button onClick={() => setShowDemoConfirm(true)} className="text-brand font-bold text-sm w-full text-left hover:underline">
                Load Demo Industry
              </button>
            )}
          </div>
        </div>

        {/* NETWORK & ABOUT */}
        <div className="space-y-8 h-full">
          {/* NETWORK */}
          <div className="bg-background border border-border rounded-sm p-6">
            <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">NETWORK</h2>
            <div>
              <div className="text-xs text-secondary font-medium mb-1">Network Registry</div>
              <div className="text-sm text-foreground mb-4">Industry discovery is currently operating in demo mode.</div>
              <div className="flex items-center gap-2 text-sm font-bold text-foreground bg-surface px-3 py-1.5 rounded-sm border border-border inline-flex">
                 <span className="w-2 h-2 rounded-full bg-warning"></span> Demo Mode
              </div>
            </div>
          </div>

          {/* ABOUT */}
          <div className="bg-background border border-border rounded-sm p-6">
            <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">ABOUT</h2>
            <div>
              <div className="text-sm font-bold text-foreground">SymbioLink</div>
              <div className="text-sm text-foreground mt-1 mb-4">Evidence-Based Industrial Symbiosis Decision Support</div>
              <div className="text-xs text-secondary font-medium">Version: <span className="font-bold text-foreground">v0.1 MVP</span></div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
