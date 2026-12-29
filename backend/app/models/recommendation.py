from pydantic import BaseModel, Field

class RecommendationRequest(BaseModel):
    industry: str = Field(..., description="The industry of the MSME")
    process: str = Field(..., description="The manufacturing process")
    material: str = Field(..., description="The material being processed")
    waste_type: str = Field(..., description="Description of the waste generated")
    quantity_kg_month: float = Field(..., allow_inf_nan=False, description="Quantity of waste in kg per month")
    location: str = Field(..., description="Location of the MSME")
