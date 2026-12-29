import csv
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from app.models.industry_data import IndustryObservation

router = APIRouter()
DATASET = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "public_observations"
    / "injection_molding_v1.csv"
)


@router.get("/industry-data", response_model=list[IndustryObservation])
def get_industry_data() -> list[IndustryObservation]:
    try:
        with DATASET.open(encoding="utf-8", newline="") as source:
            rows = []
            for row in csv.DictReader(source, strict=True):
                row["reporting_year"] = row["reporting_year"] or None
                row["polymer_family"] = row["polymer_family"] or None
                row["contamination"] = row["contamination"] or None
                rows.append(IndustryObservation.model_validate(row))
    except (OSError, UnicodeError, csv.Error, KeyError, ValidationError) as exc:
        raise HTTPException(status_code=503, detail="Industry dataset unavailable") from exc
    if not rows:
        raise HTTPException(status_code=503, detail="Industry dataset unavailable")
    return rows
