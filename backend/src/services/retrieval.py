from sqlalchemy.ext.asyncio import AsyncSession
from .embedding import EmbeddingService
from starlette.concurrency import run_in_threadpool
from ..models import Experience, Project
from sqlalchemy import select


async def search_experiences(
    query: str, db_session: AsyncSession, embedding_service: EmbeddingService
):
    query_vector = await run_in_threadpool(embedding_service.embed, query)
    distance = Experience.embedding.cosine_distance(query_vector)
    statement = (
        select(Experience, Project, distance.label("distance"))
        .join(Project, Experience.project_id == Project.id)
        .order_by(distance)
        .limit(5)
    )

    result = await db_session.execute(statement)

    rows = result.all()

    return [
        {
            "id": chunk.id,
            "company_id": project.company_id,
            "project_title": project.title,
            "content": chunk.content,
            "similarity": 1 - float(distance_value),
        }
        for chunk, project, distance_value in rows
    ]
