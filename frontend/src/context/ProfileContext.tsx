import { createContext, useContext, useState, useEffect } from 'react';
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
      try {
        const p = JSON.parse(saved);
        if (!p || typeof p !== 'object' || Array.isArray(p)) return emptyState;
        
        // Deep normalize arrays to prevent item-level undefined property crashes
        const normalizeArray = (arr: any) => (Array.isArray(arr) ? arr : []);
        
        p.material_demands = normalizeArray(p.material_demands);
        p.waste_streams = normalizeArray(p.waste_streams).map((w: any) => ({
          ...w,
          id: w.id || generateId(),
          name: w.name || '',
          source_process: w.source_process || '',
          material: Array.isArray(w.material) ? w.material.join(', ') : (w.material ? String(w.material) : ''),
          quantity: w.quantity || 0,
          physical_form: w.physical_form || '',
          processing_status: w.processing_status || 'UNPROCESSED',
          processing_operations: Array.isArray(w.processing_operations) ? w.processing_operations : [],
          contamination: w.contamination || '',
          mixed_material: w.mixed_material || 'No',
          current_recovery: w.current_recovery || ''
        }));
        p.products = normalizeArray(p.products).map((x: any) => ({ ...x, name: x.name || '', category: x.category || '', production_volume: x.production_volume || 0 }));
        p.raw_materials = normalizeArray(p.raw_materials).map((x: any) => ({ ...x, name: x.name || '', grade: x.grade || '', quantity: x.quantity || 0 }));
        p.mappings = normalizeArray(p.mappings);
        
        return p;
      } catch (err) {
        console.error("Failed to parse saved profile:", err);
        return emptyState;
      }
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
