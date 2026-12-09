"""The contract: what a valid request and a valid response look like."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PatientRecord(BaseModel):
    # Reject any field name we did not list below. Do not remove this line.
    model_config = ConfigDict(extra="forbid")

    # 10 numeric fields: ge = greater or equal, le = less or equal
    age: int = Field(ge=20, le=95)
    los_days: float = Field(ge=1.0, le=41.6)
    charlson_idx: int = Field(ge=0, le=9)
    prior_admissions: int = Field(ge=0, le=10)
    emergency_visits: int = Field(ge=0, le=10)
    num_medications: int = Field(ge=0, le=30)
    num_procedures: int = Field(ge=0, le=10)
    num_lab_tests: int = Field(ge=0, le=100)
    systolic_bp: int = Field(ge=80, le=200)
    hba1c: float = Field(ge=4.0, le=13.0)

    # 4 categorical fields: only these exact values
    gender: Literal["F", "M"]
    insurance: Literal["Medicaid", "Medicare", "Private", "Self-pay"]
    department: Literal["Cardiology", "General", "Orthopedics", "Surgery"]
    discharge_to: Literal["Home", "Home-care", "Nursing-facility"]


class Prediction(BaseModel):
    label: int
    probability: float
    threshold_used: float
    model_version: str
