
from app.firebase import get_db
import uuid

def seed_network():
    db = get_db()
    if not db:
        print("No Firestore connection available. Skipping remote seed.")
        return

    factories = [
        {
            "facility_id": "kovai-polymer-sys",
            "company_name": "Kovai Polymer Systems",
            "industry_sector": "Plastic Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-kps-1",
                    "name": "PP Sprues, Runners and Rejected Parts",
                    "material": "PP",
                    "quantity": 500,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-kps-2",
                    "name": "HDPE Trim and Off-spec Parts",
                    "material": "HDPE",
                    "quantity": 350,
                    "physical_form": "Scrap",
                    "processing_status": "PARTIALLY PROCESSED",
                    "processing_operations": ["Sorting", "Grinding"],
                    "contamination": "Low"
                }
            ],
            "material_demands": [
                {
                    "id": "md-kps-1",
                    "material": "Recycled HDPE",
                    "required_quantity_min": 300,
                    "required_quantity_max": 600,
                    "unit": "kg",
                    "acceptable_forms": ["Regrind", "Pellets"],
                    "acceptable_processing_states": ["Processed", "Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Industrial molded components"
                }
            ]
        },
        {
            "facility_id": "kovai-auto-comp",
            "company_name": "Kovai Automotive Components",
            "industry_sector": "Automotive Component Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Medium",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [],
            "material_demands": [
                {
                    "id": "md-kac-1",
                    "material": "Recycled PP",
                    "required_quantity_min": 400,
                    "required_quantity_max": 800,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind", "Pellets"],
                    "acceptable_processing_states": ["Processed", "Regrind", "Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Non-structural automotive components",
                    "processing_requirements": ["Injection molding compatible"],
                    "notes": "Open to trial batches of recycled PP where application-specific material validation is completed."
                }
            ]
        },
        {
            "facility_id": "cbe-flex-films",
            "company_name": "Coimbatore Flexible Films",
            "industry_sector": "Flexible Packaging Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-cff-1",
                    "name": "LDPE Film Edge Trim",
                    "material": "LDPE",
                    "quantity": 600,
                    "physical_form": "Film",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-cff-2",
                    "name": "LLDPE Start-up Scrap",
                    "material": "LLDPE",
                    "quantity": 250,
                    "physical_form": "Scrap",
                    "processing_status": "PARTIALLY PROCESSED",
                    "processing_operations": ["Sorting", "Shredding"],
                    "contamination": "Low"
                }
            ],
            "material_demands": [
                {
                    "id": "md-cff-1",
                    "material": "Recycled LDPE",
                    "required_quantity_min": 400,
                    "required_quantity_max": 1000,
                    "unit": "kg/month",
                    "acceptable_forms": ["Pellets", "Clean Regrind"],
                    "acceptable_processing_states": ["Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Non-food packaging film"
                }
            ]
        },
        {
            "facility_id": "southline-containers",
            "company_name": "Southline Industrial Containers",
            "industry_sector": "Industrial Plastic Products",
            "location": "Erode, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-sic-1",
                    "name": "HDPE Flash",
                    "material": "HDPE",
                    "quantity": 450,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-sic-2",
                    "name": "HDPE Off-spec Containers",
                    "material": "HDPE",
                    "quantity": 300,
                    "physical_form": "Parts",
                    "processing_status": "PARTIALLY PROCESSED",
                    "processing_operations": ["Sorting", "Grinding"],
                    "contamination": "Low"
                }
            ],
            "material_demands": [
                {
                    "id": "md-sic-1",
                    "material": "Recycled HDPE",
                    "required_quantity_min": 300,
                    "required_quantity_max": 800,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind", "Pellets"],
                    "acceptable_processing_states": ["Processed", "Pelletized"],
                    "max_contamination": "Low",
                    "intended_application": "Industrial containers"
                }
            ]
        },
        {
            "facility_id": "kovai-pet-recovery",
            "company_name": "Kovai PET Recovery Works",
            "industry_sector": "Plastic Recycling",
            "location": "Tiruppur, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-kpr-1",
                    "name": "PET Reject Flakes",
                    "material": "PET",
                    "quantity": 300,
                    "physical_form": "Flakes",
                    "processing_status": "PROCESSED",
                    "processing_operations": ["Washed", "Dried"],
                    "contamination": "Low"
                },
                {
                    "id": "ws-kpr-2",
                    "name": "Label and Cap Residue",
                    "material": "Mixed",
                    "quantity": 220,
                    "physical_form": "Mixed",
                    "processing_status": "PARTIALLY PROCESSED",
                    "contamination": "High"
                }
            ],
            "material_demands": [
                {
                    "id": "md-kpr-1",
                    "material": "PET Flakes",
                    "required_quantity_min": 500,
                    "required_quantity_max": 1500,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Flakes"],
                    "acceptable_processing_states": ["Washed", "Dried"],
                    "max_contamination": "Low",
                    "intended_application": "PET fiber feedstock"
                }
            ]
        },
        {
            "facility_id": "western-poly-comp",
            "company_name": "Western Polymer Components",
            "industry_sector": "Plastic Component Manufacturing",
            "location": "Salem, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [
                {
                    "id": "ws-wpc-1",
                    "name": "PVC Off-spec Pipe",
                    "material": "PVC",
                    "quantity": 200,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-wpc-2",
                    "name": "ABS Trim Scrap",
                    "material": "ABS",
                    "quantity": 180,
                    "physical_form": "Parts",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Low"
                },
                {
                    "id": "ws-wpc-3",
                    "name": "Mixed Contaminated Scrap",
                    "material": "Mixed",
                    "quantity": 120,
                    "physical_form": "Scrap",
                    "processing_status": "UNPROCESSED",
                    "contamination": "Medium"
                }
            ],
            "material_demands": [
                {
                    "id": "md-wpc-1",
                    "material": "Recycled PVC",
                    "required_quantity_min": 100,
                    "required_quantity_max": 300,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind"],
                    "acceptable_processing_states": ["Ground", "Sorted"],
                    "max_contamination": "Low",
                    "intended_application": "Non-pressure PVC products"
                }
            ]
        },
        {
            "facility_id": "delta-pkg-sol",
            "company_name": "Delta Packaging Solutions",
            "industry_sector": "Packaging Manufacturing",
            "location": "Coimbatore, Tamil Nadu",
            "company_size": "Small",
            "network_visibility": "public_demo",
            "demo_profile": True,
            "waste_streams": [],
            "material_demands": [
                {
                    "id": "md-dps-1",
                    "material": "Recycled LDPE",
                    "required_quantity_min": 300,
                    "required_quantity_max": 700,
                    "unit": "kg/month",
                    "acceptable_forms": ["Clean Regrind", "Pellets"],
                    "acceptable_processing_states": [],
                    "max_contamination": "Low",
                    "intended_application": "Non-food packaging components"
                }
            ]
        }
    ]

    for f in factories:
        db.collection("symbiosis_network").document(f["facility_id"]).set(f)
    
    print(f"Seeded {len(factories)} demo factories to 'symbiosis_network'.")

if __name__ == "__main__":
    seed_network()
