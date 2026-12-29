export interface Product {
  id: string;
  name: string;
  category: string;
  production_volume: number;
  production_unit: string;
  avg_weight?: number;
  selling_value?: number;
}

export interface RawMaterial {
  id: string;
  name: string;
  grade: string;
  quantity: number;
  unit: string;
  unit_cost?: number;
  source_type: string;
  supplier?: string;
}

export interface ProductMaterialMapping {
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
  current_sale_value?: number;
  disposal_cost?: number;
  transport_cost?: number;
}

export interface MaterialDemand {
  id: string;
  material: string;
  required_quantity_min: number;
  required_quantity_max: number;
  unit: string;
  acceptable_forms: string[];
  acceptable_processing_states: string[];
  max_contamination: string;
  intended_application: string;
  processing_requirements: string[];
  notes?: string;
}

export interface IndustryProfileState {
  company_name: string;
  industry_sector: string;
  company_size: string;
  location: string;
  production_capacity: number;
  production_unit: string;
  products: Product[];
  raw_materials: RawMaterial[];
  mappings: ProductMaterialMapping[];
  waste_streams: WasteStream[];
  material_demands: MaterialDemand[];
}

export interface ApprovedFinding {
  _id: string;
  label: string;
  title: string;
  summary: string;
  url: string;
  doi: string;
  locator: string;
}

export interface RecommendationCandidate {
  pathway_id: string;
  pathway_name: string;
  compatibility_status: string;
  explanation: string;
  research_evidence: ApprovedFinding[];
}

export interface ApiResponse {
  recommendations: RecommendationCandidate[];
  reason: string | null;
}
