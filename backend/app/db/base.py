from uuid import UUID,uuid4
from sqlalchemy import Uuid
from sqlalchemy import String, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.testing.schema import mapped_column


# name: Mapped[str] = mapped_column(String(100))
class Base(DeclarativeBase):
   pass

