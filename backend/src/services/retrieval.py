from sqlalchemy.ext.asyncio import AsyncSession
from .embedding import EmbeddingService
from starlette.concurrency import run_in_threadpool
from ..models.experiences import Experience
from sqlalchemy import select


async def search_experiences(
    query: str, db_session: AsyncSession, embedding_service: EmbeddingService
):
    query_vector = await run_in_threadpool(embedding_service.embed, query)
    distance = Experience.embedding.cosine_distance(query_vector)
    statement = (
        select(Experience, distance.label("distance")).order_by(distance).limit(5)
    )

    result = await db_session.execute(statement)

    rows = result.all()

    return [
        {
            "id": chunk.id,
            "company_id": chunk.company_id,
            "content": chunk.content,
            "similarity": 1 - float(distance_value),
        }
        for chunk, distance_value in rows
    ]
