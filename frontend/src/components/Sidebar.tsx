import { LayoutDashboard, Factory, Box, Recycle, Lightbulb, FileText, Settings, Layers } from 'lucide-react';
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
    <>
    <nav aria-label="Workspace" className="lg:hidden flex items-center justify-between px-4 py-3 border-b border-border">
      <span className="font-bold">SymbioLink</span>
      <select aria-label="Go to page" className="max-w-[60%] border rounded p-2"
        value={location.pathname} onChange={e => navigate(e.target.value)}>
        {navItems.map(item => <option key={item.path} value={item.path}>{item.name}</option>)}
        {location.pathname === '/app/recommendation' && <option value="/app/recommendation" disabled>Recommendation</option>}
        <option value="/app/settings">Settings</option>
      </select>
    </nav>
    <aside className="w-64 border-r border-dark-border bg-dark hidden lg:flex flex-col h-screen fixed top-0 left-0">
      <div className="h-16 flex items-center px-6 border-b border-dark-border">
        <Layers className="w-6 h-6 text-brand mr-3" />
        <span className="font-bold text-lg text-white tracking-tight">SymbioLink</span>
      </div>
      
      <div className="flex-1 py-6 px-4 space-y-1 overflow-y-auto">
        <div className="text-[11px] font-bold text-white font-normal uppercase tracking-widest mb-4 px-2">Workspace</div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <button
              key={item.name}
              onClick={() => navigate(item.path)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-sm text-sm font-medium transition-colors ${
                isActive ? 'bg-brand text-white' : 'text-white font-normal hover:bg-dark hover:border hover:border-white hover:text-white'
              }`}
            >
              <Icon className="w-4 h-4" />
              {item.name}
            </button>
          );
        })}
      </div>

      <div className="p-4 border-t border-dark-border">
        <button 
          onClick={() => navigate('/app/settings')}
          className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-sm text-sm font-medium transition-colors ${
            isSettingsActive ? 'bg-brand text-white' : 'text-white font-normal hover:bg-dark hover:border hover:border-white hover:text-white'
          }`}
        >
          <Settings className="w-4 h-4" />
          Settings
        </button>
        <div className="mt-4 px-3 py-3 bg-dark-surface rounded-sm border border-dark-border">
          <div className="text-xs text-white font-normal mb-1 font-medium">Current Profile</div>
          <div className="text-sm font-bold text-white truncate">{profile.company_name || 'No Profile'}</div>
          <div className="text-[11px] text-accent mt-1 flex items-center gap-1.5 font-bold uppercase tracking-wide">
            <span className="w-1.5 h-1.5 rounded-full bg-accent"></span> Active Pilot
          </div>
        </div>
      </div>
    </aside>
    </>
  );
};
