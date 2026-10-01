export interface Profile {
  industry: string;
  process: string;
  material: string;
  waste_type: string;
  quantity_kg_month: number;
  location: string;
}

export interface Application {
  application_id: string;
  category: string;
  description: string;
  overall_status: string;
}

export interface Evidence {
  title: string;
  doi?: string;
  url?: string;
  hybrid_score?: number;
  evidence_status: string;
  normalized_extraction: {
    material: string;
    waste: string;
    treatment: string;
    transformation: string;
    output_material: string;
    property_changes: string[];
    constraints: string[];
    application: string;
  };
}

export interface Recommendation {
  pathway_id: string;
  output_material: string;
  applications: Application[];
  component_scores: Record<string, number>;
  total_score: number;
  constraint_status: string;
  research_evidence: Evidence[];
  validation_required: boolean;
}

export interface ApiResponse {
  input_profile: Profile;
  deterministic_match: {
    candidates: Recommendation[];
    excluded_pathways: any[];
  };
  research: {
    research_available: boolean;
    status: string;
    papers_considered: number;
  };
  recommendations: Recommendation[];
  evidence_conflicts: any[];
  requires_review: boolean;
}

export interface Product {
  id: string;
  name: string;
  category: string;
  production_volume: number;
  production_unit: string;
  avg_weight: number;
  selling_value: number;
}

export interface RawMaterial {
  id: string;
  name: string;
  grade: string;
  quantity: number;
  unit: string;
  unit_cost: number;
  source_type: string;
  supplier: string;
}

export interface MaterialMapping {
  id: string;
  product_id: string;
  material_id: string;
  quantity: number;
  percentage: number;
}

export interface WasteStream {
  id: string;
  name: string;
  source_process: string;
  material: string;
  quantity: number;
  physical_form: string;
  processing_status: string;
  processing_operations: string[];
  contamination: string;
  mixed_material: string;
  current_recovery: string;
  current_sale_value: number;
  disposal_cost: number;
  transport_cost: number;
  min_viable_qty?: number;
}

export interface IndustryProfileState {
  company_name: string;
  industry_sector: string;
  company_size: string;
  location: string;
  city: string;
  state: string;
  pin_code: string;
  production_capacity: number;
  production_unit: string;
  products: Product[];
  raw_materials: RawMaterial[];
  mappings: MaterialMapping[];
  waste_streams: WasteStream[];
}
