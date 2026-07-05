"""Skill model - distilled knowledge output."""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text
from app.database import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4())[:8])
    title = Column(String, nullable=False)
    source_filename = Column(String, nullable=False)
    source_file_type = Column(String, nullable=False)
    content = Column(Text, nullable=False, default="")

    # Metadata
    model_used = Column(String, nullable=True)
    chunk_count = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "source_filename": self.source_filename,
            "source_file_type": self.source_file_type,
            "content": self.content,
            "model_used": self.model_used,
            "chunk_count": self.chunk_count,
            "total_tokens": self.total_tokens,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
