from datetime import date
from pydantic import BaseModel, Field


class CompanyRequest(BaseModel):
    name: str
    position: str
    start_date: date
    end_date: date | None = None


class TechnologyRequest(BaseModel):
    name: str = Field(min_length=1)


class ExperienceRequest(BaseModel):
    company_id: int | None = None
    project_title: str
    content: str = Field(min_length=1)
    technologies: list[TechnologyRequest]


class CompanyExperienceRequest(BaseModel):
    company_payload: CompanyRequest
    experience_payload: ExperienceRequest


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
