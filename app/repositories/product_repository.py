from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlmodel import delete as delete_statement
from sqlmodel import select

from ..domain.exceptions import AlreadyExists
from ..domain.models import Product
from ..interfaces.base_repository import BaseProductRepository


class ProductRepository(BaseProductRepository):
    async def save(self, data: Product):
        try:
            self.session.add(data)
            await self.session.flush()
        except IntegrityError:
            raise AlreadyExists("The Product already exists with this title")

    async def get(self, id: UUID) -> Product | None:
        result = await self.session.execute(select(Product).where(Product.id == id))
        return result.scalar_one_or_none()

    async def delete(self, id: UUID) -> None:
        statement = delete_statement(Product).where(Product.id == id)
        await self.session.execute(statement)
        await self.session.flush()

    async def get_by_title(self, title: str) -> Product | None:
        result = await self.session.execute(
            select(Product).where(Product.title == title)
        )
        return result.scalar_one_or_none()
