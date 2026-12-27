from datetime import date
from pydantic import BaseModel, Field


class CompanyRequest(BaseModel):
    name: str
    position: str
    start_date: date
    end_date: date | None = None


class ExperienceRequest(BaseModel):
    company_id: int | None = None
    content: str = Field(min_length=1)


class CompanyExperienceRequest(BaseModel):
    company_payload: CompanyRequest
    experience_payload: ExperienceRequest
