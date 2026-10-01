import os
import json

code = {}

# 1. Update ProfileContext.tsx
code["frontend/src/context/ProfileContext.tsx"] = """import { createContext, useContext, useState, useEffect } from 'react';
import type { IndustryProfileState } from '../types';
import { generateId } from '../utils/id';

interface ProfileContextType {
  profile: IndustryProfileState;
  updateProfile: (updates: Partial<IndustryProfileState>) => void;
  loadDemo: () => void;
  publishToNetwork: () => Promise<void>;
  clearProfile: () => void;
}

export const emptyState: IndustryProfileState = {
  company_name: '',
  industry_sector: '',
  company_size: '',
  location: '',
  production_capacity: 0,
  production_unit: 'kg/month',
  products: [],
  raw_materials: [],
  mappings: [],
  waste_streams: [],
  material_demands: []
};

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

export const ProfileProvider = ({ children }: { children: React.ReactNode }) => {
  const [profile, setProfile] = useState<IndustryProfileState>(() => {
    const saved = localStorage.getItem('symbiolink_profile');
    if (saved) {
      const p = JSON.parse(saved);
      if (!p.material_demands) p.material_demands = [];
      return p;
    }
    return emptyState;
  });

  useEffect(() => {
    localStorage.setItem('symbiolink_profile', JSON.stringify(profile));
  }, [profile]);

  const updateProfile = (updates: Partial<IndustryProfileState>) => {
    setProfile(prev => ({ ...prev, ...updates }));
  };

  const clearProfile = () => {
    localStorage.removeItem('symbiolink_profile');
    setProfile(emptyState);
  };

  const publishToNetwork = async () => {
    try {
      const payload = {
        facility_id: generateId(),
        ...profile,
        network_visibility: 'public_demo'
      };
      await fetch('/api/network/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    } catch (err) {
      console.warn("Could not publish to network, continuing locally.", err);
    }
  };

  const loadDemo = () => {
    const p1id = generateId(); const p2id = generateId(); const p3id = generateId();
    const m1id = generateId(); const m2id = generateId(); const m3id = generateId();
    
    setProfile({
      company_name: 'Kovai Polymer Systems',
      industry_sector: 'Plastic Manufacturing',
      company_size: 'Small',
      location: 'Coimbatore, Tamil Nadu',
      production_capacity: 8700,
      production_unit: 'units/month',
      products: [
        { id: p1id, name: 'Automotive Battery Tray', category: 'Automotive Component', production_volume: 3500, production_unit: 'units' },
        { id: p2id, name: 'Industrial Storage Crate', category: 'Material Handling', production_volume: 3000, production_unit: 'units' },
        { id: p3id, name: 'Electrical Enclosure', category: 'Electrical Component', production_volume: 2200, production_unit: 'units' }
      ],
      raw_materials: [
        { id: m1id, name: 'PP', grade: 'Injection Grade', quantity: 4000, unit: 'kg', source_type: 'Virgin' },
        { id: m2id, name: 'HDPE', grade: 'Standard', quantity: 3000, unit: 'kg', source_type: 'Virgin' },
        { id: m3id, name: 'ABS', grade: 'High Impact', quantity: 1000, unit: 'kg', source_type: 'Virgin' }
      ],
      mappings: [
        { id: generateId(), product_id: p1id, material_id: m1id, quantity: 3000, percentage: 100 },
        { id: generateId(), product_id: p2id, material_id: m2id, quantity: 2500, percentage: 100 },
        { id: generateId(), product_id: p3id, material_id: m3id, quantity: 800, percentage: 100 }
      ],
      waste_streams: [
        { id: generateId(), name: 'PP Sprues, Runners and Rejected Parts', source_process: 'Injection Molding', material: 'PP', quantity: 500, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '' },
        { id: generateId(), name: 'HDPE Trim and Off-spec Parts', source_process: 'Blow Molding', material: 'HDPE', quantity: 350, physical_form: 'Scrap', processing_status: 'PARTIALLY PROCESSED', processing_operations: ['Shredded'], contamination: 'Low', mixed_material: 'No', current_recovery: '' },
        { id: generateId(), name: 'ABS Rejected Housings', source_process: 'Injection Molding', material: 'ABS', quantity: 250, physical_form: 'Scrap', processing_status: 'UNPROCESSED', processing_operations: [], contamination: 'Low', mixed_material: 'No', current_recovery: '' }
      ],
      material_demands: [
        { id: generateId(), material: 'Recycled HDPE', required_quantity_min: 300, required_quantity_max: 600, unit: 'kg', acceptable_forms: ['Regrind', 'Pellets'], acceptable_processing_states: ['Processed', 'Pelletized'], max_contamination: 'Low', intended_application: 'Industrial molded components', processing_requirements: ['Injection molding compatible'] }
      ]
    });
  };

  return (
    <ProfileContext.Provider value={{ profile, updateProfile, loadDemo, publishToNetwork, clearProfile }}>
      {children}
    </ProfileContext.Provider>
  );
};

export const useProfile = () => {
  const ctx = useContext(ProfileContext);
  if (!ctx) throw new Error('useProfile must be used within ProfileProvider');
  return ctx;
};
"""


# 2. Update Sidebar.tsx
code["frontend/src/components/Sidebar.tsx"] = """import { LayoutDashboard, Factory, Box, Recycle, Lightbulb, FileText, Settings, Layers } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useProfile } from '../context/ProfileContext';

export const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { profile } = useProfile();

  const navItems = [
    { name: 'Dashboard', path: '/app', icon: LayoutDashboard },
    { name: 'Industry Profile', path: '/app/profile', icon: Factory },
    { name: 'Products', path: '/app/products', icon: Box },
    { name: 'Materials', path: '/app/materials', icon: Layers },
    { name: 'Waste Streams', path: '/app/waste', icon: Recycle },
    { name: 'Opportunities', path: '/app/opportunities', icon: Lightbulb },
    { name: 'Evidence', path: '/app/evidence', icon: FileText },
  ];
  
  const isSettingsActive = location.pathname === '/app/settings';

  return (
    <aside className="w-64 border-r border-border bg-background hidden lg:flex flex-col h-screen fixed top-0 left-0">
      <div className="h-16 flex items-center px-6 border-b border-border">
        <Layers className="w-6 h-6 text-brand mr-3" />
        <span className="font-bold text-lg text-foreground tracking-tight">SymbioLink</span>
      </div>
      
      <div className="flex-1 py-6 px-4 space-y-1 overflow-y-auto">
        <div className="text-[11px] font-bold text-muted uppercase tracking-widest mb-4 px-2">Workspace</div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <button
              key={item.name}
              onClick={() => navigate(item.path)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
                isActive ? 'bg-brand-light text-brand' : 'text-secondary hover:bg-surface hover:text-foreground'
              }`}
            >
              <Icon className="w-4 h-4" />
              {item.name}
            </button>
          );
        })}
      </div>

      <div className="p-4 border-t border-border">
        <button 
          onClick={() => navigate('/app/settings')}
          className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
            isSettingsActive ? 'bg-brand-light text-brand' : 'text-secondary hover:bg-surface hover:text-foreground'
          }`}
        >
          <Settings className="w-4 h-4" />
          Settings
        </button>
        <div className="mt-4 px-3 py-3 bg-surface rounded-md border border-border">
          <div className="text-xs text-muted mb-1 font-medium">Current Profile</div>
          <div className="text-sm font-bold text-foreground truncate">{profile.company_name || 'No Profile'}</div>
          <div className="text-[11px] text-accent mt-1 flex items-center gap-1.5 font-bold uppercase tracking-wide">
            <span className="w-1.5 h-1.5 rounded-full bg-accent"></span> Active Pilot
          </div>
        </div>
      </div>
    </aside>
  );
};
"""


# 3. Create Settings.tsx
code["frontend/src/pages/Settings.tsx"] = """import { useState } from 'react';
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
          <h1 className="text-3xl font-bold text-foreground tracking-tight">Settings</h1>
          <p className="text-secondary mt-1 text-sm font-medium">Manage your SymbioLink workspace and local profile.</p>
        </div>
        
        <div className="bg-white border border-border p-8 rounded-xl text-center">
          <p className="text-secondary font-medium mb-6">No industry profile has been created yet.</p>
          <button 
            onClick={() => navigate('/onboarding')} 
            className="bg-brand text-white font-bold px-6 py-3 rounded-md hover:bg-brand/90 transition-colors inline-flex items-center"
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
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Settings</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Manage your SymbioLink workspace and local profile.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        
        {/* PROFILE / WORKSPACE */}
        <div className="bg-white border border-border rounded-xl p-6 h-full flex flex-col">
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
        <div className="bg-white border border-border rounded-xl p-6 h-full flex flex-col">
          <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">DATA & STORAGE</h2>
          <div className="mb-6">
            <div className="text-xs text-secondary font-medium mb-1">Local Profile Storage</div>
            <div className="text-sm text-foreground mb-4">Your current industry profile is stored locally in this browser.</div>
            <div className="flex items-center gap-2 text-sm font-bold text-foreground bg-surface px-3 py-1.5 rounded-md border border-border inline-flex">
               <span className="w-2 h-2 rounded-full bg-accent"></span> Active
            </div>
          </div>
          
          <div className="mt-auto pt-4 border-t border-border">
            {showClearConfirm ? (
              <div className="bg-danger-bg border border-danger/30 p-4 rounded-md">
                <div className="font-bold text-danger text-sm mb-2">Clear this industry profile?</div>
                <div className="text-xs text-foreground mb-4">All locally stored products, materials, mappings, waste streams and demands will be removed from this browser.</div>
                <div className="flex gap-2">
                  <button onClick={() => setShowClearConfirm(false)} className="px-3 py-1.5 border border-border bg-white rounded text-xs font-bold text-secondary hover:text-foreground">Cancel</button>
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
        <div className="bg-white border border-border rounded-xl p-6 h-full flex flex-col">
          <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">DEMO DATA</h2>
          <div className="mb-6">
            <div className="text-xs text-secondary font-medium mb-1">Demo Data</div>
            <div className="text-sm text-foreground mb-4">Load the SymbioLink demonstration industry profile.</div>
          </div>
          <div className="mt-auto pt-4 border-t border-border">
            {showDemoConfirm ? (
              <div className="bg-surface border border-border p-4 rounded-md">
                <div className="font-bold text-foreground text-sm mb-4">Replace current profile with demo data?</div>
                <div className="flex gap-2">
                  <button onClick={() => setShowDemoConfirm(false)} className="px-3 py-1.5 border border-border bg-white rounded text-xs font-bold text-secondary hover:text-foreground">Cancel</button>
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
          <div className="bg-white border border-border rounded-xl p-6">
            <h2 className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-4">NETWORK</h2>
            <div>
              <div className="text-xs text-secondary font-medium mb-1">Network Registry</div>
              <div className="text-sm text-foreground mb-4">Industry discovery is currently operating in demo mode.</div>
              <div className="flex items-center gap-2 text-sm font-bold text-foreground bg-surface px-3 py-1.5 rounded-md border border-border inline-flex">
                 <span className="w-2 h-2 rounded-full bg-warning"></span> Demo Mode
              </div>
            </div>
          </div>

          {/* ABOUT */}
          <div className="bg-white border border-border rounded-xl p-6">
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
"""


# 4. Update App.tsx
code["frontend/src/App.tsx"] = """import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppShell } from './components/AppShell';
import { Landing } from './pages/Landing';
import { Onboarding } from './pages/Onboarding';
import { Dashboard } from './pages/Dashboard';
import { Opportunities } from './pages/Opportunities';
import { RecommendationView } from './pages/RecommendationView';
import { Evidence } from './pages/Evidence';
import { ProfileProvider } from './context/ProfileContext';
import { IndustryProfile } from './pages/IndustryProfile';
import { Products } from './pages/Products';
import { Materials } from './pages/Materials';
import { WasteStreams } from './pages/WasteStreams';
import { Settings } from './pages/Settings';

function App() {
  return (
    <ProfileProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/onboarding" element={<Onboarding />} />
          
          <Route path="/app" element={<AppShell />}>
            <Route index element={<Dashboard />} />
            <Route path="opportunities" element={<Opportunities />} />
            <Route path="recommendation" element={<RecommendationView />} />
            <Route path="evidence" element={<Evidence />} />
            
            <Route path="profile" element={<IndustryProfile />} />
            <Route path="products" element={<Products />} />
            <Route path="materials" element={<Materials />} />
            <Route path="waste" element={<WasteStreams />} />
            <Route path="settings" element={<Settings />} />
          </Route>
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ProfileProvider>
  );
}

export default App;
"""

for filepath, content in code.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print("Settings layer generated successfully.")
