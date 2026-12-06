from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4
import re
from pydantic import BaseModel, Field, field_validator

JOBS = {"data-analyst": "Data Analyst", "software-engineer": "Software Engineer", "customer-support": "Customer Support Specialist"}
STATUSES = ("new", "reviewing", "interview", "offer", "closed")

class ApplicationInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=254)
    job_id: str
    note: str = Field(default="", max_length=2000)
    consent: Literal[True]

    @field_validator("name", "note", mode="before")
    @classmethod
    def trim(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if any(ord(c) < 32 and c not in "\n\t\r" for c in value):
                raise ValueError("Invalid control character")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", value):
            raise ValueError("Enter a valid email address")
        return value

    @field_validator("job_id")
    @classmethod
    def validate_job(cls, value):
        if value not in JOBS:
            raise ValueError("Select a listed job")
        return value

class Application(ApplicationInput):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: Literal["new", "reviewing", "interview", "offer", "closed"] = "new"
