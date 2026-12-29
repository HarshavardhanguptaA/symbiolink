from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class IndustryObservation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    observation_id: str = Field(min_length=1)
    manufacturer: str = Field(min_length=1)
    city: str = Field(min_length=1)
    country_code: str = Field(pattern=r"^[A-Z]{2}$")
    process: Literal["injection_molding"]
    metric: Literal[
        "plastic_waste_reused",
        "plastic_waste_recycled",
        "injection_molding_scrap_generated",
        "regranulate_used",
    ]
    reporting_year: int | None = Field(ge=1900, le=9999)
    period_basis: Literal["reporting_year", "annual_year_unspecified"]
    reported_mass: Decimal = Field(gt=0)
    reported_unit: Literal["kg", "t"]
    mass_kg: Decimal = Field(gt=0)
    explicitly_approximate: bool
    polymer_family: str | None
    contamination: str | None
    source_url: str = Field(pattern=r"^https://[^/\s]+(?:/\S*)?$")
    source_locator: str = Field(min_length=1)
    notes: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_context(self) -> Self:
        if (self.period_basis == "reporting_year") != (self.reporting_year is not None):
            raise ValueError("reporting period must agree with the reported year")
        kilograms = self.reported_mass * (1000 if self.reported_unit == "t" else 1)
        if self.mass_kg != kilograms:
            raise ValueError("reported and normalized masses disagree")
        return self
