from sqlalchemy import Column, Integer, String, UniqueConstraint # pyright: ignore[reportMissingImports]
from .db import Base

class ShortURL(Base):
    __tablename__ = "short_urls"

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(32), unique=True, index=True, nullable=False)
    original_url = Column(String(2048), nullable=False)
    __table_args__ = (UniqueConstraint('short_code', name='uq_short_code'), )
