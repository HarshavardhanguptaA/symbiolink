import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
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

import { Demands, Library } from './pages/Library';

function App() {
  return (
    <ProfileProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/onboarding" element={<Onboarding />} />
          
          <Route path="/app" element={<AppShell />}>
            <Route path="demands" element={<Demands />} />
            <Route path="library" element={<Library />} />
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
