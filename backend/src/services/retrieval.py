from sqlalchemy.ext.asyncio import AsyncSession
from .embedding import EmbeddingService
from starlette.concurrency import run_in_threadpool
from ..models import Experience, Project
from sqlalchemy import select
from .chunking import split_to_chunks


async def search_experiences(
    query: str, db_session: AsyncSession, embedding_service: EmbeddingService
):
    top_k = 5
    query_chunks = split_to_chunks(query)

    if not query_chunks:
        return []

    query_vectors = await run_in_threadpool(embedding_service.embed_many, query_chunks)

    experiences: dict[int, dict] = {}

    for query_vector in query_vectors:
        distance = Experience.embedding.cosine_distance(query_vector)
        statement = (
            select(Experience, Project, distance.label("distance"))
            .join(Project, Experience.project_id == Project.id)
            .order_by(distance)
            .limit(top_k)
        )

        for chunk, project, distance_value in await db_session.execute(statement):
            similarity = 1 - float(distance_value)

            if (
                chunk.id not in experiences
                or similarity > experiences[chunk.id]["similarity"]
            ):
                experiences[chunk.id] = {
                    "id": chunk.id,
                    "company_id": project.company_id,
                    "project_title": project.title,
                    "content": chunk.content,
                    "similarity": 1 - float(distance_value),
                }

    return sorted(
        experiences.values(), key=lambda exp: exp["similarity"], reverse=True
    )[:top_k]
