"""The contract: what a valid request and a valid response look like."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PatientRecord(BaseModel):
    # Reject any field name we did not list below. Do not remove this line.
    model_config = ConfigDict(extra="forbid")

    # Two worked examples
    age: int = Field(ge=20, le=95)  # ge = greater or equal, le = less or equal
    gender: Literal["F", "M"]       # only these exact values

    # TODO Milestone 1a: add the other 9 numeric fields
    #   los_days (float), charlson_idx, prior_admissions, emergency_visits,
    #   num_medications, num_procedures, num_lab_tests, systolic_bp, hba1c (float)
    # Run  python tools/show_ranges.py  to see the limits.

    # TODO Milestone 1b: add the other 3 categorical fields
    #   insurance, department, discharge_to


class Prediction(BaseModel):
    label: int
    probability: float
    threshold_used: float
    model_version: str
