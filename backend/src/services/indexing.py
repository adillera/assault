from ..config.schema import ExperienceRequest
from src.services.chunking import experience_chunker
from src.services.embedding import EmbeddingService
from starlette.concurrency import run_in_threadpool
from ..models import Experience, Project, Technology
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


async def index_company_experience(
    payload: ExperienceRequest,
    db_session: AsyncSession,
    embedding_service: EmbeddingService,
) -> int:
    chunks = experience_chunker(payload)
    vectors = []

    if chunks:
        vectors = await run_in_threadpool(embedding_service.embed_many, chunks)

    try:
        project = await db_session.scalar(
            select(Project)
            .options(selectinload(Project.technologies))
            .where(
                Project.company_id == payload.company_id,
                Project.title == payload.project_title,
            )
        )

        if project is None:
            project = Project(
                company_id=payload.company_id,
                title=payload.project_title,
                technologies=[],
            )
            db_session.add(project)
            await db_session.flush()  # assigns project.id
        else:
            await db_session.execute(
                delete(Experience).where(Experience.project_id == project.id)
            )

        db_session.add_all(
            [
                Experience(project_id=project.id, content=chunk, embedding=vector)
                for chunk, vector in zip(chunks, vectors, strict=True)
            ]
        )
        names = {t.name.strip() for t in payload.technologies} - {""}
        existing = (
            await db_session.scalars(
                select(Technology).where(Technology.name.in_(names))
            )
        ).all()
        missing = names - {t.name for t in existing}
        project.technologies = [*existing, *(Technology(name=n) for n in missing)]

        await db_session.commit()
    except Exception:
        await db_session.rollback()
        raise

    return len(chunks)
