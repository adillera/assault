from ..config.schema import ExperienceRequest
from src.services.chunking import experience_chunker
from src.services.embedding import EmbeddingService
from starlette.concurrency import run_in_threadpool
from ..models import Experience
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession


async def index_company_experience(
    payload: ExperienceRequest,
    db_session: AsyncSession,
    embedding_service: EmbeddingService,
) -> int:
    chunks = experience_chunker(payload)
    company_id = payload.company_id
    vectors = []

    if chunks:
        vectors = await run_in_threadpool(embedding_service.embed_many, chunks)

    experience_chunks = [
        Experience(company_id=company_id, content=chunk, embedding=vector)
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]

    try:
        await db_session.execute(
            delete(Experience).where(Experience.company_id == company_id)
        )

        db_session.add_all(experience_chunks)

        await db_session.commit()
    except Exception:
        await db_session.rollback()
        raise

    return len(experience_chunks)
