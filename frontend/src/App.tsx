import { useEffect } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useLocation,
} from "react-router-dom";
import { ScrollTrigger } from "./utils/motion";
import { WorkspaceLayout } from "./components/workspace/WorkspaceLayout";
import { Landing } from "./pages/Landing";
import { Platform } from "./pages/Platform";
import { Marketplace } from "./pages/Marketplace";
import { AiMatching } from "./pages/AiMatching";
import { About } from "./pages/About";
import { Onboarding } from "./pages/Onboarding";
import { Dashboard } from "./pages/Dashboard";
import { Evidence } from "./pages/Evidence";
import { ProfileProvider } from "./context/ProfileContext";
import { IndustryProfile } from "./pages/IndustryProfile";
import { Products } from "./pages/Products";
import { Materials } from "./pages/Materials";
import { WasteStreams } from "./pages/WasteStreams";
import { Settings } from "./pages/Settings";
import { Library } from "./pages/Library";
import { WorkspaceAiMatching } from "./pages/workspace/WorkspaceAiMatching";
import { InternalRecovery } from "./pages/workspace/InternalRecovery";
import { ExternalReuse } from "./pages/workspace/ExternalReuse";
import { WorkspaceMarketplace } from "./pages/workspace/WorkspaceMarketplace";
import { MaterialDemands } from "./pages/workspace/MaterialDemands";
import { IndustryData } from "./pages/workspace/IndustryData";
import { PaperReview } from "./pages/workspace/PaperReview";

function ScrollManager() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
    const id = requestAnimationFrame(() => ScrollTrigger.refresh());
    return () => cancelAnimationFrame(id);
  }, [pathname]);
  return null;
}

function App() {
  return (
    <ProfileProvider>
      <BrowserRouter>
        <ScrollManager />
        <Routes>
          {/* Public Website Routes */}
          <Route path="/" element={<Landing />} />
          <Route path="/platform" element={<Platform />} />
          <Route path="/marketplace" element={<Marketplace />} />
          <Route path="/ai-matching" element={<AiMatching />} />
          <Route
            path="/how-it-works"
            element={<Navigate to="/platform#how-it-works" replace />}
          />
          <Route path="/about" element={<About />} />
          <Route path="/onboarding" element={<Onboarding />} />

          {/* Operational Industry Workspace Routes */}
          <Route path="/app" element={<WorkspaceLayout />}>
            <Route index element={<Dashboard />} />
            <Route path="industry-profile" element={<IndustryProfile />} />
            <Route path="profile" element={<IndustryProfile />} />
            <Route path="products" element={<Products />} />
            <Route path="materials" element={<Materials />} />
            <Route path="waste-streams" element={<WasteStreams />} />
            <Route path="waste" element={<WasteStreams />} />
            <Route path="material-demands" element={<MaterialDemands />} />
            <Route path="demands" element={<MaterialDemands />} />
            <Route path="ai-matching" element={<WorkspaceAiMatching />} />
            <Route path="opportunities" element={<WorkspaceAiMatching />} />
            <Route path="recommendation" element={<WorkspaceAiMatching />} />
            <Route path="internal-recovery" element={<InternalRecovery />} />
            <Route path="external-reuse" element={<ExternalReuse />} />
            <Route path="marketplace" element={<WorkspaceMarketplace />} />
            <Route path="material-library" element={<Library />} />
            <Route path="library" element={<Library />} />
            <Route path="industry-data" element={<IndustryData />} />
            <Route path="scientific-evidence" element={<Evidence />} />
            <Route path="scientific-evidence/review" element={<PaperReview />} />
            <Route path="evidence" element={<Evidence />} />
            <Route path="settings" element={<Settings />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ProfileProvider>
  );
}

export default App;
