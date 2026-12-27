from datetime import date
from sqlalchemy import BigInteger, String, Date, select
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from .base import Base
from ..config.schema import CompanyRequest


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    position: Mapped[str] = mapped_column(String(255), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=False)


async def find_or_create_company_using_name(
    session: AsyncSession, payload: CompanyRequest
) -> Company:
    statement = select(Company).where(Company.name == payload.name)
    result = await session.execute(statement)
    company = result.scalar_one_or_none()

    if company is not None:
        return company

    company = Company(**payload.model_dump())
    session.add(company)

    await session.commit()
    await session.refresh(company)

    return company
