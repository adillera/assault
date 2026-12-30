from contextlib import asynccontextmanager
from src.config.database import engine, get_session
from src.config.schema import (
    CompanyRequest,
    ExperienceRequest,
    CompanyExperienceRequest,
    SearchRequest,
)
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession
from src.services.embedding import EmbeddingService
from src.services.indexing import index_company_experience
from src.services.retrieval import search_experiences
from fastapi import FastAPI, Depends, Request
from src.models import Base, Company, Experience
from src.models.companies import find_or_create_company_using_name


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

        await connection.run_sync(Base.metadata.create_all)

        app.state.embedding_service = EmbeddingService()

        yield

        await engine.dispose()


def get_embedding_service(request: Request) -> EmbeddingService:
    return request.app.state.embedding_service


app = FastAPI(
    title="Assault API and RAG Backend",
    description="API and RAG backend for Assault job semantic experience search",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {"message": "Something wicked this way comes... Welcome to Assault!"}


@app.post("/experiences")
async def create_experience(
    payload: CompanyExperienceRequest,
    db_session: AsyncSession = Depends(get_session),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
):
    company = await find_or_create_company_using_name(
        session=db_session, payload=payload.company_payload
    )

    chunk_count = await index_company_experience(
        db_session=db_session,
        embedding_service=embedding_service,
        payload=ExperienceRequest(
            **payload.experience_payload.model_dump(exclude="company_id"),
            company_id=company.id,
        ),
    )

    return {
        "company_id": company.id,
        "chunks_indexed": chunk_count,
        "message": "Company experience indexed",
    }


@app.post("/search")
async def search(
    payload: SearchRequest,
    db_session: AsyncSession = Depends(get_session),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
):
    results = await search_experiences(
        query=payload.query, db_session=db_session, embedding_service=embedding_service
    )

    return results
