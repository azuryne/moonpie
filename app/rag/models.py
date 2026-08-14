"""SQLAlchemy models for RAG layer

Mirrors the tables defined in migrations/002_create_rag_tables.sql
Kept intentionally close to the SQL so schema changes are one-to-one
"""

from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON, 
    DateTime, 
    ForeignKey,
    Integer,
    Text, 
    func,
)

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship 

class Base(DeclarativeBase):
    """
    Base class for RAG models. Separate from Langgraph's checkpoint tables which are managed by Langgraph
    """

class Document(Base): 
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[str] = mapped_column(Text, unique=True)
    title: Mapped[str] = mapped_column(Text)
    authors: Mapped[str | None] = mapped_column(Text)
    year: Mapped[int | None] = mapped_column(Integer)
    topic: Mapped[str] = mapped_column(Text)
    subtopic: Mapped[str | None] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(Text)
    url: Mapped[str | None] = mapped_column(Text)
    drive_file_id: Mapped[str | None] = mapped_column(Text)
    referenced_id: Mapped[dict | list | None] = mapped_column(JSON)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationship
    chunks: Mapped[list["Chunk"]] = relationship(
        back_populates="document", 
        cascade="all, delete-orphan",
    )

class Chunk(Base): 
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE")
    )
    chunk_index: Mapped[int] = mapped_column(Integer)   # position of chunk in doc
    content: Mapped[str] = mapped_column(Text)          # actual text
    embedding: Mapped[list[float]] = mapped_column(Vector(1024))
    topic: Mapped[str] = mapped_column(Text)           
    subtopic: Mapped[str | None] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(Text)
    token_count: Mapped[int | None] = mapped_column(Integer)   # how many llm tokens this chunk occupies
    page_number: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # relationship 
    document: Mapped["Document"] = relationship(back_populates="chunks")

class IngestedFiles(Base):
    __tablename__ = "ingested_files"

    drive_file_id: Mapped[str] = mapped_column(Text, primary_key=True)
    file_hash: Mapped[str] = mapped_column(Text)
    document_id: Mapped[int | None] = mapped_column(
        ForeignKey("documents.id", ondelete="SET NULL")
    )
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )